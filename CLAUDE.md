# BCN: project context for Claude

## Who and what
- **Black Catalyst Network (BCN)** is a community of about **5,000 Black professionals** in Canada, mostly Nigerian immigrants.
- **BCN Talent** is the recruitment business that grows out of it. It places community members into hard-to-fill roles.
- **Founder:** Adebanke "Banks" Falade. **Banks makes the final call on every decision.** Raise a concern once if needed, then follow her decision.
- **Business contact** (public, used in email signatures): 403-889-4257 · info@blackcatalystnetwork.ca · https://blackcatalystnetwork.ca · 600 1st Ave, Ste 330 PMB 92768, Seattle, WA 98104-2246.
- **BEBC Black Business Certification:** #B8001 (Black Entrepreneurs and Businesses of Canada Society).

## Data
- `data/member_survey.tsv` holds 565 intake-survey responses from **newer members only**. It's a sample, not the whole community. It contains no names or emails.
- `analysis/analyze_members.py` maps members to career tracks plus 2026 demand signals. Its output is in `analysis/output/`, and the findings are in `README.md`.

## Decisions so far
- **Model:** Option A, direct placement. Employers pay a fee on hire, **candidates never pay**, with a **90-day replacement guarantee**.
- **Test run starts in Alberta** (159 surveyed members). Ontario comes later.
- **Licensing:** Banks will not get the Alberta employment agency licence until the first client signs (test run, no budget yet). Don't keep raising it, but don't claim a licence number in materials either.
- **Trade name:** "BCN Talent", Alberta trade name registration via a registry agent.
- **Scope (updated 2026-10-07, Banks):** do **not** limit lead-finding to the target roles below. Collect **all companies and all roles** hiring in Alberta; a member may be able to fill any of them. Earlier exclusions (mining, engineering, construction) no longer filter leads. Roles that need a licence (P.Eng, architect, nurse, etc.) are logged as leads **and** get an outreach draft (Template 4 in `outreach/email_templates.md`) asking whether the employer is open to Black talent and whether they offer training or a pathway for internationally trained professionals. Never claim candidates hold the licence.
- **Architecture:** target **architecture project managers and coordinators, architectural designers and technologists**. Don't pitch "architect" (requires AAA registration). See `resources/architects_nigeria_to_canada.md`.
- **Alberta priority roles** (strongest member match, still the lead pitch): bookkeeper/accounting technician (shortage in the Grande Prairie–Peace River region), office administrator/manager, architecture and engineering project managers/coordinators.
- **Alberta target towns:** Grande Prairie, Peace River, Fort McMurray, Lloydminster, Cold Lake, Whitecourt, Medicine Hat, Lethbridge, Brooks, Red Deer, plus Calgary and Edmonton.

## Outreach
- Files: `outreach/capability_statement.md`, `outreach/email_templates.md`, `outreach/alberta_leads.csv`.
- **Email:** the business address is info@blackcatalystnetwork.ca on **Zoho**. Create drafts in **Zoho Mail** through the custom "Zoho Mail" connector (Zoho MCP). Banks reviews and sends them. Gmail (personal Gmail (private)) is connected too, but use it only for tests to Banks herself. **Only create drafts for employers. Never send.**
- **CASL (anti-spam) rules:**
  - only publicly listed business emails, with the source link logged
  - signature with mailing address and opt-out on every email
  - honour unsubscribes
  - at most 20–30 emails a day
- **Planned:** a daily routine that finds Alberta employers hiring for **any role**, adds leads, and creates Zoho Mail drafts plus follow-ups. It needs network access to company websites (currently blocked in this environment).
