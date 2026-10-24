# Parked offers (Banks, 2026-10-24)

Off the website and the career app until members are interested. Banks decides when any of them comes back. Don't promote them, and don't rebuild them from this file without her say-so.

| Offer | Why it's parked | Bring it back |
|---|---|---|
| Employment Accelerator (paid) | Most newcomers can't put money down yet, or don't see the value in paying. | See "Restoring" below. Confirm the price and format with Banks first. |
| Pre-Arrival track | It was a track or phase of the Accelerator, not a program of its own, so it parks with it. | Comes back with the Accelerator. |
| Mentor Conversations (free) | The mentors didn't agree to it. | Only once the mentors have agreed. |

## What the old copy said
From the Google Doc "Black Catalyst Network Website Content" in Banks's Drive (written for the WordPress/Strapi site, before the 2026-10-07 decisions). Its figures conflict with each other, so none of them stands:
- **Accelerator, website copy:** "Employment Accelerator — CAD $400 | 6 weeks". "Six weeks. Two tracks. One system." Members leave with two ATS-ready resumes (Master + Target), a weekly job tracker, outreach scripts, an interview story bank and direct mentor feedback. CTA: "Apply for the Accelerator". The application form asks for the track (Pre-Arrival / In-Canada) and whether they can commit 3–10 hours a week for 6 weeks.
- **Accelerator, older master:** a "4-week virtual pre-arrival phase" plus an "8-week post-arrival employment bootcamp". Stripe charges $200 CAD; the website showed $200 USD. No money-back guarantee, no placement guarantee. Lifetime community access was the trust anchor.
- **Pre-Arrival:** "Arrive ready. Not scrambling." (with In-Canada: "Fix positioning. Build traction fast."). An April 2026 draft page, "Start Your Canadian Career Before You Even Arrive", showed $500 USD and a 14-day money-back guarantee. The doc itself marks that as out of date.
- **Mentor Conversations:** a free offer with its own page (`/mentors`, "The Mutual Success Contract") and a "Mentor Updates" sign-up form.
- **Live Workshops (CAD $50):** also in that doc, but the master says there's no $50 product. Not parked here; it was never agreed.

The doc also uses Calendly, "5,000+", Buy Social Canada and "Olamide". All of these break current rules (see CLAUDE.md), so fix them before reusing any of its copy.

## Restoring
- **Career app:** the Accelerator screen was `templates/screens/cta.html` and `cta_view` in `core/views.py`, removed in commit `ae98761`. `/cta/` now redirects to results. The results button and the Talent Pool's next step pointed to it, and so did the Terms section "Employment Accelerator". `git show ae98761` has all of it.
- **Website:** the Programs & Pricing page was removed on 2026-10-24 (the site is aimed at employers). To bring an offer back, restore it in `AdebankeF/BCN-website` from that repo's history (`src/pages/programs.astro` and the `programs` collection, removed in PR #2) or add it to the For job seekers page, then remove the matching rule from `tests/site.test.mjs`, or the build fails on purpose.
