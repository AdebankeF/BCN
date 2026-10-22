"""
Canada Job Bank scraper — fetches live job postings from jobbank.gc.ca
Search URL: https://www.jobbank.gc.ca/jobsearch/jobsearch?searchstring=KEYWORD&locationstring=LOCATION&sort=D
Results are cached (10 min) so the results page never re-scrapes on every reload.
"""
import re
import hashlib
import logging
from urllib.parse import urlencode
import requests
from bs4 import BeautifulSoup
from django.core.cache import cache

logger = logging.getLogger(__name__)

JOBBANK_BASE = "https://www.jobbank.gc.ca/jobsearch/jobsearch"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-CA,en;q=0.9",
}
CACHE_TTL = 600  # 10 minutes


def _clean(text):
    """Collapse whitespace and strip."""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text).strip()


def _cache_key(keyword, location, province, max_results):
    raw = f"{keyword.lower()}|{location.lower()}|{province}|{max_results}"
    digest = hashlib.sha1(raw.encode('utf-8')).hexdigest()[:16]
    return f"jobbank:{digest}"


def _words(text):
    """Lowercase word tokens (letters/digits only), min 3 chars."""
    out = []
    curr = []
    for ch in text.lower():
        if ch.isalnum():
            curr.append(ch)
        else:
            if len(curr) >= 3:
                out.append(''.join(curr))
            curr = []
    if len(curr) >= 3:
        out.append(''.join(curr))
    return out


def is_relevant(job_title, keyword):
    """Keep a job if its title shares a word with the search term (or the
    full term appears verbatim). Lenient on purpose — "AML Analyst" should
    still surface "Financial Analyst" roles, "Cashier" should not surface
    software jobs."""
    if not job_title:
        return False
    kwords = _words(keyword)
    if not kwords:
        return True
    normalized_keyword = ' '.join(kwords)
    jtitle_lower = job_title.lower()
    if normalized_keyword in jtitle_lower:
        return True
    jwords = set(_words(job_title))
    return bool(jwords & set(kwords))


FALLBACK_SUFFIXES = ['analyst', 'associate', 'manager', 'coordinator', 'specialist',
                     'officer', 'specialist]', 'representative', 'designer', 'developer']


def fallback_terms(title):
    """Simpler search variants to try when the full title returns nothing."""
    words = _words(title)
    if not words:
        return []
    variants = []
    if len(words) > 1:
        variants.append(words[0])
        # drop a trailing generic role word: "AML Analyst" -> "AML"
        if words[-1] in FALLBACK_SUFFIXES and len(words) > 2:
            variants.append(' '.join(words[:-1]))
    return variants


def search_jobs(keyword, location="", province="", max_results=10):
    """
    Scrape Job Bank search results.

    Returns list[dict] with: title, company, location, salary, date_posted,
                             job_number, url, source, work_type
    """
    ck = _cache_key(keyword, location, province, max_results)
    cached = cache.get(ck)
    if cached is not None:
        return cached

    params = {"searchstring": keyword, "sort": "D"}
    if location:
        params["locationstring"] = location
    if province:
        params["fprov"] = province

    url = f"{JOBBANK_BASE}?{urlencode(params)}"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.warning("Job Bank request failed: %s", e)
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    jobs = []

    # Each listing is an <article> containing an <a class="resultJobItem">
    articles = soup.find_all("article")
    for art in articles:
        link = art.select_one("a.resultJobItem")
        if not link:
            continue

        job = {}

        # URL + job number from href
        href = link.get("href", "")
        if href.startswith("/"):
            job["url"] = f"https://www.jobbank.gc.ca{href}"
        elif href.startswith("http"):
            job["url"] = href
        m = re.search(r'/jobposting/(\d+)', href)
        if m:
            job["job_number"] = m.group(1)

        # Title from span.noctitle
        title_el = art.select_one("span.noctitle")
        if title_el:
            job["title"] = _clean(title_el.get_text())

        # Company from li.business
        biz_el = art.select_one("li.business")
        if biz_el:
            job["company"] = _clean(biz_el.get_text())

        # Location from li.location
        loc_el = art.select_one("li.location")
        if loc_el:
            # Get text, remove the "Location" screen-reader text
            loc_text = loc_el.get_text(separator=" ")
            loc_text = re.sub(r'Location', '', loc_text, count=1).strip()
            job["location"] = _clean(loc_text)

        # Salary from li.salary
        sal_el = art.select_one("li.salary")
        if sal_el:
            sal_text = sal_el.get_text(separator=" ")
            sal_text = re.sub(r'Salary', '', sal_text, count=1).strip()
            job["salary"] = _clean(sal_text)

        # Date from li.date
        date_el = art.select_one("li.date")
        if date_el:
            job["date_posted"] = _clean(date_el.get_text())

        # Source from span.job-source
        source_el = art.select_one("li.source span.job-source")
        if source_el:
            job["source"] = _clean(source_el.get_text())
        else:
            job["source"] = "Job Bank"

        # Work type from span.telework
        work_el = art.select_one("span.telework")
        if work_el:
            job["work_type"] = _clean(work_el.get_text())

        # Direct apply flag
        direct_el = art.select_one("span.appmethod")
        if direct_el:
            job["direct_apply"] = "Direct Apply" in direct_el.get_text()

        if job.get("title"):
            jobs.append(job)

    # Relevance filter — drop unrelated postings
    jobs = [j for j in jobs if is_relevant(j.get("title", ""), keyword)][:max_results]

    cache.set(ck, jobs, CACHE_TTL)
    return jobs


