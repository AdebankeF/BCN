---
name: bcn-outreach
description: The BCN Talent employer email run. Use when the daily outreach scheduled task fires, or when Banks says "run outreach", "send today's employer emails", "check outreach replies", or "/bcn-outreach". Reads the Zoho inbox for replies, records unsubscribes and "not interested" answers on the do-not-contact list, then sends up to 20 Template D emails a day from info@ to verified Alberta leads, logging every send in outreach/alberta_leads.csv so no company is ever emailed twice.
---

# BCN Talent outreach run

Banks (founder) set the rules; she makes the final call on everything. This is the **only** thing that sends employer emails. If another routine or session is also sending, stop and tell Banks.

## The log (never skip it)

- `outreach/alberta_leads.csv`: every lead, and who was emailed when (`date_contacted`).
- `outreach/do_not_contact.csv`: never email these again (unsubscribed, not interested, bounced, standing rules).
- `outreach/tools/ledger.py` reads and writes both. **Every send goes through it.** It refuses anyone already emailed (same company domain counts), anyone on the do-not-contact list, SUSPECT leads, Western Financial Group, and anything past **20 sends a day** (Banks, 2026-11-10; was 10).

The log lives on `main`. Always start from the latest `main` and merge your changes back into `main` in the same run, or the next run will email the same people again.

## Steps

1. **Start from main.** If the repo isn't in your container, attach `AdebankeF/BCN` with the `add_repo` tool (push access) and clone it. `git fetch origin main && git checkout -B <your session branch> origin/main`.
   **Safety net:** list Zoho Sent (folder `508667000000002012`) for the last 7 days. If any "Your next hire" / "opening" email there isn't in the log (`python3 outreach/tools/ledger.py check <address>` prints OK for it), the log is behind: record those with `ledger.py sent <address> --date <their date> --note "synced from Zoho Sent"` before anything else. If more than 20 are missing, send nothing and tell Banks something else may be sending. Read `CLAUDE.md` (Outreach section) and `outreach/email_templates.md` (signature, style rules, Template D).
2. **Read replies first** (Zoho Mail connector, account info@blackcatalystnetwork.ca, accountId `508667000000002002`, Inbox folder `508667000000002008`). Look at mail from the last 7 days whose sender address or domain matches a lead with a `date_contacted`.
   - "Unsubscribe", "remove me", "stop": `python3 outreach/tools/ledger.py dnc <email> --reason unsubscribed --whole-domain --evidence "<subject, date>"`.
   - "Not interested", "no thanks", "we don't use agencies", "not hiring": `... --reason "not interested" --whole-domain --evidence "..."`.
   - A bounce (mailer-daemon, "address not found") for a lead: `... --reason bounced --evidence "..."` (no `--whole-domain`).
   - Auto-replies and out-of-office: ignore.
   - Anything else (interested, a question, asking the fee): write the date and a one-line summary in that lead's `reply` column. **Never answer it and never quote a fee.** Banks replies herself. List it at the top of your final message. For a price question, remind Banks of the approved line in `email_templates.md` ("If an employer asks about price"): pricing depends on the role, nothing upfront, pay only if you hire, details on a call.
3. **Pick today's list:** `python3 outreach/tools/ledger.py next`. It already applies the cap, so it returns at most 20 minus what was sent today. If it returns nothing, skip to step 5.
4. **Send, one at a time.** For each row:
   1. `python3 outreach/tools/ledger.py check <email>` must print `OK`. If not, skip it.
   2. Fill Template D. Subject: `your next hire at [Company]`, or `your [role] opening` only when the posting is under 30 days old and not marked closed; otherwise use the no-posting version. Greeting: the first name only when the address shows one (`kristen@...`), else "there". Town from the `town` column. Signature block exactly as in `email_templates.md`, including the address and the "reply unsubscribe" line (CASL). Nothing outside Template D's confirmed facts.
   3. Send with `ZohoMail_send_mail`: `fromAddress` info@blackcatalystnetwork.ca, `toAddress` the lead's `public_email` only, `contentType` html, plain paragraphs with no images or tracking.
   4. Right after it succeeds: `python3 outreach/tools/ledger.py sent <email>`. If the send failed, don't record it; note it for Banks.
5. **Save the log to main.** Commit both CSVs ("Outreach run YYYY-MM-DD: N sent, N do-not-contact"), push your branch, open a pull request into `main` and merge it straight away (CLAUDE.md: merge your own PRs). If the merge conflicts on the CSVs, rebase onto `origin/main` and run `ledger.py` again for each row you sent today. Never drop a send or a do-not-contact row. If you can't open or merge a pull request (no GitHub tools), push the branch and put "LOG NOT ON MAIN: merge <branch>" at the top of your final message; the next run's safety net will catch the gap.
6. **Final message to Banks** (short): replies needing her (first), who was emailed today, new do-not-contact entries, `python3 outreach/tools/ledger.py stats`, and anything blocked.

## Never

- Email anyone the log blocks, or more than 20 in a day (follow-ups would count toward the 20; there are none until Banks asks for them).
- Contact Western Financial Group, SUSPECT leads, candidates, or members.
- Answer replies, quote a fee, say "flat fee", give any price, percentage or range (there is no fixed price yet; it depends on what the employer pays the hire, Banks 2026-11-08), claim a licence number, placements, immigration help, or anything Template D doesn't say.
- Use Gmail for employer email.
- Guess or build an email address. Only the `public_email` from the lead's own site.
