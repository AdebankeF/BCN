# BCN: project context for Claude

## Who and what
- **Black Catalyst Network (BCN)** is a community of **3,000+ Black professionals** in Canada, mostly Nigerian immigrants.
- **BCN Talent** is the recruitment business that grows out of it. It places community members into hard-to-fill roles.
- **Founder:** Adebanke "Banks" Falade. **Banks makes the final call on every decision.** Raise a concern once if needed, then follow her decision.
- **Business contact** (public, used in email signatures): 403-889-4257 · info@blackcatalystnetwork.ca · https://blackcatalystnetwork.ca · 600 1st Ave, Ste 330 PMB 92768, Seattle, WA 98104-2246.
- **BEBC Black Business Certification:** #B8001 (Black Entrepreneurs and Businesses of Canada Society).

## Full history from Claude chat
- **`context/BCN_MASTER.md`** is the single source of truth carried over from the claude.ai BCN project (updated 2026-10-07). Read it before any BCN work that isn't purely BCN Talent outreach. `context/BCN_MASTER_2026-07-27_original.pdf` is the older PDF version it was built from.
- Brand files are in `brand/` (logos, palette). On navy or dark backgrounds use `BCN_logo_white.png` / `BCN_mark_white.png` (accent cut out; Banks, 2026-10-24). `BEBC_certification_emblem.png` is the official BEBC certified emblem (from her BEBC Drive folder); show it with #B8001. Palette: #0579ac blue · #032742 navy · #65bc46 light green · #1f7b44 dark green · #75441b brown · #f2af32 gold.
- **Intake survey: 565 is the latest figure** (Banks, 2026-10-07). It replaces the older 506. **Banks cleared the survey percentages for public use (2026-10-23)**, e.g. in the "Who joins BCN" video. The WhatsApp/community-group figures stay internal.
- Rules from the master that apply everywhere:
  - No stat goes public until Banks confirms it, and never invent figures.
  - Tunde, Olamide and Joel are NCL co-hosts, **not** BCN co-founders. Banks is the sole founder.
  - **Olamide goes by "Lami"** in anything public (videos, posts, site). Keep "later joined by Joel" in the timeline; his date goes in the sentence only (Banks, 2026-10-22).
  - Never publish individual WhatsApp messages, employer names from the groups, salaries, or member emails.
  - Keep the admin phone off the website. Email signatures are fine.
  - Fellowship essays (ERA, MATS, BASE, Amii): brainstorming and research only, no essay drafting.
  - Make targeted edits, not rewrites. Flag conflicts and let Banks decide.
- **Open conflicts between the master and this file (Banks to confirm):**
  - **Guarantee (LOCKED by Banks, 2026-10-07):** BCN Talent: "Placed candidates come with a 90-day replacement guarantee." BCN referrals: "Community referrals, no vouching, no guarantees." Never mix the two.
  - **BCN Talent fee (Banks, 2026-10-07):** a flat fee paid by the employer on hire, not a percentage of salary. Candidates never pay. Amount not set yet; ask Banks, never invent one.
  - **Booking tool (Banks, 2026-10-07):** Google Calendar Appointment Schedules. Not Calendly.
  - **Community size (Banks, 2026-10-07):** say "3,000+" everywhere. Not 5,000+.
  - **Buy Social Canada (Banks, 2026-10-07):** removed. Never claim it. The only certification is BEBC #B8001.
  - **"Pre-screened" (Banks, 2026-10-07):** OK for BCN Talent candidates, because an in-house HR person screens them. Never use it for community referrals, which stay "no vouching, no guarantees."
  - **Website CMS (Banks, 2026-10-07):** WordPress fully replaces the old "Strapi paste pack."
    - **Under review (Banks, 2026-10-24):** Banks isn't sure about WordPress. A static Astro site with a browser blog editor (Decap CMS at `/admin`) is in `website/` (README there) as a candidate replacement. WordPress stays live until Banks decides. `cd website && npm test` checks the locked rules on every page. **Framework: Astro** (Banks with Adeoluwa, 2026-10-24: Python for Markdown is too much work, Next.js too heavy). Versions are pinned exactly; upgrade Astro on purpose, run `npm test`, then merge. Never deploy the website either: Banks connects Netlify herself.
  - Still open from §16: website nav.