COMPANY_SUFFIXES = {'inc', 'incorporated', 'ltd', 'limited', 'corp', 'corporation',
                    'co', 'company', 'llp', 'lp', 'ulc', 'the'}


def normalize_company(name):
    """'Acme Bookkeeping Ltd.' and 'ACME BOOKKEEPING' compare equal."""
    words = re.sub(r'[^a-z0-9 ]', ' ', (name or '').lower()).split()
    return ' '.join(w for w in words if w not in COMPANY_SUFFIXES)


MAX_POSTING_AGE_DAYS = 30


def posting_age_days(date_posted, today=None):
    """Days since a Job Bank date like "October 15, 2026"; None if unreadable."""
    from datetime import date, datetime
    try:
        posted = datetime.strptime(_clean(date_posted), '%B %d, %Y').date()
    except (TypeError, ValueError):
        return None
    return ((today or date.today()) - posted).days


def _record_unchecked(jobs, today):
    """Record the employers behind fresh but unverified postings as "Not checked
    yet", with a times-seen count, so Banks's admin queue shows only the employers
    members actually hit. One bump per employer per day keeps the count meaningful
    (the results page runs several searches per load) and the writes cheap.
    An existing employer's status is never changed, and verified or suspect
    employers are left completely alone."""
    from .models import VerifiedEmployer
    seen = {}
    for j in jobs:
        key = normalize_company(j.get('company'))
        if key and key not in seen:
            seen[key] = j
    if not seen:
        return
    known = {normalize_company(e.name): e for e in VerifiedEmployer.objects.all()}
    creates, bumps = [], []
    for key, j in seen.items():
        employer = known.get(key)
        if employer is None:
            creates.append(VerifiedEmployer(
                name=_clean(j.get('company')), website='', status='pending',
                times_seen=1, last_seen=today,
                example_posting_url=j.get('url') or ''))
        elif employer.status == 'pending' and employer.last_seen != today:
            employer.times_seen += 1
            employer.last_seen = today
            if j.get('url'):
                employer.example_posting_url = j['url']
            bumps.append(employer)
    if creates:
        VerifiedEmployer.objects.bulk_create(creates)
    if bumps:
        VerifiedEmployer.objects.bulk_update(
            bumps, ['times_seen', 'last_seen', 'example_posting_url'])


def verified_only(jobs, today=None):
    """Keep only fresh postings from employers BCN has verified, and mark them.
    Unverified Job Bank postings are never shown (Banks, 2026-10-10). An employer
    counts as verified only with a logged check (notes), a confirmed company email
    domain and a check from the last 6 months (VerifiedEmployer.is_currently_verified).
    Postings older than MAX_POSTING_AGE_DAYS are dropped: fresh and few beats stale.
    Fresh postings blocked only because the employer is unverified are recorded
    in the "to check" queue (_record_unchecked) — recording never shows them."""
    from django.utils import timezone
    from .models import VerifiedEmployer
    today = today or timezone.localdate()
    verified = {normalize_company(e.name): e
                for e in VerifiedEmployer.objects.filter(status='verified', verified_at__isnull=False)
                .exclude(notes='').exclude(email_domain='')
                if e.is_currently_verified(today)}
    out = []
    blocked = []
    for j in jobs:
        employer = verified.get(normalize_company(j.get('company')))
        age = posting_age_days(j.get('date_posted'), today)
        if age is not None and age > MAX_POSTING_AGE_DAYS:
            continue
        if employer:
            out.append(dict(j, verified_by_bcn=True, employer_website=employer.website))
        else:
            blocked.append(j)
    if blocked:
        try:
            _record_unchecked(blocked, today)
        except Exception:
            logger.exception("Could not record unchecked Job Bank employers")
    return out


def search_jobs_for_skills(user_skills, location="", max_results=10):
    """
    Search Job Bank using user's top skills as search terms.
    Picks the most specific/unique skill to search with.
    """
    if not user_skills:
        return []

    generic = {'communication', 'teamwork', 'leadership', 'problem solving',
               'time management', 'microsoft office', 'excel', 'word',
               'report writing', 'stakeholder communication', 'client service'}
    specific = [s for s in user_skills if s.lower() not in generic]

    if not specific:
        specific = user_skills[:2]

    keyword = specific[0]
    return search_jobs(keyword, location=location, max_results=max_results)
