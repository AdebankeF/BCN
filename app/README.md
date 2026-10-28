# BCN career app (`bcn_career`)

Django app: skills matching → results, plus the opt-in **BCN Talent Pool** (`talent/`). The Employment Accelerator screen was retired on 2026-10-24 (`/cta/` redirects to results).

## Where this copy came from
Rebuilt on 2026-10-18 from the OpenCode session export (every file write/edit replayed in order). The live copy is on Banks's Mac at `~/Documents/Default Project/bcn_career/` (also `~/Desktop/bcn_career_full/`). Differences from that copy:
- `.env`, `db.sqlite3` and `media/` are not here (secrets and member data).
- `manage.py`, `wsgi.py`, `asgi.py`, `core/apps.py` and `core/migrations/0001_initial.py` were regenerated. **Keep the Mac's own `core/migrations/`.** Don't copy this repo's core migrations over them.
- The logo is `brand/BCN_logo_wide.png`.
- Every rebuilt file matches the byte size of the Mac copy in the 2026-10-09 review zip. `templates/screens/share.html` (the public share page at `/results/<token>/`) was missing from the export; Banks uploaded it from the Mac on 2026-10-21.

## Adding the Talent Pool to the Mac copy
1. Copy the `talent/` folder into the project.
2. Copy over these changed files, or apply their diffs: `bcn_career/settings.py` (adds `'talent'` to INSTALLED_APPS, plus SITE_URL and email settings), `bcn_career/urls.py` (`talent/`), `templates/base.html` (messages), `templates/screens/results.html` (Talent Pool card), `templates/screens/profile.html` (join/leave toggle).
3. `python3 manage.py migrate` (talent now has 0002, which adds the shared date) (talent's migration depends only on auth, not on core's migrations).
4. `python3 manage.py test talent`

## Live server
See `bcn_career/deploy/README.md`: a Toronto DigitalOcean Droplet with gunicorn, Caddy (automatic HTTPS), nightly backups and the scheduled jobs.

## Run locally
Needs Python 3.10 or newer (Django 5.2 LTS). Check with `python3 --version`.
```
pip3 install -r requirements.txt
cp .env.example .env
python3 manage.py migrate && python3 manage.py seed_jobs
bash deploy/build_css.sh        # builds static/css/app.css; add --watch while editing templates
python3 manage.py runserver
```

## Title and skill equivalents
`core/normalize.py` maps titles and skill wording common in Nigeria to the Canadian titles and skills the matcher uses. For example, a bank "Relationship Officer" matches Account Manager, Client Relations Manager and Customer Success Manager, and "deposit mobilisation" counts as account management. Results show a terminology note for these jobs. The talent-pool matcher and resume scan use the same tables. To add an equivalent, edit the tables at the top of that file and run `python3 manage.py test core.test_normalize`, which checks every entry points at a real job and skill.