## Data
- `data/member_survey.tsv` holds 565 intake-survey responses from **newer members only**. It's a sample, not the whole community. It contains no names or emails.
- **Career app:** `app/bcn_career/` (Django, rebuilt from the OpenCode session; live copy is on Banks's Mac). The Talent Pool opt-in is in `app/bcn_career/talent/`. See `app/README.md`. Roles: `core/management/commands/seed_jobs.py` plus `core/jobs_lanes.py`, summaries in `core/role_summaries.py`. **Skilled trades stay out of the app** (Banks, 2026-10-22). Market data, applied on top of the role files by `seed_jobs`: `core/market_scan.py` holds the scan of the 49 lane roles (251 postings) and the audit of the original roles (409 postings, `AUDIT_2026_10`); refresh both every few months. Certificates the market treats as preferred never gate scores; background checks, driver's licences and clearances go in notes. Audit additions and retired roles: `core/jobs_audit_additions.py` (mechanical/civil engineer split, accounts receivable, immigration case worker). Communications, community and stakeholder roles: `core/jobs_comms_engagement.py`. Risk & Privacy roles: `core/jobs_risk_privacy.py`. Hiring there is person by person (lawyers move into privacy without exams), so certificates never cap those scores (Banks, 2026-10-22). US job titles per role: `core/us_titles.py`. **Header has one "Explore careers" link** (Banks, 2026-10-23: no more top tabs); Emerging careers, International employers and the resume template are tabs on those pages (`components/explore_tabs.html`). International employers hiring from Canada (`/careers/hiring-from-canada/`, international only, Banks 2026-10-23; Canadian employers kept unused in `CANADIAN_EMPLOYERS`): `core/employers.py`, curated from the 81-entry global scan in `core/data/`; only employers with Canada evidence, no salaries or percentages, re-check every few months. Free ATS resume template page (`/careers/resume-template/`, public, no account; files in `static/downloads/`, replace at the same names to update; a tab on the Explore careers pages, the upload step, a low-read banner on the skills step, the Emerging page and the footer; not in the homepage body (Banks: keep it short)). Emerging careers page (`/careers/emerging/`): `core/emerging.py`, sourced from LinkedIn Jobs on the Rise, the WEF Future of Jobs Report and BLS; names the source, never figures; review it each year.
- **Homepage FAQ and schema (AEO/SEO handover, 2026-10-24):** the FAQ questions and answers live in `core/faq.py`, which builds both the visible FAQ on the landing page and its FAQPage schema, so they always match. `base.html` carries site-wide Organization/WebSite schema; add BCN's social profiles to its `sameAs` only once Banks confirms them (confirmed so far: LinkedIn https://www.linkedin.com/company/black-catalyst-network/, Facebook https://www.facebook.com/Blackcatalystnetwork, X https://x.com/blackcatalystIn, Instagram https://www.instagram.com/blackcatalystnetwork; YouTube still to come; the website footer's links are in `website/src/site.config.ts`). Sign-up and sign-in stay out of the sitemap. No community figure on the homepage (Banks, 2026-10-22).
- `analysis/analyze_members.py` maps members to career tracks plus 2026 demand signals. Its output is in `analysis/output/`, and the findings are in `README.md`.

## Roast Room (Banks, 2026-10-22)
- When Banks brings an idea or decision to test ("roast this", "is this a good idea", "should BCN..."), run `/roast-room` (`--quick` for most ideas). It's a council of advisors that debates it and returns a scored verdict. Banks still makes the final call.
- Three BCN seats built from BCN's own files (Member, Employer, Guardrails) plus twelve business advisors built from public work. Member and Guardrails sit on every council. See `roast_room/README.md`.
- The room (optional live view and PDF): `npm start --prefix roast_room`, then http://localhost:4730. Sessions go to `roast_room/sessions/` and stay out of git.
- When the survey, this file or the master changes in a way that matters, update the matching brain in `.claude/skills/roast-room/brains/` (`bcn-member`, `alberta-employer`, `bcn-guardrails`).

