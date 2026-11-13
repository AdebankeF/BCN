"""The one outreach log every BCN Talent email run reads and writes.

`outreach/alberta_leads.csv` records who was emailed and when.
`outreach/do_not_contact.csv` lists everyone who must never be emailed
again (unsubscribed, not interested, bounced, or a standing rule).

Every send goes through this file, so no run can email the same company
twice, email someone who said no, or go over the daily cap.

    python3 outreach/tools/ledger.py next              # who to email today (up to the cap)
    python3 outreach/tools/ledger.py check EMAIL       # exit 1 if EMAIL must not be emailed
    python3 outreach/tools/ledger.py hook-check "FACT"  # exit 1 if the company line is unsafe (run before sending)
    python3 outreach/tools/ledger.py sent EMAIL --hook "FACT" --source URL   # record a send (refuses if blocked, over cap, or no safe company line)
    python3 outreach/tools/ledger.py sent EMAIL --synced --date D      # record a send found in Zoho Sent but missing here
    python3 outreach/tools/ledger.py dnc EMAIL --reason "not interested" --evidence "reply 2026-11-09"
    python3 outreach/tools/ledger.py stats
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
LEADS = ROOT / "outreach" / "alberta_leads.csv"
DNC = ROOT / "outreach" / "do_not_contact.csv"

DAILY_CAP = 20  # Banks, 2026-11-10: at most 20 employer emails a day (was 10)
TZ = ZoneInfo("America/Edmonton")
DNC_FIELDS = ["email", "domain", "company", "reason", "date", "evidence"]
DNC_REASONS = {"unsubscribed", "not interested", "bounced", "asked not to contact", "rule"}
FREE_MAIL = {
    "gmail.com", "yahoo.com", "yahoo.ca", "hotmail.com", "hotmail.ca", "outlook.com",
    "live.com", "live.ca", "icloud.com", "me.com", "aol.com", "shaw.ca", "telus.net",
    "msn.com", "protonmail.com", "gmx.com",
}
# Never contact, any branch (Banks works there, 2026-10-07).
NEVER_DOMAINS = {"westernfg.ca", "westernfinancialgroup.ca"}
MIN_HOOK = 20  # Banks, 2026-11-13: every email names one real fact about that company
MAX_HOOK = 200  # one fact, not a paragraph lifted from the site
# Banks, 2026-11-13 (nightly security check): the company line comes from text on a stranger's
# website, so it may only carry plain facts. Anything that could send a reader somewhere else
# (a link, a domain, an email address) is refused, whatever the site's text asked for.
_UNSAFE_HOOK = [
    (re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"), "an email address"),
    (re.compile(r"\b(?:at|dot)\b\s*[\])]|[\[(]\s*(?:at|dot)\s*[\])]", re.I), "a disguised email address"),
    (re.compile(r"\b[a-z][a-z0-9+.-]*://", re.I), "a link"),
    (re.compile(r"\bwww\.", re.I), "a link"),
    (re.compile(r"<\s*/?\s*[a-z]|\]\s*\(|&lt;|href\s*=", re.I), "a link or HTML"),
    (re.compile(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,24}\b(?:/\S*)?", re.I), "a web address"),
]


def hook_problem(line: str) -> str:
    """Why this company line can't go in an email, or "" if it's fine."""
    hook = " ".join(line.split())
    if len(hook) < MIN_HOOK:
        return "give --hook with the company line you used (the real fact about this company, from its own website)"
    if len(hook) > MAX_HOOK:
        return f"the company line is over {MAX_HOOK} characters; use one short fact"
    for pattern, what in _UNSAFE_HOOK:
        if pattern.search(hook):
            return (f"the company line contains {what}; website text is facts only, "
                    "so pick a different fact (put the page you read in --source)")
    return ""
BLOCKED_STATUS = ("SUSPECT", "PARTLY VERIFIED", "DO NOT CONTACT", "UNSUBSCRIBED", "NOT INTERESTED", "BOUNCED")


def today() -> str:
    return dt.datetime.now(TZ).date().isoformat()


def domain_of(email: str) -> str:
    return email.strip().lower().rsplit("@", 1)[-1] if "@" in email else ""


def norm(email: str) -> str:
    return email.strip().lower()


def load(path: Path) -> tuple[list[str], list[dict]]:
    if not path.exists():
        return DNC_FIELDS, []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def save(path: Path, fields: list[str], rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


class Ledger:
    def __init__(self, leads: Path = LEADS, dnc: Path = DNC):
        self.leads_path, self.dnc_path = leads, dnc
        self.fields, self.leads = load(leads)
        _, self.dnc = load(dnc)
        self._idx = None  # contacted-lookup cache, cleared on every write

    # --- what is blocked -------------------------------------------------
    def dnc_hit(self, email: str) -> str:
        e, d = norm(email), domain_of(email)
        if d in NEVER_DOMAINS:
            return "never contact (Western Financial Group)"
        for row in self.dnc:
            if norm(row["email"]) == e and e:
                return f"do-not-contact: {row['reason']} ({row['date']})"
            # A whole-company opt-out blocks the domain, except free-mail domains.
            if row["domain"].strip().lower() == d and d and d not in FREE_MAIL and not row["email"].strip():
                return f"do-not-contact domain: {row['reason']} ({row['date']})"
            if d and d not in FREE_MAIL and domain_of(row["email"]) == d:
                return f"same company as do-not-contact {row['email']}: {row['reason']}"
        return ""

    def contacted(self, email: str) -> str:
        e, d = norm(email), domain_of(email)
        by_email, by_domain = self._index()
        row = by_email.get(e) or (by_domain.get(d) if d and d not in FREE_MAIL else None)
        return f"already emailed {row['company']} on {row['date_contacted']}" if row else ""

    def _index(self) -> tuple[dict, dict]:
        if self._idx is not None:
            return self._idx
        by_email, by_domain = {}, {}
        for row in self.leads:
            if row.get("date_contacted", "").strip():
                other = norm(row.get("public_email", ""))
                by_email.setdefault(other, row)
                if domain_of(other) not in FREE_MAIL:
                    by_domain.setdefault(domain_of(other), row)
        self._idx = (by_email, by_domain)
        return self._idx

    def row_block(self, row: dict) -> str:
        status = row.get("status", "").upper()
        for word in BLOCKED_STATUS:
            if word in status:
                return f"lead status: {row['status']}"
        if row.get("unsubscribed", "").strip():
            return "unsubscribed"
        if row.get("reply", "").strip():
            return "already replied (Banks handles replies)"
        return ""

    def why_blocked(self, email: str) -> str:
        if "@" not in email:
            return "no email address"
        reason = self.dnc_hit(email) or self.contacted(email)
        if reason:
            return reason
        for row in self.leads:
            if norm(row.get("public_email", "")) == norm(email):
                reason = self.row_block(row)
                if reason:
                    return reason
        return ""

    def sent_on(self, day: str) -> int:
        cols = ("date_contacted", "follow_up_1", "follow_up_2")
        return sum(1 for r in self.leads for c in cols if r.get(c, "").strip() == day)

    # --- picking and recording ---------------------------------------------
    def next(self, day: str, cap: int = DAILY_CAP) -> list[dict]:
        room = max(0, cap - self.sent_on(day))
        live, speculative, seen = [], [], set()
        for row in self.leads:
            email = row.get("public_email", "").strip()
            d = domain_of(email)
            if not email or "@" not in email or not row.get("status", "").upper().startswith("REAL"):
                continue
            if d in FREE_MAIL or d in seen:  # business addresses only; one email per company
                continue
            if self.dnc_hit(email) or self.contacted(email) or self.row_block(row):
                continue
            seen.add(d)
            role = row.get("role_posted", "")
            (speculative if role.lower().startswith("no posting") or not role else live).append(row)
        return (live + speculative)[:room]

    def record_sent(self, email: str, day: str, cap: int = DAILY_CAP, note: str = "") -> dict:
        reason = self.why_blocked(email)
        if reason:
            raise SystemExit(f"BLOCKED {email}: {reason}")
        if self.sent_on(day) >= cap:
            raise SystemExit(f"BLOCKED {email}: daily cap of {cap} reached for {day}")
        for row in self.leads:
            if norm(row.get("public_email", "")) == norm(email):
                row["date_contacted"] = day
                row["status"] = f"SENT {day} (Template D)" + (f" - {note}" if note else "")
                self._idx = None
                save(self.leads_path, self.fields, self.leads)
                return row
        raise SystemExit(f"{email} is not in alberta_leads.csv; add the lead first")

    def add_dnc(self, email: str, reason: str, evidence: str, day: str, company: str = "", whole_domain: bool = False) -> None:
        if reason not in DNC_REASONS:
            raise SystemExit(f"reason must be one of: {', '.join(sorted(DNC_REASONS))}")
        e = norm(email)
        if any(norm(r["email"]) == e and e for r in self.dnc):
            return
        for row in self.leads:
            if norm(row.get("public_email", "")) == e:
                company = company or row["company"]
                row["status"] = f"{reason.upper()} {day} - never contact again"
                if reason == "unsubscribed":
                    row["unsubscribed"] = day
                elif not row.get("reply", "").strip():
                    row["reply"] = f"{day}: {reason}"
        self.dnc.append({
            "email": "" if whole_domain else e, "domain": domain_of(email),
            "company": company, "reason": reason, "date": day, "evidence": evidence,
        })
        save(self.dnc_path, DNC_FIELDS, self.dnc)
        save(self.leads_path, self.fields, self.leads)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("next"); n.add_argument("--date", default=None); n.add_argument("--cap", type=int, default=DAILY_CAP)
    c = sub.add_parser("check"); c.add_argument("email")
    h = sub.add_parser("hook-check"); h.add_argument("line")
    s = sub.add_parser("sent"); s.add_argument("email"); s.add_argument("--date", default=None); s.add_argument("--note", default="")
    s.add_argument("--hook", default="", help="the company-specific line used in this email (plain text, no links)")
    s.add_argument("--source", default="", help="the page on the company's own website the line came from")
    s.add_argument("--synced", action="store_true", help="recording a send already in Zoho Sent (no hook needed)")
    d = sub.add_parser("dnc"); d.add_argument("email"); d.add_argument("--reason", required=True)
    d.add_argument("--evidence", required=True); d.add_argument("--date", default=None); d.add_argument("--company", default="")
    d.add_argument("--whole-domain", action="store_true", help="block every address at this company")
    sub.add_parser("stats")
    a = p.parse_args(argv)
    led = Ledger()
    day = getattr(a, "date", None) or today()

    if a.cmd == "next":
        rows = led.next(day, a.cap)
        w = csv.writer(sys.stdout)
        w.writerow(["company", "town", "role_posted", "public_email", "source_link"])
        for r in rows:
            w.writerow([r["company"], r["town"], r["role_posted"], r["public_email"], r["source_link"]])
        print(f"# {len(rows)} to send; {led.sent_on(day)} already sent on {day}; cap {a.cap}", file=sys.stderr)
    elif a.cmd == "check":
        reason = led.why_blocked(a.email)
        print(f"BLOCKED: {reason}" if reason else "OK")
        return 1 if reason else 0
    elif a.cmd == "hook-check":
        problem = hook_problem(a.line)
        print(f"BLOCKED: {problem}" if problem else "OK")
        return 1 if problem else 0
    elif a.cmd == "sent":
        if a.synced:
            note = "synced from Zoho Sent" + (f": {a.note}" if a.note else "")
        else:
            hook = " ".join(a.hook.split())
            problem = hook_problem(hook)
            if problem:
                raise SystemExit(f"BLOCKED {a.email}: {problem}")
            source = a.source.strip()
            if not re.fullmatch(r"https?://\S+", source):
                raise SystemExit(f"BLOCKED {a.email}: give --source with the https:// page you read the company line on")
            note = f"hook: {hook} (source: {source})" + (f"; {a.note}" if a.note else "")
        led.record_sent(a.email, day, note=note)
        print(f"recorded {a.email} on {day}")
    elif a.cmd == "dnc":
        led.add_dnc(a.email, a.reason, a.evidence, day, a.company, a.whole_domain)
        print(f"{a.email} added to do-not-contact ({a.reason})")
    elif a.cmd == "stats":
        contacted = sum(1 for r in led.leads if r.get("date_contacted", "").strip())
        print(f"leads {len(led.leads)} · emailed {contacted} · do-not-contact {len(led.dnc)} · "
              f"sent today {led.sent_on(today())}/{DAILY_CAP} · ready now {len(led.next(today(), 10**6))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
