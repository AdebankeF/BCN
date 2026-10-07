"""Harvest chamber-of-commerce members, verify their websites, and collect public emails.

Usage: python3 -I harvest.py OUT_DIR DIRECTORY_ROOT [DIRECTORY_ROOT ...]
DIRECTORY_ROOT is a GrowthZone list URL such as https://business.reddeerchamber.com/list
Writes OUT_DIR/members.json (all members) and OUT_DIR/leads.csv (members with a working site + email).
"""
import csv, html, json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

import subprocess

CA = "/root/.ccr/ca-bundle.crt"
UA = {"User-Agent": "Mozilla/5.0 (compatible; BCN-lead-research/1.0)"}

SKIP_CAT = re.compile(r"staffing|employment|elected|political|church|religious|individual|personal-membership|student", re.I)
NATIONAL = re.compile(r"^(?:[\w-]+\.)*(mnp|bdo|kpmg|deloitte|rbc|td|tdcanadatrust|scotiabank|bmo|cibc|atb|servus|hrblock|libertytax|cooperators|"
                      r"edwardjones|igwealth|investorsgroup|sunlife|manulife|canadalife|desjardins|intact|aviva|remax|royallepage|"
                      r"century21|tim-?hortons|mcdonalds|walmart|costco|sobeys|safeway|canadiantire|homedepot|lowes|staples|"
                      r"telus|shaw|rogers|bell|fortisalberta|atco|enmax|epcor|cnrl|suncor|syncrude|imperialoil|cenovus|"
                      r"bdc|payworks|adp|ceridian|ford|gm|toyota|honda|nissan|hyundai|kia|mazda|chevrolet|dodge|"
                      r"albertahealthservices|alberta|canada)\.(ca|com)$", re.I)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,60}\.[A-Za-z]{2,10}\b")
BAD_EMAIL = re.compile(r"\.(png|jpe?g|gif|svg|webp|css|js)$|example\.|sentry|wixpress|godaddy|domain\.com|email\.com|yourdomain|"
                       r"@2x|chamber|growthzone|wordpress|squarespace|schema\.org|cloudflare|jquery|bootstrap", re.I)
GENERIC = re.compile(r"^(info|office|admin|hello|contact|reception|inquiries|enquiries|mail|mailbox|general|service|sales|"
                     r"careers|jobs|hr|hiring|accounts|front|frontdesk|team|support|bookings|main)", re.I)


def get(url, timeout=12):
    """Fetch with curl: hard total timeout, 3 MB cap, follow redirects. Returns (final_url, html) or (None, None)."""
    try:
        r = subprocess.run(["curl", "-sS", "-L", "--max-redirs", "5", "-m", str(timeout), "--max-filesize", "3000000",
                            "-A", UA["User-Agent"], "-o", "-", "-w", "\n__META__%{http_code}\t%{content_type}\t%{url_effective}", url],
                           capture_output=True, timeout=timeout + 5)
        out = r.stdout.decode("utf-8", "replace")
        body, _, meta = out.rpartition("\n__META__")
        code, ctype, final = (meta.split("\t", 2) + ["", ""])[:3]
        if code == "200" and ("html" in ctype or not ctype):
            return final.strip(), body
    except Exception:
        pass
    return None, None


def cf_decode(hexstr):
    try:
        key = int(hexstr[:2], 16)
        return "".join(chr(int(hexstr[i:i + 2], 16) ^ key) for i in range(2, len(hexstr), 2))
    except Exception:
        return ""


def emails_in(text):
    text = html.unescape(text)
    found = set()
    for m in re.finditer(r"@|\[at\]|\(at\)", text):
        win = text[max(0, m.start() - 64): m.end() + 80]
        win = re.sub(r"\s?[\[(]at[\])]\s?", "@", win)
        found |= set(EMAIL.findall(win))
    found |= {cf_decode(h) for h in re.findall(r'data-cfemail="([0-9a-f]{4,200})"', text)}
    out = set()
    for e in found:
        e = e.strip(".").lower()
        if not e or "@" not in e or len(e) > 80 or BAD_EMAIL.search(e):
            continue
        local, dom = e.split("@", 1)
        if re.fullmatch(r"[0-9a-f]{16,}", local) or NATIONAL.search(dom):
            continue
        out.add(e)
    return out


def categories(root):
    if root.rstrip("/").endswith("member-directory"):
        base = root.rstrip("/")
        return [f"{base}/FindStartsWith?term={t}" for t in ["%23"] + [chr(c) for c in range(65, 91)]]
    _, page = get(root)
    if not page:
        return []
    base = root.rsplit("/list", 1)[0]
    cats = set()
    for href in re.findall(r'href="([^"]*/list/(?:Search|category|ql)/[^"?#]+)"', page):
        url = href if href.startswith("http") else ("https:" + href if href.startswith("//") else urljoin(base, href))
        if not SKIP_CAT.search(url):
            cats.add(url)
    return sorted(cats)