## To-do (Banks, 2026-10-23)
- **Verified employers for live Job Bank jobs:** DONE (2026-10-22) — unverified employers behind fresh Job Bank postings are recorded automatically as "Not checked yet" with a times-seen count, a last-seen date and an example posting, and the admin list sorts by times seen so Banks checks only the ones that matter; `python manage.py import_employer_leads` imports the `outreach/alberta_leads.csv` leads that passed the website check as pre-filled "Not checked yet" entries (never auto-verified; SUSPECT and Western Financial Group always skipped; safe to re-run). The import also runs inside `deploy/update.sh` whenever `alberta_leads.csv` is copied up with the code (guarded, never blocks the deploy); it can still be run by hand on the server.
- **Update plan for the public lists:** rhythm picked (Banks, 2026-10-22): employers re-checked every 3 months (Jan/Apr/Jul/Oct), AI roles each April, full role audit each October. Still to build: per-entry "Last verified" dates, drop entries after two missed re-checks, and a staleness warning in `deploy/update.sh`.

## Decisions so far
- **How to choose (Banks, 2026-10-22):** always pick the option that improves all three: the member's experience (UX), the developer's (DX) and the next agent's (AX). Never break anything: run the full test suite before every merge. In practice: clear screens with no taglines, helper text or secondary labels (fix the layout instead); small, well-named code with tests; decisions written down here or in project memory.
- **UI design rules (UI audit, 2026-10-24):** no gradients, frosted glass, all-caps headings, sliding hover arrows, hover glows, looping animations or `transition-all`; section labels are sentence-case headings; headlines are one colour; score bars are solid (green strong, gold close, grey below); the only entrance motion is a plain fade that respects reduced motion. `core/test_design_rules.py` enforces this on every template; change a rule there and say why here.
- **Employment Accelerator is off (Banks, 2026-10-24):** removed from the website and the career app because most newcomers can't put money down yet or don't see the value in paying. `/cta/` now redirects to results, and `npm test` fails if "Accelerator" appears on the website. Don't promote it until Banks brings it back. **Parked with it (Banks, 2026-10-24):** the Pre-Arrival track (it was part of the Accelerator) and Mentor Conversations (the mentors didn't agree). Their old copy and how to restore them are in `context/parked_offers.md`; bring them back only when members are interested and Banks says so.
- **One look across the website and the app (Banks, 2026-10-24):** same header, fonts (Outfit/Archivo) and navy footer. Every footer shows the BEBC emblem with #B8001. The app footer links to the website's pages only when `NEW_WEBSITE_LIVE=True` in the app's `.env`; set it once the new site replaces WordPress. Until then it links to the homepage only.
- **Model:** Option A, direct placement. Employers pay a **flat fee** on hire, **candidates never pay**, with a **90-day replacement guarantee**.
- **Test run starts in Alberta** (159 surveyed members). Ontario comes later.
- **Licensing:** Banks will not get the Alberta employment agency licence until the first client signs (test run, no budget yet). Don't keep raising it, but don't claim a licence number in materials either.
- **Trade name:** "BCN Talent", Alberta trade name registration via a registry agent.
- **Out of scope:** mining as a field. Engineering and construction roles are out because engineers need licensing, **except** project managers.
- **Architecture:** target **architecture project managers and coordinators, architectural designers and technologists**. Don't pitch "architect" (requires AAA registration). See `resources/architects_nigeria_to_canada.md`.
- **Alberta target roles:** bookkeeper/accounting technician (shortage in the Grande Prairie–Peace River region), office administrator/manager, architecture and engineering project managers/coordinators.
- **Alberta target towns:** Grande Prairie, Peace River, Fort McMurray, Lloydminster, Cold Lake, Whitecourt, Medicine Hat, Lethbridge, Brooks, Red Deer, plus Calgary and Edmonton. **Added by Banks 2026-10-07:** towns near Calgary: Airdrie, Strathmore, Cochrane, Chestermere, Okotoks, High River.

