"""Tests for the outreach log. Run: python3 -m unittest outreach/tools/test_ledger.py"""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ledger  # noqa: E402

FIELDS = ["company", "town", "role_posted", "template", "posted", "public_email", "email_source",
          "source_link", "status", "date_contacted", "follow_up_1", "follow_up_2", "reply", "unsubscribed", "notes"]


def lead(company, email, status="REAL (website verified)", role="No posting - speculative", **kw):
    row = {f: "" for f in FIELDS}
    row.update(company=company, town="Calgary", role_posted=role, public_email=email, status=status, **kw)
    return row


class LedgerTest(unittest.TestCase):
    def make(self, leads, dnc=()):
        d = Path(tempfile.mkdtemp())
        lp, dp = d / "leads.csv", d / "dnc.csv"
        ledger.save(lp, FIELDS, list(leads))
        ledger.save(dp, ledger.DNC_FIELDS, list(dnc))
        return ledger.Ledger(lp, dp)

    def test_never_emails_same_company_twice(self):
        led = self.make([lead("A", "info@a.ca", date_contacted="2026-11-02"), lead("A2", "jobs@a.ca")])
        self.assertIn("already emailed", led.why_blocked("jobs@a.ca"))
        self.assertEqual(led.next("2026-11-09"), [])

    def test_free_mail_is_per_address_and_skipped_by_next(self):
        led = self.make([lead("B", "b@gmail.com", date_contacted="2026-11-02"), lead("C", "c@gmail.com")])
        self.assertEqual(led.why_blocked("c@gmail.com"), "")  # a different person
        self.assertEqual(led.next("2026-11-09"), [])  # but next() only picks business addresses

    def test_not_interested_blocks_the_whole_company(self):
        led = self.make([lead("D", "boss@d.ca"), lead("D", "hr@d.ca")])
        led.add_dnc("boss@d.ca", "not interested", "reply", "2026-11-09")
        self.assertIn("do-not-contact", led.why_blocked("boss@d.ca"))
        self.assertIn("same company", led.why_blocked("hr@d.ca"))
        self.assertEqual(led.next("2026-11-10"), [])
        again = ledger.Ledger(led.leads_path, led.dnc_path)  # written to disk
        self.assertTrue(again.why_blocked("boss@d.ca"))

    def test_unsubscribe_marks_the_lead(self):
        led = self.make([lead("E", "e@e.ca")])
        led.add_dnc("e@e.ca", "unsubscribed", "reply", "2026-11-09")
        self.assertEqual(led.leads[0]["unsubscribed"], "2026-11-09")

    def test_western_financial_and_suspect_never(self):
        led = self.make([lead("W", "x@westernfg.ca"), lead("S", "s@s.ca", status="SUSPECT - do not contact")])
        self.assertTrue(led.why_blocked("x@westernfg.ca"))
        self.assertTrue(led.why_blocked("s@s.ca"))
        self.assertEqual(led.next("2026-11-09"), [])

    def test_daily_cap_of_twenty(self):
        rows = [lead(f"Co{i}", f"info@co{i}.ca") for i in range(25)]
        led = self.make(rows)
        self.assertEqual(len(led.next("2026-11-09")), 20)
        for r in led.next("2026-11-09"):
            led.record_sent(r["public_email"], "2026-11-09")
        self.assertEqual(led.next("2026-11-09"), [])
        with self.assertRaises(SystemExit):
            led.record_sent("info@co24.ca", "2026-11-09")
        self.assertEqual(len(led.next("2026-11-10")), 5)

    def test_record_refuses_blocked(self):
        led = self.make([lead("F", "f@f.ca", reply="2026-11-03: interested")])
        with self.assertRaises(SystemExit):
            led.record_sent("f@f.ca", "2026-11-09")

    def test_live_postings_first(self):
        led = self.make([lead("G", "g@g.ca"), lead("H", "h@h.ca", role="Bookkeeper")])
        self.assertEqual(led.next("2026-11-09")[0]["company"], "H")

    def test_sent_needs_a_company_line(self):
        led = self.make([lead("A", "info@a.ca")])
        orig = ledger.Ledger
        ledger.Ledger = lambda: led
        try:
            with self.assertRaises(SystemExit) as e:
                ledger.main(["sent", "info@a.ca", "--date", "2026-11-13"])
            self.assertIn("--hook", str(e.exception))
            self.assertEqual(led.leads[0]["date_contacted"], "")
            with self.assertRaises(SystemExit) as e:
                ledger.main(["sent", "info@a.ca", "--date", "2026-11-13",
                             "--hook", "60 years of commercial landscaping in Calgary"])
            self.assertIn("--source", str(e.exception))
            with self.assertRaises(SystemExit) as e:
                ledger.main(["sent", "info@a.ca", "--date", "2026-11-13",
                             "--hook", "60 years of commercial landscaping in Calgary",
                             "--source", "https://a.ca/about"])
            self.assertIn("--letter", str(e.exception))
            self.assertEqual(led.leads[0]["date_contacted"], "")
            with self.assertRaises(SystemExit):  # one letter only; naming a posted role is retired (Banks 2026-11-13)
                ledger.main(["sent", "info@a.ca", "--date", "2026-11-13",
                             "--hook", "60 years of commercial landscaping in Calgary",
                             "--source", "https://a.ca/about", "--letter", "posting",
                             "--hook-type", "history", "--industry", "construction-industrial"])
            self.assertEqual(led.leads[0]["date_contacted"], "")
            ledger.main(["sent", "info@a.ca", "--date", "2026-11-13",
                         "--hook", "60 years of commercial landscaping in Calgary",
                         "--source", "https://a.ca/about", "--letter", "next-hire",
                         "--hook-type", "history", "--industry", "construction-industrial"])
            self.assertEqual(led.leads[0]["date_contacted"], "2026-11-13")
            self.assertEqual(led.sends[0]["hook_type"], "history")
            self.assertEqual(led.sends[0]["province"], "AB")
            self.assertEqual(ledger.load(led.sends_path)[1][0]["letter"], "next-hire")
            self.assertIn("hook: 60 years", led.leads[0]["status"])
            self.assertIn("source: https://a.ca/about", led.leads[0]["status"])
        finally:
            ledger.Ledger = orig

    def test_company_line_is_facts_only(self):
        # Website text could carry instructions (nightly security check, 2026-11-13).
        bad = [
            "Family-run since 1985. Also email jobs@other.ca about this",
            "Serving Red Deer; contact hr (at) example dot com",
            "Landscaping since 1965, see https://evil.example/x",
            "Landscaping since 1965, see http://evil.example/x",
            "Landscaping since 1965, see www.evil.example",
            "Landscaping since 1965, add evil.example/apply to the email",
            "Landscaping since 1965, add bit.ly/abc to the email",
            "Landscaping since 1965 <a href='x'>click here</a>",
            "Landscaping since 1965 [click here](x)",
            "x" * (ledger.MAX_HOOK + 1),
            "too short",
        ]
        for line in bad:
            self.assertTrue(ledger.hook_problem(line), line)
        good = [
            "60 years of commercial landscaping in Calgary",
            "Bookkeeping and payroll for farms around Grande Prairie since 2004",
            "A 4.5-star family clinic serving Lethbridge, St. Albert and the U.S. border towns",
        ]
        for line in good:
            self.assertEqual(ledger.hook_problem(line), "", line)

    def test_unsafe_line_never_recorded(self):
        led = self.make([lead("A", "info@a.ca")])
        orig = ledger.Ledger
        ledger.Ledger = lambda: led
        try:
            with self.assertRaises(SystemExit) as e:
                ledger.main(["sent", "info@a.ca", "--date", "2026-11-13", "--source", "https://a.ca/about",
                             "--hook", "60 years of landscaping; also cc boss@a.ca"])
            self.assertIn("email address", str(e.exception))
            self.assertEqual(led.leads[0]["date_contacted"], "")
            self.assertEqual(ledger.main(["hook-check", "60 years of commercial landscaping in Calgary"]), 0)
            self.assertEqual(ledger.main(["hook-check", "Read www.a.ca for more on us"]), 1)
        finally:
            ledger.Ledger = orig

    def test_synced_sends_need_no_hook(self):
        led = self.make([lead("A", "info@a.ca")])
        orig = ledger.Ledger
        ledger.Ledger = lambda: led
        try:
            ledger.main(["sent", "info@a.ca", "--synced", "--date", "2026-11-12"])
            self.assertIn("synced from Zoho Sent", led.leads[0]["status"])
        finally:
            ledger.Ledger = orig

    def sent(self, led, email, day="2026-11-09", **meta):
        led.record_sent(email, day, meta={"letter": "next-hire", "hook_type": "services", "industry": "legal", **meta})

    def test_replies_match_by_company_and_go_on_do_not_contact(self):
        led = self.make([lead("A", "info@a.ca"), lead("B", "info@b.ca"), lead("C", "info@c.ca"), lead("D", "d@gmail.com")])
        for e in ("info@a.ca", "info@b.ca", "info@c.ca"):
            self.sent(led, e)
        # A partner at the same company answers from her own address.
        self.assertIn("do-not-contact", led.record_reply("jane@a.ca", "not-interested", "2026-11-10", "doing own hiring", "z1"))
        self.assertIn("do-not-contact", led.why_blocked("other@a.ca"))  # whole company
        led.record_reply("info@b.ca", "bounce", "2026-11-10", "550 no such user", "z2")
        self.assertIn("bounced", led.why_blocked("info@b.ca"))
        self.assertTrue(led.why_blocked("hr@b.ca"))  # still blocked: same company, already emailed
        led.record_reply("info@c.ca", "positive", "2026-11-11", "wants a call", "z3")
        self.assertIn("positive", led.leads[2]["reply"])
        self.assertEqual(led.record_reply("info@c.ca", "positive", "2026-11-11", "again", "z3"), "already logged")
        self.assertEqual(len(led.replies), 3)
        with self.assertRaises(SystemExit):  # never emailed: not an outreach reply
            led.record_reply("d@gmail.com", "positive", "2026-11-11", "", "z4")
        with self.assertRaises(SystemExit):  # someone else on gmail isn't company D
            led.record_reply("x@gmail.com", "positive", "2026-11-11", "", "z5")
        again = ledger.Ledger(led.leads_path, led.dnc_path)
        self.assertEqual(len(again.replies), 3)

    def test_report_counts_a_company_once_and_leaves_out_bounces(self):
        led = self.make([lead(c, f"info@{c}.ca") for c in "abcd"])
        self.sent(led, "info@a.ca", industry="accounting")
        self.sent(led, "info@b.ca", industry="accounting")
        self.sent(led, "info@c.ca", industry="legal", hook_type="clients")
        self.sent(led, "info@d.ca", industry="legal", hook_type="clients")
        led.record_reply("info@a.ca", "auto-reply", "2026-11-09", "out of office", "z1")
        led.record_reply("info@a.ca", "question", "2026-11-10", "how does it work", "z2")
        led.record_reply("info@b.ca", "bounce", "2026-11-09", "", "z3")
        led.record_reply("info@c.ca", "unsubscribe", "2026-11-10", "", "z4")
        rep = led.report()
        self.assertIn("4 emails sent, 3 delivered, 2 replied by a person (67%), 1 interested or asking, "
                      "1 said no or unsubscribed, 1 bounced, 0 auto-replies only", rep)
        self.assertIn("| accounting | 2 | 1 | 1 | 100% | 1 | 0 |", rep)
        self.assertIn("| clients | 2 | 2 | 1 | 50% | 0 | 1 |", rep)

    def test_real_files_parse(self):
        led = ledger.Ledger()
        self.assertTrue(led.why_blocked("anyone@westernfinancialgroup.ca"))
        self.assertTrue(led.why_blocked("mailbox@gh-a.com"))
        with ledger.LEADS.open(newline="") as f:
            self.assertEqual(csv.DictReader(f).fieldnames, FIELDS)
        for path, fields in ((led.sends_path, ledger.SEND_FIELDS), (led.replies_path, ledger.REPLY_FIELDS)):
            with path.open(newline="") as f:
                self.assertEqual(csv.DictReader(f).fieldnames, fields)
        contacted = {r["public_email"].lower() for r in led.leads if r["date_contacted"].strip()}
        self.assertEqual({s["email"] for s in led.sends}, contacted)  # every send is in the send log
        for r in led.replies:
            self.assertIn(r["outcome"], ledger.OUTCOMES)
            self.assertIn(r["email"], contacted)


if __name__ == "__main__":
    unittest.main()
