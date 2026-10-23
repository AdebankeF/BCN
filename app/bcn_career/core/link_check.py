"""Dead-link check for the outside links the public pages show (employer careers pages, job boards, sources).

Careers pages move often and some 404 pages still answer 200, so a link counts as working only when it loads
and its title and headings don't read like a "page not found" page. Sites that turn away scripts (403, 429)
or don't answer in time are reported as BLOCKED: open those by hand in a browser. Run with `python3 manage.py check_links`.
"""
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from .emerging import SOURCES
from .employers import BOARDS, EMPLOYERS

# A real browser's headers, so sites serve the page a member would see
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) '
                  'Chrome/128.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-CA,en;q=0.9',
}
BLOCKED_CODES = {401, 403, 429, 503}
NOT_FOUND = re.compile(
    r"\b404\b|not found|can.?t find (this|that|the) page|could not be found|couldn.?t find"
    r"|page (doesn.?t|does not|no longer) exist|no longer available", re.I)

OK, DEAD, MOVED, BLOCKED = 'OK', 'DEAD', 'MOVED', 'BLOCKED'


def public_links():
    """(where it shows, name, url) for every outside link on the public pages."""
    links = [('International employers', e[0], e[4]) for e in EMPLOYERS]
    links += [('Job boards', b[0], b[1]) for b in BOARDS]
    links += [('Emerging careers sources', name, url) for name, url in SOURCES.values()]
    return links


def _reads_like_not_found(html):
    soup = BeautifulSoup(html, 'html.parser')
    heads = [soup.title.get_text(' ', strip=True) if soup.title else '']
    heads += [h.get_text(' ', strip=True) for h in soup.find_all(['h1', 'h2'], limit=4)]
    return any(NOT_FOUND.search(h) for h in heads if h)


def _landed_on_homepage(url, final_url):
    start, end = urlsplit(url), urlsplit(final_url)
    return start.path.strip('/') != '' and end.path.strip('/') == '' and not end.query


def check_url(url, get=None):
    """(result, detail) for one link: OK, DEAD, MOVED (redirects to a homepage) or BLOCKED (check by hand)."""
    try:
        r = (get or requests.get)(url, headers=HEADERS, timeout=20, allow_redirects=True)
    except requests.Timeout:
        # Big sites often stall scripted requests from servers; a slow answer isn't a dead page
        return BLOCKED, 'no answer in 20 s, open it in a browser'
    except requests.RequestException as e:
        return DEAD, f'unreachable ({type(e).__name__})'
    if r.status_code in BLOCKED_CODES:
        return BLOCKED, f'{r.status_code}, open it in a browser'
    if r.status_code >= 400:
        return DEAD, str(r.status_code)
    if _reads_like_not_found(r.text):
        return DEAD, f'{r.status_code} but the page says not found'
    if _landed_on_homepage(url, r.url):
        return MOVED, f'redirects to the homepage {r.url}'
    return OK, str(r.status_code)


def check_all(links=None, get=None):
    """[(where, name, url, result, detail)] in page order."""
    links = public_links() if links is None else links
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda link: check_url(link[2], get), links))
    return [(*link, *res) for link, res in zip(links, results)]
