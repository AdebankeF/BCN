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

There are also large groups in project/program management (41), operations/admin (35), engineering/construction/HSE (35) and marketing/comms (31). Of these, engineering/construction has the strongest demand, especially in Alberta. Generic project management, marketing and HR have the weakest.

### Conclusions for BCN

1. **Tailor the search to each track and province, not to Canada as a whole.** For each track in `tracks_vs_demand.csv`, pull the Job Bank 3-year outlook and job vacancy numbers for the matching NOC codes, for Toronto and Calgary/Edmonton specifically.
2. **Go after the high-demand, high-mismatch groups first.** These are regulated health professionals (a licensing roadmap plus bridge jobs such as pharmacy technician or RPN) and engineers in Alberta (EIT, technologist and HSE roles as bridges).
3. **Build a referral pipeline for the two biggest clusters,** finance (Ontario banks) and tech (Ontario and Alberta). Referrals are the top request, and lack of Canadian experience is the main blocker.
4. **Steer pivots towards demand.** Common pivots that make sense: legal to AML/compliance/privacy, banking to AML/fraud, and admin/project management to tech project management or business analysis. Generic marketing, HR and project management are crowded fields.
5. **58 members (10%) gave a previous role too vague to classify** ("Student", "Business", "N/A"). They need a short follow-up or a 1:1 to set a target.

## Caveats

- The career tracks come from keyword rules on free text, so some members will be misfiled. Check `analysis/output/members_classified.csv`.
- The demand ratings are qualitative. They are based on IRCC's 2026 Express Entry categories (announced Feb 18, 2026), Alberta's 2026 AAIP priorities and the StatCan Job Vacancy and Wage Survey for Q1–Q2 2026. They have not yet been checked against Job Bank outlook data for each NOC code, because the government data sites were not reachable when this was built. That check is the next step.
