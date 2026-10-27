# BCN tools and sites

Every app, service and site Black Catalyst Network uses, in one place. Updated 2026-10-27.
A copy for Banks lives in Drive: **BCN Apps and all → Apps** (sheet "Apps and sites"). Change both together.
**Keep it current:** when BCN adds, drops or switches a tool, change this file in the same PR.
No passwords, API keys or private links here (build hooks, tokens); those live in each service or the server's `.env`.

Status: **Live** = in use · **Switching** = being replaced · **Parked** = kept but not in use · **Old** = no longer used

## Websites and domain
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| Namecheap | Owns the blackcatalystnetwork.ca domain and its DNS (website, email and `careers.` records) | namecheap.com → Domain List → Advanced DNS | Live |
| WordPress + Elementor Pro (Verita theme) | Current public website | blackcatalystnetwork.ca | Switching (to the new site; keep until it's been live a couple of weeks) |
| WooCommerce | WordPress store for the old paid programs | WordPress admin | Old once the new site is live |
| New website (Astro) | Employer-first public site, built with Claude Code | repo `AdebankeF/BCN-website` | Moving to Cloudflare; domain switch pending |
| Cloudflare Workers (free) | Hosts and builds the new website (Worker `bcn-website`); editor sign-in; Monday rebuild via GitHub Actions | dash.cloudflare.com → Workers & Pages → bcn-website | Being set up (Banks, 2026-10-26) |
| Netlify (free plan) | Hosted the new website until its deploy credits ran out | app.netlify.com, project teal-frangipane-c37332 | Old (replaced by Cloudflare, 2026-10-26); close the project once Cloudflare is live |
| Decap CMS | Blog editor for the new site | blackcatalystnetwork.ca/admin | Live once GitHub sign-in is set up in Cloudflare |
| Cloudflare Web Analytics (free) | Private visit counts for the new website, no cookies; only Banks sees them | dash.cloudflare.com → Web Analytics | Live since 2026-10-26 (counts start once the domain switches) |
| Envato | Where the WordPress designer's theme came from | envato.com | Old |

## Career app
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| BCN career app (Django) | Free tool: resume or skills → Canadian roles, gaps, next steps; Talent Pool | careers.blackcatalystnetwork.ca · code in `app/bcn_career/` | Live (beta) |
| DigitalOcean | Server (Droplet, Toronto) that runs the career app | cloud.digitalocean.com | Live |
| Caddy | HTTPS and web server in front of the app on the Droplet | `deploy/Caddyfile` | Live |
| Zoho ZeptoMail (Canada region) | Sends the app's emails (results, confirmations, Talent Pool, experience email) | zeptomail.zoho.ca | Live |
| Canada Job Bank | Live job postings shown in the app, only after BCN verifies the employer | jobbank.gc.ca | Live |

## Email, newsletter and booking
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| Zoho Mail | Business email info@blackcatalystnetwork.ca; Claude creates employer drafts there, Banks sends | Zoho Mail (web or app) | Live |
| Gmail | Banks's personal address; tests to herself only | adebankefalade@gmail.com | Live (tests only) |
| Kit (free plan) | Newsletter sign-up and emails | black-catalyst-network.kit.com/95470e8d03 | Live; Banks finds it hard to use |
| Zoho Campaigns | Candidate if Banks ever replaces Kit (the app's newsletter export already targets it) | — | Not chosen; Kit is the only newsletter tool |
| Brevo | Tried in April 2026 | — | Old (Banks, 2026-10-25: only Kit) |
| Google Calendar Appointment Schedules | Employer booking page (never Calendly) | https://calendar.app.google/YTeGdb58SaM6V5qJ6 | Live |

## Community, events and social
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| WhatsApp | Sector community groups (internal; say "sector community groups" in public) | — | Live |
| X Spaces | Where BCN began (Nigerian Canadian Life, May 2022); partner channel | https://x.com/blackcatalystIn | Live |
| Google Meet | Live webinars on career, corporate and sector topics | meet.google.com | Live (Banks, 2026-10-27) |
| Zoom (free) | Where the webinars ran until 2026 | zoom.us | Old (webinars moved to Google Meet) |
| LinkedIn | Company page | https://www.linkedin.com/company/black-catalyst-network/ | Live |
| Facebook | Page | https://www.facebook.com/Blackcatalystnetwork | Live |
| Instagram | Profile | https://www.instagram.com/blackcatalystnetwork | Live |
| YouTube | Channel; the latest videos show on the website automatically | https://www.youtube.com/@BlackCatalystNetwork (ID UC8gldfwmjSV3zVTc_AdBaRA) | Live |
| Google Business Profile | Verified listing and reviews | https://maps.app.goo.gl/wp2SWk2LcFS8ABYY7 | Live; in both footers and the experience email |
| Linktree | One link in the social bios to BCN's main links | linktr.ee | Live |

## Forms, files and data
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| Google Drive | Brand files, BEBC folder, documents | drive.google.com (Banks's account) | Live |
| Success Story Testimonial (Google Form) | New member stories; linked from both sites and the app's experience email | https://forms.gle/svaFpCjj4Ar6eRz27 · Testimonial folder, Banks@blackcatalystnetwork.ca Drive | Live; link it to a responses sheet |
| Job Testimonial Form (Responses) | The older stories (rows 2–53) now on the website | Gmail Drive | Old form; keep the sheet |
| BCN Funding Tracker | Funding applications | Banks@blackcatalystnetwork.ca Drive | Live |
| Intake survey | 565 newer-member responses; anonymised copy in `data/member_survey.tsv` | Drive + this repo | Live |
| Claude Docs | Shared plans, e.g. "Free job listings and Indeed outreach" | https://claude.ai/artifact/FCoSD3p4HKH14nJnAwfH71 | Live |

## Design and video
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| Canva | Social graphics, the original capability statement | canva.com | Live |
| Gemini (paid) | Image generation (keep it to 3 text elements, one illustration, no small text) | gemini.google.com | Live |
| GSAP, ffmpeg, CapCut | Video animation, rendering and editing (approved style in CLAUDE.md) | `marketing/video_prompts.md`, `videos/` | Live |

## Recruiting and outreach (BCN Talent)
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| AAA careers board | Architecture job leads | Alberta Association of Architects site | Live |
| Chamber of Commerce directories | Speculative employer leads (Fort McMurray, Red Deer, Lloydminster, Airdrie, Cochrane, Okotoks, Lethbridge, Grande Prairie, Southeast Alberta…) | links in CLAUDE.md; harvest tool in `outreach/tools/` | Live |
| Canada Job Bank | Leads, only after verification (about half its postings are fake) | jobbank.gc.ca | Live, lower priority |
| Lead list | Verified Alberta employers | `outreach/alberta_leads.csv` | Live |

## Business registrations
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| BEBC certification | Certified Black business #B8001 (the only certification) | BEBC folder in Drive; emblem in `brand/` | Live |
| D-U-N-S number | 24-335-5290, for supplier and bid forms | Dun & Bradstreet | Live |
| Alberta corporate registry | Black Catalyst Network Inc., incorporated November 2025; "BCN Talent" trade name through a registry agent | — | Live |

## Payments
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| Stripe | Payments for the Employment Accelerator | stripe.com | Parked with the Accelerator (Banks confirmed 2026-10-25) |

## Building and AI
| Tool | What BCN uses it for | Where | Status |
|---|---|---|---|
| GitHub | Code and files: `AdebankeF/BCN` (this repo) and `AdebankeF/BCN-website` | github.com/AdebankeF | Live |
| Claude (claude.ai and Claude Code) | Building the sites, research, drafts, Roast Room (`/roast-room`) | claude.ai | Live (never writes fellowship essays) |
| OpenCode | Where the career app was first built | — | Old |
| Supabase, Claude Haiku, Google Sheets job list | The first app prototype's stack | — | Old (the Django app doesn't use them) |

## Never use
- **Calendly:** booking is Google Calendar Appointment Schedules.
- **Zapier:** not part of BCN's stack.
- **Strapi:** the old "paste pack", replaced.
- **Buy Social Canada:** removed; never claim it.