## Videos (Banks, 2026-10-22)
- Always make two cuts: horizontal (1920x1080) and vertical (1080x1920).
- Style Banks approved: white background, kinetic text, real app screenshots in a browser frame, GSAP with spring easing and morphing transitions (one shape reshapes from scene to scene), click sounds plus a quiet pad, no voiceover. No figures, salaries or names beyond what she has cleared.
- **Referrals framing (Banks, 2026-10-23):** in videos and posts, never suggest people can't get a job without a referral. Present referrals as one route among several (events, mentors, interview prep, resumes, the career app).
- Finished approved videos (both cuts) are saved in `videos/` (README there). Save every new approved video there too, because session files are temporary.
- Saved prompts for the approved videos (style, 3 features, Our story, BCN Tee lookbook), reusable prompts (infographic explainer, chart animation, whiteboard, a cartoon ad series with recurring characters), upgrade techniques and reference toolkits (incl. video-short for talking-head shorts, BCN style in `marketing/video-short-style.json`): `marketing/video_prompts.md`.

## Outreach
- Files: `outreach/capability_statement.md`, `outreach/email_templates.md`, `outreach/alberta_leads.csv`.
- **Email:** the business address is info@blackcatalystnetwork.ca on **Zoho**. Create drafts in **Zoho Mail** through the custom "Zoho Mail" connector (Zoho MCP). Banks reviews and sends them. Gmail (personal Gmail (private)) is connected too, but use it only for tests to Banks herself. **Only create drafts for employers. Never send.**
- **CASL (anti-spam) rules:**
  - only publicly listed business emails, with the source link logged
  - signature with mailing address and opt-out on every email
  - honour unsubscribes
  - at most 20–30 emails a day
- **Send day: Tuesdays** (Banks, 2026-10-07). Gather leads and create Zoho drafts during the week; Banks sends the batch on Tuesday. Keep each Tuesday batch within the 20–30 cap.
- **Email style (Banks, 2026-10-07):** use Templates A/B and the style rules at the top of `outreach/email_templates.md`: recipient-first, short subject, all fields we have plus a referral P.S. Never claim immigration/sponsorship help, invented member counts or placements.
- **Never contact Western Financial Group** (any branch; westernfg.ca / westernfinancialgroup.ca). standing rule (2026-10-07). Exclude it from every search, lead list and draft.
- **Verify every lead has a real company website before drafting** (Banks, 2026-10-07: some vacancies are fake). Log the check in the lead's notes; mark leads with no real website "SUSPECT - do not contact".
- **Planned:** a daily routine that finds Alberta employers, adds leads, and creates Zoho Mail drafts plus follow-ups. It needs network access to company websites (currently blocked in this environment).

## Git workflow
- **Never deploy to the live server (Banks, 2026-10-23).** Push changes to GitHub and stop there. Don't run deploy commands or give Banks rsync/ssh deploy steps; deploys go through the "downloaded" routine in her BCN App project, which backs up the database first and runs the full launch checks after.
- **Always merge your own pull requests into `main` without asking Banks first** (Banks, 2026-10-07). Open the PR, then merge it straight away so the next session has the changes.
- **Lead sources (2026-10-07):** job boards (AAA careers board; Job Bank only with verification, see below) plus local Chamber of Commerce member directories for speculative outreach. Chamber directories on the GrowthZone platform: business.fortmcmurraychamber.ca/list, business.reddeerchamber.com/list, business.lloydminsterchamber.com/list, business.airdriechamber.ab.ca/list (search URLs like /list/Search/bookkeeping-828160). Cochrane: business.cochranechamber.ca/list. Okotoks: okotokschamber.ca/VendorDirectory?Filter=Members. Strathmore has no online member directory. Members are real businesses; still check the website and use only an email published there. **Bulk harvest:** `outreach/tools/` (README there) covers 10 directories incl. Lethbridge, Grande Prairie and Southeast Alberta (Medicine Hat/Brooks) on business.<chamber>/member-directory.
- **Canada Job Bank: verified jobs only** (Banks, 2026-10-10: about half its postings are fake). Lower priority than the AAA board and Chamber directories. A Job Bank lead or job counts only if (1) the company has its own real website and the company or role appears there or in a directory (Chamber, AAA, industry association), and (2) it has no red flags: no web presence beyond job postings, the same posting repeated for years, or only a free-mail (Gmail/Yahoo) contact. Log the check in the lead's notes. Anything that fails is "SUSPECT - do not contact". In the career app, show Job Bank postings only after they pass these checks, marked "Verified by BCN"; never show unverified ones.