## Talent Pool operations
- **Emails** print to the terminal until `.env` sets `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` plus the Zoho login (`EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`) and `SITE_URL` (the live address, used in email links).
- **Introductions:** Admin → Introductions → Add. Saving emails the member a yes/no link that expires after 7 days. Only opted-in members can be picked. The email names the role and city, not the company. Only the member can approve or decline, so the status can't be edited by hand. Share a profile only when the introduction shows **Approved**, then select it and run "Mark as shared with employer" (it skips anything the member hasn't approved or where they've left the pool). Members see their introductions, with role and city only, on their profile page and can answer pending ones there.
- **90-day check-in:** run `python3 manage.py talent_reconfirm` once a day (cron, or the host's scheduler). Each member gets at most one email per 90-day cycle. Members who don't answer stay out of matching (`is_stale`) until they confirm. The same run marks introduction requests nobody answered within 7 days as Expired.
- **Export:** Admin → Talent profiles → select rows → "Export selected (opted-in only) to CSV".
- **Dead-link check (2026-10-22):** `python3 manage.py check_links` loads every outside link on the public pages (international employers' careers pages, job boards, emerging-careers sources) with browser headers. It prints only the problems: DEAD (404, unreachable, or a page that says "not found"), MOVED (redirects to a homepage) and BLOCKED (the site turns away scripts; open it in a browser). It exits with 1 on dead or moved links. `deploy/update.sh` runs it after each deploy; replace a dead link in `core/employers.py` or `core/emerging.py` with the employer's current official careers page.
- **Job Bank postings (verified only):** the results page and `/api/jobs/` show a Job Bank posting only if its employer is in Admin → Verified employers with status "Verified by BCN". Each one shows a "Verified by BCN" badge. Add an employer only after the CLAUDE.md check: the company has its own website, and the company or role is also listed on a Chamber, AAA or industry-association site. Also look for red flags (no web presence beyond job postings, the same posting repeated for years, only a Gmail/Yahoo contact) and record the check in Notes. Mark failures "SUSPECT". Matching ignores capitals and endings like Ltd/Inc. With no verified employers, the Job Bank section doesn't appear at all.
  - On the Mac copy, run `python3 manage.py makemigrations core` instead of copying `core/migrations/0002_verifiedemployer.py`, because the Mac already has its own 0002.
  - New employers start as "Not checked yet" and stay hidden until marked "Verified by BCN". Admin refuses "Verified by BCN" with empty Notes, and fills in the verified date itself (it clears if the status changes). The badge means BCN checked the **employer**, matched by name; it doesn't check each posting. On the Mac, run `python3 manage.py makemigrations core` rather than copying `core/migrations/0003_verifiedemployer_pending.py`.
  - **Company email domain and 6-month re-check (Banks, 2026-10-21):** "Verified by BCN" also needs the **Email domain** field: the domain of a company email address published on the employer's own website (type `info@acme.ca` or `acme.ca`). It must match the website. Free mail (Gmail, Yahoo, Hotmail, Shaw and so on) is refused, and so is a social page or job board entered as the website. A matching name alone is never enough. Verification lasts 6 months (183 days) from the verified date. After that the postings stop showing until someone re-checks: in Admin → Verified employers, filter by **verification → Due for re-check**, check each one again, then select them and run **"Re-checked today: renew verification for 6 months"**. The action skips anything that no longer passes. Employers verified before this change have no email domain, so they stay hidden until you add one (filter **Verified but missing email domain or notes**). On the Mac, run `python3 manage.py makemigrations core` rather than copying `core/migrations/0009_verifiedemployer_email_domain.py`.
- **Certification cap:** a match is capped at the job's "max score without cert" (70%) only when the member holds none of the job's certifications. A cert counts when it appears in the highest-credential answer, in a skill that reads like a credential ("CAMS certified"), or as a bare acronym ("CAMS") that the job doesn't also list as a skill. Title, credential and Canadian-equivalent boosts never lift a capped score past the cap.
- **Share links:** a public link exists only after the member clicks "Share your results", and "Turn off link" switches it off. The public page shows the first name (or "A BCN member") and the top match titles and scores only. No gaps, certs, skills, title notes or email.
- **Outreach agent:** `talent.matching.candidates_for(role)` returns at least 2 matching members, or an empty list. Draft an employer email only when it returns 2 or more. Quote the count, never names.
- **Security defaults (2026-10-21):** DEBUG is now off unless `.env` says `DJANGO_DEBUG=True` (your Mac's `.env` already does). With DEBUG off, the app refuses to start without a real `DJANGO_SECRET_KEY`, and only serves the hosts in `DJANGO_ALLOWED_HOSTS`. Uploaded resumes get random file names and are never served over the web. On the Mac, run `python3 manage.py makemigrations core` rather than copying `core/migrations/0004_resume_random_names.py`.
- **Talent Pool hardening:** the "Leave the Talent Pool" link in emails never expires (CASL). Answering an introduction and "Mark as shared" re-check the request's state in the database at that moment. The CSV export skips members who haven't reconfirmed in 90 days.
- **Skill matching is strict (Banks, 2026-10-21):** a required skill counts only when one of the member's own skills covers its distinctive words (all of them for a 1–2 word skill, 2/3 for longer ones). Generic words like management, communication, analysis, service, software, systems and data never count on their own, and words from two different skills are never combined. "A or B", "A/B" and bracketed tools are alternatives, so "ServiceNow" matches "Ticketing systems (ServiceNow or Zendesk)". The gap card's "Core skills you have" and "Other skills you have" lists show which of the member's skills each match came from. Edit `GENERIC_WORDS` in `core/matching.py` to tune it.

- **Email me my report + newsletter (2026-10-21):** the results page has an "Email me my report" button. It emails the member their strong and close matches with scores, main gaps, next steps and a link back to the results, through ZeptoMail. The resume is never attached. A separate, unticked box asks for the BCN newsletter; the report sends either way (CASL). Ticking it stores the email, time, exact wording and source ("career app – email report") in Admin → Newsletter subscribers. Select rows there and run "Export selected to CSV" to import the list (with consent records) into a tool like Zoho Campaigns. Members unsubscribe on their profile page, or through the link from `core.newsletter.newsletter_footer(user)`, which every newsletter email must end with (address, contact and a never-expiring unsubscribe link). On the Mac, run `python3 manage.py makemigrations core` rather than copying `core/migrations/0007_newsletter_subscriber.py`.

## Phase 0 runbook (before any new member uses the app)

Run these where the app actually serves members, with that copy's own `.env`:

1. Update the code to `main`, then run `python3 manage.py migrate` (on the Mac, `makemigrations core` first; see above).
2. Put a new secret key in `.env` (`python3 -c "import secrets; print(secrets.token_urlsafe(50))"`), set `DJANGO_DEBUG=False`, and set `DJANGO_ALLOWED_HOSTS` to the real domain. Change every admin password with `python3 manage.py changepassword <name>`.
3. `python3 manage.py launch_fixups` shows what would change. `python3 manage.py launch_fixups --apply` then turns off every share link made before the fix, gives old resumes random names, deletes orphaned resume files, and clears unsafe profile links.
4. `python3 manage.py launch_check` prints PASS or FAIL with evidence for each check, and exits with 1 if anything fails. Keep the output as the record.

Members download only their own resume, from their profile page (`/profile/resume/`). Nothing under `/media/` is served.

## Phases 1–2 (2026-10-21, not merged until Phase 0 passes)

- **Matcher version:** every saved report records `matcher_version`. After a scoring change, bump `MATCHER_VERSION` in `core/matching.py` and run `python3 manage.py rescore_reports`. It re-runs every older report, keeps each old score as `previous_score`, and shows the member a note explaining why their scores moved.
- **Boosts need evidence:** the target-title boost (up to 15) and the Canadian-title boost (up to 10) scale with the share of the job's core skills the member has shown. No core skill shown means no boost.
- **Preferred certs:** a job whose certifications are all "(preferred)" caps at 85%, overriding its own max_score_without_cert.
- **Jobs:** only "Employer verified by BCN" employers with logged notes and a verified date, and only postings from the last 30 days.
- **Logins:** 5 failed attempts per email (20 per IP address) lock sign-in for 15 minutes. Passwords need 10+ characters and can't be common, all digits, or close to the member's name or email.
- **/api/jobs/** is for signed-in members only, 20 searches a minute.
- **Delete my account** (profile page, password required) deletes everything, including resume files on disk. Payment records stay but are unlinked from the person.
- **Resume retention:** run `python3 manage.py purge_old_resumes` daily. It deletes resume files 6 months after a member's last activity and keeps their skills.
- **Introductions** can only be created for members in the pool who have reconfirmed within 90 days and said yes to work authorization.
- **Uploads** are checked by their real contents: PDF and .docx are read, and old .doc files get a clear "save as .docx or PDF" message.