def members_in(cat):
    _, page = get(cat)
    if not page:
        return []
    out = set()
    for href in re.findall(r'href="([^"]*/(?:list|member-directory)/(?:Details|member)/[^"?#]+)"', page):
        out.add(href if href.startswith("http") else "https:" + href if href.startswith("//") else urljoin(cat, href))
    return [(m, cat) for m in out]


def member_detail(args):
    url, cat = args
    _, page = get(url)
    if not page:
        return None
    name = (re.search(r'<meta itemprop="name" content="([^"]+)"', page) or re.search(r'gz-pagetitle"[^>]*>([^<]+)', page))
    site = re.search(r'gz-(?:card|details)-website">\s*(?:<i[^>]*></i>\s*)?<a href="([^"]+)"', page)
    phone = re.search(r'href="tel:([^"]+)"', page)
    addr = re.search(r'itemprop="streetAddress"[^>]*>([^<]+)', page)
    city = re.search(r'itemprop="addressLocality"[^>]*>([^<]+)', page)
    return {
        "name": html.unescape(name.group(1).strip()) if name else "",
        "member_url": url,
        "category": "a-z" if "FindStartsWith" in cat else cat.rstrip("/").rsplit("/", 1)[-1],
        "website": site.group(1).strip().rstrip(".") if site else "",
        "phone": phone.group(1) if phone else "",
        "address": html.unescape(addr.group(1).strip()) if addr else "",
        "city": html.unescape(city.group(1).strip()) if city else "",
        "listing_emails": sorted(emails_in(page)),
    }


def check_site(m):
    site = m["website"]
    if not site:
        m["site_ok"] = False
        return m
    if not site.startswith("http"):
        site = "http://" + site
    final, page = get(site)
    m["site_ok"] = bool(page)
    m["final_url"] = final or ""
    if not page:
        return m
    found = emails_in(page)
    mailto = emails_in(" ".join(re.findall(r"mailto:([^\"'?>\s]+)", page)))
    pages = {final}
    for href in re.findall(r'href="([^"]+)"', page):
        if re.search(r"contact|about|career|team|connect", href, re.I) and not href.startswith(("mailto:", "tel:", "#")):
            u = urljoin(final, href)
            if urlparse(u).netloc == urlparse(final).netloc and u not in pages and len(pages) < 4:
                pages.add(u)
                _, p = get(u)
                if p:
                    found |= emails_in(p)
                    mailto |= emails_in(" ".join(re.findall(r"mailto:([^\"'?>\s]+)", p)))
    dom = urlparse(final).netloc.lower().removeprefix("www.")
    m["domain"] = dom
    m["emails"] = sorted(found)
    base = dom.split(".")[-2] if dom.count(".") >= 1 else dom
    same = [e for e in found if e.split("@")[1].removeprefix("www.") == dom or base in e.split("@")[1]]
    trusted = sorted(set(same) | mailto | set(m.get("listing_emails", [])))
    pool = same or trusted
    m["emails"] = trusted
    gen = [e for e in pool if GENERIC.match(e)]
    m["best_email"] = (sorted(gen) or sorted(pool) or [""])[0]
    m["email_type"] = "generic" if gen else ("named" if pool else "")
    return m


def main():
    out, roots = sys.argv[1], sys.argv[2:]
    cats = []
    for r in roots:
        c = categories(r)
        print(f"{r}: {len(c)} categories", flush=True)
        cats += c
    with ThreadPoolExecutor(16) as ex:
        pairs = [p for lst in ex.map(members_in, cats) for p in lst]
    seen, uniq = set(), []
    for u, c in pairs:
        key = u.rstrip("/").rsplit("/", 1)[-1]
        if key not in seen:
            seen.add(key)
            uniq.append((u, c))
    print(f"{len(uniq)} unique members", flush=True)
    with ThreadPoolExecutor(16) as ex:
        members = [m for m in ex.map(member_detail, uniq) if m]
    print(f"{len(members)} member pages read; {sum(1 for m in members if m['website'])} list a website", flush=True)
    done = []
    with ThreadPoolExecutor(24) as ex:
        for i, m in enumerate(ex.map(check_site, members), 1):
            done.append(m)
            if i % 50 == 0:
                print(f"  sites checked: {i}", flush=True)
    members = done
    json.dump(members, open(f"{out}/members.json", "w"), indent=1)
    rows = []
    for m in members:
        dom = m.get("domain", "")
        if m.get("site_ok") and m.get("best_email") and not NATIONAL.search(dom or "x.x"):
            rows.append(m)
    with open(f"{out}/leads.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "city", "category", "website", "best_email", "email_type", "all_emails", "phone", "address", "member_url"])
        for m in sorted(rows, key=lambda m: (m["city"], m["category"], m["name"])):
            w.writerow([m["name"], m["city"], m["category"], m.get("final_url", m["website"]), m["best_email"], m["email_type"],
                        " ".join(m["emails"]), m["phone"], m["address"], m["member_url"]])
    print(f"{len(members)} members checked; {sum(1 for m in members if m.get('site_ok'))} working sites; {len(rows)} leads with email",
          flush=True)


if __name__ == "__main__":
    main()
