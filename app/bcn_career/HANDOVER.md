> **Archived (2026-12-05).** This is the August 2026 build handover, kept for history only. Much of it is out of date (the Employment Accelerator is parked, Kit is no longer used, the website and pricing have changed). Follow the repo's `CLAUDE.md` and `context/BCN_MASTER.md` instead.

# BCN Career Skills Matching App — Handover Document
## Built: August 2026

---

## 1. What This App Is

A free, AI-powered career readiness tool for Black professionals and skilled newcomers building careers in Canada. Users upload their resume (or answer 5 quick questions), the app extracts their skills, matches them to Canadian job titles, and tells them exactly what's missing. BCN's paid Employment Accelerator program is presented as the solution at the end.

**Strategic positioning:** A lead engine dressed as a free tool. Every account holder is a warm lead with real career data feeding into BCN's email marketing sequences.

---

## 2. Project Location

```
/Users/banks/Documents/Default Project/bcn_career/
```

This is a **Django** (Python) application. The older Node.js/TypeScript version also exists at `/Users/banks/Documents/Default Project/bcn-career-app/` but is **not the active project**.

---

## 3. How to Start the App

### Step 1: Open Terminal
- Press **Cmd + Space** (Spotlight search)
- Type **Terminal**
- Press **Enter**

### Step 2: Run the app
```bash
cd "/Users/banks/Documents/Default Project/bcn_career"
python3 manage.py runserver
```

### Step 3: Open in browser
- **Main app:** http://localhost:8000
- **Admin panel:** http://localhost:8000/admin

### To stop the app
Go back to Terminal and press **Ctrl + C**

---

## 4. Access Codes

### Admin Panel (Knowledge Base Editor)
- **URL:** http://localhost:8000/admin
- **Username:** `admin`
- **Password:** `admin123`

> **Change this password before going live.** Run:
> ```bash
> python3 manage.py changepassword admin
> ```

### .env File (API Keys)
Location: `/Users/banks/Documents/Default Project/bcn_career/.env`

```
DJANGO_SECRET_KEY=change-me-in-production-use-a-real-secret
DJANGO_DEBUG=True
```

---

## 5. App Structure — All 8 Screens

| Screen | URL | What It Does |
|--------|-----|--------------|
| 0 — Value Preview | `/` | Landing page. Shows sample results (AML Analyst 82%, Business Analyst 64%) before asking for account. User sees output first, then commits. |
| 1 — Create Account | `/signup/` | Name, email, city, country, password, consent checkbox. Creates Django user + profile. |
| 2 — Journey Stage | `/journey/` | Single select: Pre-arrival / Just arrived / Been here a while. |
| 3 — Target Sector | `/sector/` | Multi-select chips across 13 sectors (Government & Public Sector added 2026-10-21). Coming soon sectors are greyed out. |
| 4 — Resume Upload | `/resume/` | Two equal options: Upload (PDF/Word, max 5MB) OR answer 5 quick questions. |
| 5 — Skills Profile | `/skills/` | Displays extracted skills as toggleable chips. User reviews before proceeding. |
| 6 — Results | `/results/` | Strong matches (80%+) shown in green, close matches (50–79%) in gold. Expandable gap cards. Share button generates public link. |
| 7 — CTA | `/cta/` | Retired 2026-10-24: the Accelerator is off the app (Banks), so `/cta/` redirects to results. |

### Additional Routes
| URL | What It Does |
|-----|--------------|
| `/login/` | Sign in for returning users |
| `/logout/` | Sign out |
| `/results/<token>/` | Public share page — no login required. Shows first name + top 3 matches. |

---

## 6. Database Models

| Model | Purpose |
|-------|---------|
| `Profile` | User profile: city, country, journey stage, target sectors |
| `JobTitle` | Knowledge base: job titles, skills, certifications, scoring rules |
| `SkillProfile` | Extracted skills from resume or manual entry |
| `GapReport` | Saved match results for each user |
| `ShareToken` | Public share links with view counting |
| `KitFailure` | Email marketing failsafe log |
| `OutcomeTracking` | 90-day job placement tracking |
| `Transaction` | Stripe payment records |

---

## 7. Knowledge Base (Job Titles)

### Currently Loaded (66 job titles as of 2026-10-21; the table below is the original 13)

