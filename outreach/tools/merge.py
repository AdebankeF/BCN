"""Merge harvested chamber leads into outreach/alberta_leads.csv, skipping anything already there.

Usage: python3 -I merge.py HARVEST_LEADS_CSV REPO_LEADS_CSV
"""
import csv, re, sys
from urllib.parse import urlparse

DIRS = {
    "airdriechamber": "Airdrie Chamber", "cochranechamber": "Cochrane Chamber", "reddeerchamber": "Red Deer Chamber",
    "lloydminsterchamber": "Lloydminster Chamber", "fortmcmurraychamber": "Fort McMurray Chamber",
    "stalbertchamber": "St. Albert Chamber", "fortsaskchamber": "Fort Saskatchewan Chamber",
    "lethbridgechamber": "Lethbridge Chamber", "grandeprairiechamber": "Grande Prairie Chamber",
    "southeastalbertachamber": "Southeast Alberta Chamber (Medicine Hat/Brooks)",
}
BAD_LOCAL = re.compile(r"^(accessibility|privacy|no-?reply|donotreply|do-not-reply|webmaster|abuse|legal|media|press|unsubscribe|dpo|"
                       r"compliance|security|investor|ir|feedback|guestrelations|reservations)@", re.I)
CHAIN = re.compile(r"(?:^|\.)(westernfg|westernfinancialgroup|wyndham|marriott|hilton|choicehotels|bestwestern|ihg|sandman|radisson|accor|hyatt|motel6|travelodge|"
                   r"starbucks|subway|aw\.ca|boston-?pizza|earls|moxies|denny|dairyqueen|pizzahut|dominos|kfc|wendys|"
                   r"sobeys|loblaw|nofrills|superstore|saveonfoods|londondrugs|shoppersdrugmart|rexall|"
                   r"canadapost|purolator|fedex|ups|dhl|uhaul|enterprise|budget|avis|hertz|"
                   r"cibc|scotiabank|bmo|rbc|td|atb|servus|connectfirst|innovationcu|vancity|"
                   r"remax|royallepage|century21|exprealty|kw|coldwellbanker|sutton|"
                   r"sunlife|manulife|canadalife|edwardjones|ig|desjardins|cooperators|intact|wawanesa|"
                   r"albertahealthservices|ahs|gov|canada|alberta)\.(ca|com|net)$", re.I)
FINANCE = re.compile(r"account|bookkeep|tax|cpa|chartered", re.I)


def dom(url_or_email):
    s = url_or_email.split("@")[-1] if "@" in url_or_email else urlparse(url_or_email if "//" in url_or_email else "http://" + url_or_email).netloc
    return s.lower().removeprefix("www.")


def norm(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())[:20]


def main():
    harvest, repo = sys.argv[1], sys.argv[2]
    rows = list(csv.reader(open(repo)))
    header, existing = rows[0], rows[1:]
    seen_dom, seen_email, seen_name = set(), set(), set()
    for r in existing:
        if r[5] and "@" in r[5]:
            seen_email.add(r[5].lower())
            seen_dom.add(dom(r[5]))
        if r[7]:
            seen_dom.add(dom(r[7]))
        seen_name.add(norm(r[0]))
    added = 0
    for h in csv.DictReader(open(harvest)):
        email, site = h["best_email"].lower(), h["website"]
        if BAD_LOCAL.match(email) or CHAIN.search(dom(email)) or CHAIN.search(dom(site)):
            continue
        free = re.search(r"gmail|outlook|hotmail|yahoo|shaw\.ca|telus\.net|live\.|icloud|me\.com", email)
        keys_dom = {dom(site)} | (set() if free else {dom(email)})
        if email in seen_email or keys_dom & seen_dom or norm(h["name"]) in seen_name:
            continue
        seen_email.add(email)
        seen_dom |= keys_dom
        seen_name.add(norm(h["name"]))
        src = next((v for k, v in DIRS.items() if k in h["member_url"]), "Chamber directory")
        template = "A-bookkeeping" if FINANCE.search(h["name"] + " " + h["category"]) else "C-any-business"
        town = h["city"].title() or src.split(" Chamber")[0]
        note = (f"Source: {src} member ({h['member_url']}). Category: {h['category']}. Phone: {h['phone']}. "
                f"{h['address']}. Email type: {h['email_type']}" + ("; named person's address" if h["email_type"] == "named" else "")
                + (f". Other emails on site: {h['all_emails']}" if h["all_emails"] and h["all_emails"] != email else ""))
        existing.append([h["name"], town, "No posting - speculative (chamber member)", template, "", email,
                         "company website / chamber listing (harvested 2026-10-07)", site,
                         "REAL (chamber member + website loads, checked 2026-10-07) - email found - queued, draft pending",
                         "", "", "", "", "", note])
        added += 1
    with open(repo, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header] + existing)
    print(f"added {added}; total {len(existing)}")


if __name__ == "__main__":
    main()
