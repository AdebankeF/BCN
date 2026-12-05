"""Rule check for BCN content batches, run before anything reaches Banks.

    python3 marketing/content/tools/check_post.py marketing/content/batches/2026-11-12.md

A batch is Markdown. Each piece starts with a numbered `## n · ...` heading and carries a
`Source:` line (where every fact came from) and its post text. Exit code 1
if any piece breaks a rule. This catches the mechanical breaches; the
content-checker agent still reads every piece for the ones a script can't
see (employer names from the groups, tone, consent).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FACTS = HERE.parent / "cleared_facts.md"

LOCKED_GUARANTEE = "placed candidates come with a 90-day replacement guarantee."
REFERRAL_LINE = "no vouching, no guarantees"
ALLOWED_HOSTS = (
    "careers.blackcatalystnetwork.ca", "blackcatalystnetwork.ca", "black-catalyst-network.kit.com",
    "forms.gle/svaFpCjj4Ar6eRz27", "youtube.com/@BlackCatalystNetwork", "calendar.app.google",
)
ALLOWED_EMAILS = {"info@blackcatalystnetwork.ca"}

BANNED = [  # (pattern, why)
    (r"\baccelerator\b", "parked offer: Accelerator"),
    (r"\bpre-?arrival\b", "parked offer: Pre-Arrival"),
    (r"\bmentor conversations?\b", "parked offer: Mentor Conversations"),
    (r"\bbuy social\b", "Buy Social Canada was removed; BEBC #B8001 is the only certification"),
    (r"\blicen[cs]e (number|no\.?|#)|\blicensed (employment )?agency\b", "no licence claims"),
    (r"\b(PNP|LMIA|RCIP|AIP)\b|\bsponsorship\b|\bwork permits?\b|\bimmigration (advice|help|support|consult\w*)",
     "no immigration or sponsorship help"),
    (r"\bwe(?:'ve| have)? placed\b|\bhired through bcn\b|\bour placements\b|\bsuccessful placements\b|\blanded (a )?jobs? through\b",
     "no placement claims (none yet)"),
    (r"\bonly way\b|\bcan(?:no|')t get a job without\b|\bneed a referral to\b|\bwithout a referral,? you\b",
     "referrals are one route among several"),
    (r"\bwhats ?app\b", "say 'sector community groups'; no WhatsApp figures or messages"),
    (r"\bolamide\b", "she goes by Lami in public"),
    (r"\bco-?founders?\b", "Banks is the sole founder"),
    (r"\bPMB\s*92768\b", "no mailing address in posts"),
    (r"\bwestern financial\b", "never mention Western Financial Group"),
    (r"\$\s?\d", "no fee amounts or salaries"),
    (r"\bflat[\s-]+(?:placement\s+|hiring\s+|one-?time\s+)?fee", "no 'flat fee': pricing depends on the role (Banks, 2026-11-08)"),
    (r"\b\d[\d,.]*\s?(?:k\b|dollars?\b|bucks\b|CAD\b|USD\b)|\b(?:CAD|USD|C\$)\s?\d", "no fee amounts or salaries"),
    (r"\b(?:percent(?:age)?|%)\s+of\s+(?:the\s+)?(?:first[- ]year\s+|annual\s+|base\s+)?(?:salary|pay|wages?|compensation)\b|\bcontingency fee\b",
     "no fee percentages: pricing depends on the role"),
    (r"\b(?:fees?|pricing|prices?|costs?|rates?)\s+(?:start(?:s|ing)?|from|as low as)\b|\bstarting at\b",
     "no price hints: say 'pricing depends on the role'"),
    (r"\b\d{3}[-.\s)]\s?\d{3}[-.\s]\d{4}\b", "no phone numbers in posts"),
]


def cleared_figures() -> tuple[set[str], set[str]]:
    text = FACTS.read_text(encoding="utf-8")
    block = text.split("<!-- figures:start -->")[1].split("<!-- figures:end -->")[0]
    keys = [line[2:].split(" : ")[0] for line in block.splitlines() if line.startswith("- ")]
    percents = {m for k in keys for m in re.findall(r"(\d+)%", k)}
    plus = {k for k in keys if k.endswith("+")}
    return percents, plus


def pieces(batch: str) -> list[tuple[str, str]]:
    parts = re.split(r"(?m)^## ", batch)
    # Only numbered pieces ("## 1 · LinkedIn ..."); "Questions for Banks" and the report are skipped.
    return [(p.splitlines()[0].strip(), p) for p in parts[1:] if re.match(r"\d", p)]


def check_piece(text: str) -> list[str]:
    problems: list[str] = []
    low = text.lower()
    percents, plus = cleared_figures()

    for pattern, why in BANNED:
        if re.search(pattern, text, re.I):
            problems.append(why)

    for pct in re.findall(r"(\d+(?:\.\d+)?)\s?%", text):
        if pct not in percents:
            problems.append(f"{pct}% is not a cleared figure")
    for p in re.findall(r"\d[\d,]*\+", text):
        if p not in plus:
            problems.append(f"{p} is not a cleared figure (say 3,000+)")
    for n, noun in re.findall(r"\b(\d[\d,]*)\s+(members|professionals|people|newcomers|employers|companies|hires|placements)\b", text, re.I):
        if n not in {"565"} and not re.search(re.escape(n) + r"\s*\+", text):
            problems.append(f"'{n} {noun}' is not a cleared figure")

    scrubbed = low.replace(LOCKED_GUARANTEE, "").replace(REFERRAL_LINE, "")
    if "guarantee" in scrubbed:
        problems.append("the only guarantee wording is the locked BCN Talent sentence")
    if LOCKED_GUARANTEE in low and "referral" in low:
        problems.append("BCN Talent guarantee mixed with community referrals")
    if re.search(r"\bpre-?screened\b", low) and ("bcn talent" not in low or "referral" in low):
        problems.append("'pre-screened' is only for BCN Talent candidates")

    for email in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text):
        if email.lower() not in ALLOWED_EMAILS:
            problems.append(f"email address {email} in a post")
    urls = re.findall(r"https?://\S+", text)
    if not urls:
        problems.append("no free next step link")
    for url in urls:
        if not any(host.lower() in url.lower() for host in ALLOWED_HOSTS):
            problems.append(f"link not on the free-steps list: {url}")
    if not re.search(r"(?mi)^source:\s*\S", text):
        problems.append("missing 'Source:' line")
    return sorted(set(problems))


def check_batch(batch: str) -> dict[str, list[str]]:
    return {title: check_piece(body) for title, body in pieces(batch)}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    results = check_batch(Path(argv[1]).read_text(encoding="utf-8"))
    bad = 0
    for title, problems in results.items():
        print(("FAIL  " if problems else "ok    ") + title)
        for p in problems:
            print(f"      - {p}")
        bad += bool(problems)
    print(f"{len(results) - bad}/{len(results)} pieces pass")
    return 1 if bad or not results else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