| Job Title | Sector | Tier | Core Skills |
|-----------|--------|------|-------------|
| AML Analyst | Finance & Banking | 3 | Transaction monitoring, KYC/KYB, Risk assessment, FINTRAC knowledge, Case management |
| Financial / Accounting Analyst | Finance & Banking | 2 | Financial reporting, IFRS standards, Excel (advanced), Variance analysis, CPA enrollment |
| Business Analyst | Finance & Banking | 3 | Requirements gathering, Process documentation, Agile/Scrum, Jira, Stakeholder management |
| Data Analyst | Technology | 3 | SQL (advanced), Power BI or Tableau, Domain expertise, Portfolio of projects |
| Software Developer | Technology | 1 | Python or Java, Cloud platform, Git/version control, Agile |
| IT Support / Desktop Analyst | Technology | 1 | Windows OS, Microsoft 365, Ticketing systems, ITIL |
| UX Designer / Product Designer | UX/UI Design | 3 | Figma, Portfolio of case studies, User research, Acceptance criteria writing |
| Customer Success Manager | Customer Success | 3 | CRM software, Relationship management, Churn metrics, Health score tracking, SaaS knowledge |
| Mechanical / Civil Engineer | Engineering | 2 | P.Eng designation, Canadian building codes, Provincial regulatory standards |
| Teacher / Educator | Education | 2 | Provincial teaching certification, Canadian curriculum standards, Classroom management |
| Legal Assistant / Paralegal | Legal | 2 | Legal research (CanLII), McGill Guide, Document preparation, Client intake |
| HR Generalist | Human Resources | 3 | HRIS, Canadian employment law, Recruitment/ATS systems, Compensation & benefits |
| Digital Marketing Specialist | Marketing | 3 | Google Ads, Meta Ads, SEO/SEM, Google Analytics, Email marketing |

### Sector Status at Launch

| Sector | Status |
|--------|--------|
| Finance & Banking / AML | Complete |
| Technology | Complete |
| Customer Success | Complete |
| UX/UI Design | Complete |
| Human Resources | Partial |
| Marketing & Communications | Partial |
| Engineering | Coming Soon |
| Education | Coming Soon |
| Legal | Coming Soon |
| Supply Chain & Logistics | Coming Soon |
| Insurance & Accounting | Coming Soon |
| Product Marketing & Management | Partial |

### How to Edit the Knowledge Base
1. Go to http://localhost:8000/admin
2. Log in with `admin` / `admin123`
3. Click **Job titles** under the Core section
4. Click any job title to edit its skills, certifications, scoring rules, and terminology notes
5. Click **Save**

No code changes needed. All updates take effect immediately.

---

## 8. Matching Algorithm

### Scoring Formula
```
Core skills = 2 points each (non-negotiable for the role)
Supporting skills = 1 point each (strengthen profile, not dealbreakers)
Score = (points earned / total possible points) × 100
```

