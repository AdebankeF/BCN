# BCN content team

A weekly batch of social posts, drafted and checked by Claude, approved by Banks. Approved by the Roast Room on 2026-11-08 (option B, the small content team) with these conditions. Banks makes the final call.

**Cap: 6 pieces a week.** (Only Banks changes this line. She may raise it to 12 once the checker has caught 10/10 planted breaches in two weekly runs in a row and her review stayed under 60 minutes both weeks.)

## Who does what

| Step | Who | Where |
|---|---|---|
| Pick one source a week | Banks (or the queue) | `sources.md` (`NEXT:` line to jump the queue) |
| Draft 6 pieces from it | `content-writer` agent | `batches/<date>.md` |
| Check every piece | `content-checker` agent + `tools/check_post.py` | report appended to the batch |
| Approve, edit or drop; post | Banks | LinkedIn, Instagram, Facebook, X |
| Log review minutes | Banks | `review_log.csv` |

Run it with `/bcn-content`. A weekly scheduled task runs it on Thursdays so the batch is ready for Friday.

## The guardrails

- **Facts:** only what's in `cleared_facts.md`. Every piece has a `Source:` line.
- **Files:** agents read only what `allowlist.md` allows. No survey rows, group insights, leads or the master file.
- **Stories:** only from `stories_consented.md`, by role only, at most one a week.
- **Every post links one free step** (career app, resume template, Talent Pool, newsletter, story form, YouTube; employers: the booking page).
- **One post a week asks settled professionals to refer, mentor or share an opening.** Referrals are one route among several.
- **Nothing publishes itself.** No agent posts, schedules, replies or sends DMs.
- **Planted test:** `tests/planted_batch.md` holds 10 posts with one breach each. `python3 -m unittest marketing/content/tools/test_check_post.py` proves the script catches all 10 and passes `tests/clean_batch.md`.
- **Kill rule:** if Banks's review (content plus outreach) runs over 60 minutes two weeks in a row, the weekly run stops.

## Measure (review on 2026-12-08 with the outreach numbers)

Banks's review minutes, pieces approved unedited, and clicks to the career app and Talent Pool (Cloudflare Web Analytics once the new site is live; career app sign-ups meanwhile).
