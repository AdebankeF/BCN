# BCN – member profile vs. Canadian job demand

This repo compares BCN members' backgrounds (from the community intake survey) with where Canadian labour demand is in 2026. The goal is a jobs search tailored to the community and its provinces, instead of a generic "top jobs in Canada" list.

## Files

| Path | What it is |
|---|---|
| `data/member_survey.tsv` | Survey responses (565 rows). The free-text "What do you want to gain" column is left out, and multi-line answers are flattened to one line. |
| `analysis/analyze_members.py` | Maps each member's previous work to a career track, attaches 2026 demand signals, and summarises by province. |
| `analysis/output_summary.md` | The latest run of the script. |
| `analysis/output/*.csv` | Per-member classification, tracks vs. demand, and track × province. |

Run it with `python3 analysis/analyze_members.py` (needs `pandas` and `tabulate`).

## What the data says (n = 565)

**Where members are:** Ontario 53%, Alberta 28%, then BC, Manitoba and Saskatchewan. 22 members are not yet in Canada. Any search only needs to go deep on **Ontario (mainly the GTA) and Alberta (Calgary and Edmonton)**.

**The core problem is underemployment, not a lack of skill.** 56% say they are underemployed and 22% are unemployed. Only 15% feel appropriately employed. Most members are mid-career (6–10 or 10+ years), and many work in security, warehouse, PSW or retail jobs while holding professional backgrounds.

**Barriers:** getting interviews (27%), lack of Canadian experience (21%) and getting offers (18%). The first two are both about getting a foot in the door.

**Support wanted:** referrals (84%), networking events (61%) and mentorship (56%).

**Engagement:** 71% "just joined". Only 8% have gained anything yet (an interview, offer, referral or mentor).

### The members fall into three main clusters

| Cluster | Members | Demand in 2026 | What gets them hired |
|---|---|---|---|
| **Finance**: banking, accounting/audit, AML/compliance | ~104 (18%) | Medium. Steady demand at banks and fintechs, concentrated in Toronto. Not an Express Entry priority. | Credentials such as CAMS, CPA and CSC. Referrals into the big banks and credit unions. |
| **Tech**: software, data/BI, product/UX, IT support, cyber | ~102 (18%) | Medium-High. Express Entry STEM category, Alberta Accelerated Tech Pathway, and rising developer and user-support vacancies. | Canadian references and certifications. Cyber and cloud are the strongest areas. |
| **Regulated health**: pharmacists, physicians, nurses, allied health | ~49 (9%) | **Very high**. Express Entry Healthcare category plus the new 2026 Physicians category. Every province is short. | Licensing (PEBC, MCC, NNAS, CSMLS). This is the biggest mismatch: high demand, but members are stuck in PSW and care jobs. |

There are also large groups in project/program management (41), operations/admin (34), marketing/comms (31) and engineering/construction (23). The smaller groups are HSE/safety (8) and mining/oil & gas/geoscience (5).

### HSE, mining, the North and crowded fields (research notes, Oct 2026)

- **HSE is balanced, not short.** National 2024–2033 projections (COPS) show it in balance, and Job Bank rates it "Moderate" in ON, AB, BC and QC. It is only "Good" in NL, SK and NW Ontario. Real demand is **site-based**: mines, FIFO camps, the territories and construction megaprojects. The route in is CRST, then CRSP. *8 members.*
- **Mining is short of people, but in trades and field roles.** MiHR projects ~246k hires needed by 2035, with shortages from 2027, and BC alone needs 35k. Heavy equipment operators, millwrights, mechanics, electricians and mine safety/environmental monitors are short. Mining engineers (21401) are in **surplus**. *5 members* have mining, oil & gas or geoscience backgrounds.
- **The North:** health care is the #1 shortage in all three territories. Nunavut has ~21% of teaching posts vacant, and NWT pays allowances of up to $30k. Trades and construction are also hiring. **Nunavut (gold) and Yukon are safer bets than NWT**, where diamond mining is contracting. Housing is the main constraint, and Nunavut has no provincial nominee program.
- **The most crowded fields** (applicants per posting): data analyst ~158, generalist marketing ~105, supply chain ~86, accounting ~85, HR ~70. Admin, data entry, tier-1 customer service and junior content work are shrinking because of AI.

`analysis/output/north_mining_candidates.csv` flags **108 members with a Strong fit** for northern, mining or site-based work: health, education, engineering/construction, HSE and mining backgrounds. **80 of them are currently under- or unemployed.** Another 107 have a "Possible" fit (PM, ops, IT/telecom, procurement), for territorial government or mine logistics roles.

### Conclusions for BCN

1. **Tailor the search to each track and province, not to Canada as a whole.** For each track in `tracks_vs_demand.csv`, pull the Job Bank 3-year outlook and job vacancy numbers for the matching NOC codes, for Toronto and Calgary/Edmonton specifically.
2. **Go after the high-demand, high-mismatch groups first.** These are regulated health professionals (a licensing roadmap plus bridge jobs such as pharmacy technician or RPN) and engineers in Alberta (EIT and technologist roles as bridges). For health and teaching members, the **North** is the highest-leverage move.
3. **Point HSE members at site-based roles,** not corporate office HSE. That means mine sites, AB/northern BC construction and Yukon/Nunavut. Mine safety and environmental monitoring are named shortage roles.
4. **Build a referral pipeline for the two biggest clusters,** finance (Ontario banks) and tech (Ontario and Alberta). Referrals are the top request, and lack of Canadian experience is the main blocker.
5. **Steer pivots towards demand.** Common pivots that make sense: legal to AML/compliance/privacy, banking to AML/fraud, and admin/project management to tech project management or business analysis. Generic marketing (105 applicants per posting), data analyst (158), accounting, HR and supply chain are the most crowded. Marketing members should look at product or performance marketing, and supply chain members at mine logistics or northern procurement.
6. **58 members (10%) gave a previous role too vague to classify** ("Student", "Business", "N/A"). They need a short follow-up or a 1:1 to set a target.

## Caveats

- The career tracks come from keyword rules on free text, so some members will be misfiled. Check `analysis/output/members_classified.csv`.
- The HSE, mining, North and crowded-field figures come from research notes shared in Oct 2026 (COPS 2024–2033, Job Bank 2025–27, MiHR 2026 outlook, territorial job boards, Resume Target posting data). I haven't checked them independently.
- "Strong" northern fit includes Education / research, and the research assistants in that group are a weaker fit than the teachers.
- The demand ratings are qualitative. They are based on IRCC's 2026 Express Entry categories (announced Feb 18, 2026), Alberta's 2026 AAIP priorities and the StatCan Job Vacancy and Wage Survey for Q1–Q2 2026. They have not yet been checked against Job Bank outlook data for each NOC code, because the government data sites were not reachable when this was built. That check is the next step.