### Match Bands
- **80–100%** = Strong Match (shown in green, your brand colour #1f7b44)
- **50–79%** = Close — With Gaps (shown in gold, your accent #F2AF32)
- **Below 50%** = Not shown (too far to be useful or encouraging)

### Certification Cap
If a required certification is missing (CAMS, CPA, P.Eng, etc.) → score capped at 70% maximum regardless of other skills.

### Skill Matching
The engine uses fuzzy matching — it normalises skills, handles compound words, and matches at 60% word-level threshold. For example, "KYC/KYB" matches "KYC", "Excel (advanced)" matches "Excel".

### Tier Tone System
| Tier | Tone |
|------|------|
| 1 | "You're close. Here's the one thing to sort." |
| 2 | "Your skills transfer. Here's the structured pathway and realistic timeline." |
| 3 | "Your skills are real. Here's how Canadian employers need to see them." |

---

## 9. Branding

### Colours (from your WordPress/Elementor config)
| Colour | Hex | Usage |
|--------|-----|-------|
| Gold (accent) | `#F2AF32` | Buttons, highlights, CTAs |
| Green (primary) | `#1f7b44` | Strong matches, success states |
| Navy (dark) | `#032742` | Background, dark theme |
| Card | `#0a3050` | Card backgrounds |
| Border | `#144060` | Borders, dividers |
| Muted text | `#7A7A7A` | Secondary text |

### Font
- **Roboto** (weight 400, 500, 600, 700) — loaded from Google Fonts

### Logo
- Location: `/Users/banks/Documents/Default Project/bcn_career/static/images/bcn-logo.png`
- Source: `https://blackcatalystnetwork.ca/wp-content/uploads/2026/07/cropped-Logo-Plain@8x-scaled-1-1024x505.png`
- Displayed in the header on all screens

---

## 10. File Structure

```
bcn_career/
├── bcn_career/                  ← Django project settings
│   ├── settings.py              ← Configuration, API keys, installed apps
│   ├── urls.py                  ← Root URL routing
│   └── wsgi.py
├── core/                        ← Main app
│   ├── models.py                ← 8 database models
│   ├── views.py                 ← All screen views + share page + seed data
│   ├── matching.py              ← Weighted scoring engine
│   ├── admin.py                 ← Admin panel configuration
│   ├── urls.py                  ← 11 URL routes
│   ├── management/
│   │   └── commands/
│   │       └── seed_jobs.py     ← Seeds 66 job titles into database
│   └── migrations/
├── templates/
│   ├── base.html                ← Base layout: header, logo, Tailwind CDN, BCN colours
│   ├── components/
│   │   └── match_card.html      ← Reusable result card (used in results + share)
│   └── screens/
│       ├── landing.html         ← Screen 0: Value Preview
│       ├── register.html        ← Screen 1: Create Account
│       ├── login.html           ← Sign in
│       ├── journey.html         ← Screen 2: Journey Stage
│       ├── sector.html          ← Screen 3: Target Sector
│       ├── resume.html          ← Screen 4: Resume Upload / Manual Entry
│       ├── skills.html          ← Screen 5: Skills Profile
│       ├── results.html         ← Screen 6: Results
│       ├── cta.html             ← Screen 7: CTA
│       └── share.html           ← Public share page
├── static/
│   └── images/
│       └── bcn-logo.png         ← BCN logo
├── .env                         ← API keys (edit this file)
├── db.sqlite3                   ← SQLite database (already seeded)
└── manage.py                    ← Django management script
```

---

## 11. Supabase Schema (Alternative Database)

If you want to move from SQLite to Supabase (cloud PostgreSQL), a full schema is available at:

```
/Users/banks/Documents/Default Project/bcn-career-app/supabase/schema.sql
```

This was created for the earlier Node.js version but the schema translates directly.

---

## 12. PIPEDA Compliance (Required Before Launch)

| Requirement | Status |
|-------------|--------|
| Privacy Policy page | Needs to be created at blackcatalystnetwork.ca/privacy |
| Terms of Use page | Needs to be created at blackcatalystnetwork.ca/terms |
| Consent checkbox on Screen 1 | Implemented ✓ |
| Resume handling notice on Screen 4 | Needs copy added |
| Data deletion flow in dashboard | Not yet built |
| Third-party disclosure | Anthropic API, Stripe, Kit, Supabase, Zapier — list in privacy policy |

---

## 13. What's NOT Built Yet (MVP Gaps)

| Feature | Status | Notes |
|---------|--------|-------|
| Real resume parsing (Anthropic API) | Mock only | Currently simulates extraction. Add `ANTHROPIC_API_KEY` to `.env` and implement in `views.py` |
| Stripe checkout and booking link | Removed | Went with the Accelerator screen (retired 2026-10-24) |
| Kit email integration | Not built | 6 trigger emails needed (see product brief) |
| Kit failsafe logging | Model exists | `KitFailure` model ready, webhook not wired |
| 90-day outcome flow | Model exists | `OutcomeTracking` model ready, email not wired |
| Rate limiting (3 uploads/day) | Not built | Add middleware or view logic |
| French i18n | Not built | Architecture is English-only now |
| Data deletion flow | Not built | PIPEDA requires 30-day deletion |
| Warm error state for parsing failures | Basic | Needs UX polish |
| Incomplete sector holding pages | Not built | Waitlist capture for coming soon sectors |

---

## 14. Next Steps to Go Live

### Immediate (this week)
1. **Change admin password** — `python3 manage.py changepassword admin`
2. **Test the full flow** — Create account, upload resume, see results
3. **Add more job titles** — Edit via admin panel or run `python3 manage.py seed_jobs`

### Before launch
5. **Set up Supabase** (optional) — Replace SQLite with cloud database for production
6. **Add Anthropic API key** — Enable real resume parsing
7. **Set up Stripe** — Create payment link for $200 CAD
8. **Write Privacy Policy + Terms** — PIPEDA requirement
9. **Set up Kit** — Email marketing automation
10. **Deploy to production** — Railway, Render, or DigitalOcean (all support Django)

---

## 15. Tech Stack Summary

| Layer | Tool | Cost |
|-------|------|------|
| Framework | Django 5.2 LTS (Python 3.10+) | Free |
| Database (dev) | SQLite | Free |
| Database (prod) | Supabase or PostgreSQL | Free tier |
| Frontend | Django templates + Tailwind CDN | Free |
| Font | Google Fonts (Roboto) | Free |
| Auth | Django built-in | Free |
| Resume parsing | Anthropic API (Claude) | Pay per use |
| Payments | Stripe | % per transaction |
| Scheduling | Google Calendar Appointments | Free (with Google Workspace) |
| Email marketing | Kit (ConvertKit) | Free tier |
| Hosting | Railway / Render / DigitalOcean | ~$7–25/mo |

---

*Document generated August 2026 — Black Catalyst Network Inc.*
