"""Profile BCN members and match their career tracks to Canadian labour demand.

Usage: python3 analysis/analyze_members.py [data/member_survey.tsv]
Writes analysis/output/*.csv and prints a markdown summary to stdout.
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "member_survey.tsv"
OUT = ROOT / "analysis" / "output"

# Ordered (first match wins) keyword rules mapping "previous work" to a career track.
TRACK_RULES = [
    ("Pharmacist", r"pharmac"),
    ("Physician", r"physician|medical doctor|\bdoctor\b|medical officer|radiology"),
    ("Nurse", r"\bnurse\b|registered nurse"),
    ("Allied health / lab / vet", r"laborator|lab assistant|phlebotomy|physio|veterinar|dietitian|medical lab|social worker|quality assurance technician|health ?care$"),
    ("HR / people", r"human resource|\bhr\b|h\.r|people and culture|total rewards|training and development"),
    ("Cybersecurity / GRC / IT audit", r"cyber|\bgrc\b|it audit|security & compliance|network and security|access control"),
    ("AML / compliance / fraud / risk", r"\baml\b|anti-money|compliance|fraud|transaction monitoring|risk|regulat"),
    ("Software / cloud / DevOps", r"software|developer|devops|\bsre\b|cloud|backend|front-?end|full stack|ml engineer|database admin"),
    ("Data / BI analytics", r"data|business intelligence|\bbi\b|analytics|business analys"),
    ("IT support / telecom", r"it support|technical support|tech support|it specialist|it manager|telecom|it solutions|i\.t|information technology|transmission engineer|application support"),
    ("Product / UX", r"product|\bux\b|ui/ux|user research|creative designer"),
    ("Accounting / audit", r"account(ing|ant)|audit|tax|financial control|fp&a|financial analys|treasury|bookkeep"),
    ("Banking / financial services", r"bank|financ|insurance|investment|wealth|pension|credit|payment|underwriter|relationship man"),
    ("Legal", r"law|legal|counsel"),
    ("Project / program management", r"project|program|scrum|pmo"),
    ("Engineering / construction / HSE", r"engineer|construction|quantity surveyor|architect|geolog|geoscience|chemist|building|safety|ohs|hse|surveyor|oil"),
    ("Supply chain / logistics / procurement", r"supply chain|logistic|procurement|warehouse|fleet|weighbridge"),
    ("Marketing / comms / PR", r"market|brand|communication|public relations|\bpr\b|content|media|art director|graphic|social media"),
    ("Sales / business development", r"sales|business development|account (manager|management)|key account"),
    ("Customer service / success", r"customer|\bcx\b|\bcsr\b|client"),
    ("Education / research", r"teach|lectur|tutor|research|librar|work coach|counsell?or"),
    ("Operations / admin / management", r"operation|admin|office|manag|director|event|executive|civil service|government|policy|consult"),
]

# Demand signals per track (2026). EE = Express Entry category-based draws.
# Sources: IRCC 2026 categories (Feb 18 2026), AAIP 2026 priorities, StatCan JVWS Q1-Q2 2026.
DEMAND = {
    "Pharmacist": ("High", "EE Healthcare category; AB/ON/MB/SK health PNP streams", "PEBC licensing required; pharmacy technician/assistant is a bridge"),
    "Physician": ("Very high", "EE Healthcare + new 2026 Physicians category; AB Dedicated Health Care Pathway", "MCC exams + residency/practice-ready assessment"),
    "Nurse": ("Very high", "EE Healthcare category; every province short", "NNAS + provincial college; RPN/PSW interim"),
    "Allied health / lab / vet": ("High", "EE Healthcare category (med lab techs, physio, etc.)", "CSMLS / profession-specific licensing"),
    "Software / cloud / DevOps": ("Medium-High", "EE STEM category; AB Accelerated Tech Pathway; dev vacancies rising (StatCan)", "Competitive; Canadian references matter"),
    "Data / BI analytics": ("Medium-High", "EE STEM (data scientists); AB Tech Pathway", "Crowded at junior level; domain + SQL/cloud certs help"),
    "Cybersecurity / GRC / IT audit": ("High", "EE STEM; AB Tech Pathway (security analysts)", "CISSP/CISA/Security+ widely asked"),
    "IT support / telecom": ("Medium", "User support technicians among rising vacancies (StatCan)", "Good entry point; CompTIA certs"),
    "Product / UX": ("Medium", "Partly in AB Tech Pathway", "Concentrated in Toronto/Vancouver/Calgary tech"),
    "Engineering / construction / HSE": ("High", "EE STEM + Trades categories; construction priority in AB", "P.Eng / provincial licensing; EIT, technologist and HSE roles are bridges"),
    "Accounting / audit": ("Medium", "Steady demand; not an EE priority category", "CPA Canada recognition (ICAN/ACCA partial credit)"),
    "AML / compliance / fraud / risk": ("Medium", "Steady demand at banks/fintechs (Toronto-heavy)", "CAMS certification is the common filter"),
    "Banking / financial services": ("Low-Medium", "Not an EE priority; frontline bank roles available", "CSC/CIRO licensing for advisor roles"),
    "Legal": ("Low", "Not a priority; long requalification", "NCA exams; pivot to AML/compliance/privacy/legal ops is common"),
    "Project / program management": ("Medium", "Generic PM not a priority category; strong when paired with tech/construction/health", "PMP; domain matters more than title"),
    "Supply chain / logistics / procurement": ("Medium", "Transport occupations are a new 2026 EE category", "CSCMP/SCMP certs"),
    "Marketing / comms / PR": ("Low-Medium", "Not a priority; competitive", "Portfolio + Canadian references"),
    "Sales / business development": ("Medium", "Retail/wholesale managers among rising vacancies", "Easiest corporate re-entry for many"),
    "HR / people": ("Low-Medium", "Not a priority", "CPHR certification"),
    "Customer service / success": ("Medium", "Many openings, lower pay", "Bridge role; customer success in tech pays better"),
    "Education / research": ("Medium", "EE Education category (teachers, ECEs); new Researchers category", "Provincial teaching certification"),
    "Operations / admin / management": ("Low-Medium", "Not a priority unless senior managers with Canadian experience (new 2026 EE category)", "Broad; needs a sharper target"),
    "Unclear / student": ("n/a", "", "Needs a 1:1 conversation to set a target"),
}

PROVINCES = ["Ontario", "Alberta", "BC", "Manitoba", "Saskatchewan", "Quebec",
             "Nova Scotia", "New Brunswick", "Newfoundland & Labrador", "Not yet in Canada"]


def classify(prev: str, industry: str) -> str:
    text = f"{prev}".lower()
    for track, pattern in TRACK_RULES:
        if re.search(pattern, text):
            return track
    # Vague answers ("Student", "Business", "N/A") are left for a 1:1 conversation.
    return "Unclear / student"


def primary_province(p: str) -> str:
    p = p.strip()
    if p.lower().startswith("all provinces"):
        return "Multiple"
    first = p.split(",")[0].strip()
    if first in PROVINCES:
        return first
    return "Not yet in Canada" if first in {"Nigeria", "Malaysia"} else first


def status(row) -> str:
    feel = str(row["feel"]).lower()
    emp = str(row["employment_type"]).lower()
    if "appropriately" in feel:
        return "Appropriately employed"
    if any(k in feel for k in ("unemploy", "not employ", "no employment", "searching", "not yet employed", "i need a job")) \
            or any(k in emp for k in ("unemploy", "not employed", "no job", "none", "not working", "searching", "job hunting")):
        return "Unemployed"
    if "underemploy" in feel or "not in my field" in feel or "not the role" in feel or "low job" in feel:
        return "Underemployed"
    return "Unclear"


def main():
    df = pd.read_csv(DATA, sep="\t", dtype=str, keep_default_na=False)
    df["track"] = [classify(p, i) for p, i in zip(df.previous_work, df.industry)]
    df["province1"] = df.province.map(primary_province)
    df["status"] = df.apply(status, axis=1)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "members_classified.csv", index=False)

    n = len(df)
    print(f"# BCN member profile (n={n})\n")

    print("## Where members are\n")
    print(df.province1.value_counts().to_frame("members").to_markdown(), "\n")

    print("## Employment status\n")
    s = df.status.value_counts()
    print((s.to_frame("members").assign(pct=(s / n * 100).round(0))).to_markdown(), "\n")

    print("## Career tracks x demand\n")
    t = df.groupby("track").agg(
        members=("track", "size"),
        under_or_unemployed=("status", lambda x: int(x.isin(["Underemployed", "Unemployed"]).sum())),
    )
    t["pct_not_aligned"] = (t.under_or_unemployed / t.members * 100).round(0)
    t["demand"] = [DEMAND[k][0] for k in t.index]
    t["demand_signal"] = [DEMAND[k][1] for k in t.index]
    t["gate"] = [DEMAND[k][2] for k in t.index]
    t = t.sort_values("members", ascending=False)
    t.to_csv(OUT / "tracks_vs_demand.csv")
    print(t.to_markdown(), "\n")

    print("## Track x province (top provinces)\n")
    top = ["Ontario", "Alberta", "BC", "Manitoba", "Saskatchewan", "Not yet in Canada"]
    x = pd.crosstab(df.track, df.province1).reindex(columns=[c for c in top if c in df.province1.unique()], fill_value=0)
    x = x.loc[x.sum(axis=1).sort_values(ascending=False).index]
    x.to_csv(OUT / "track_by_province.csv")
    print(x.to_markdown(), "\n")

    print("## Biggest barrier\n")
    print(df.barrier.value_counts().to_frame("members").to_markdown(), "\n")

    print("## Support wanted (multi-select)\n")
    sup = df.supports_wanted.str.split(",").explode().str.strip()
    sup = sup[sup != ""].value_counts()
    print((sup.to_frame("members").assign(pct=(sup / n * 100).round(0))).head(10).to_markdown(), "\n")

    print("## Engagement\n")
    print(df.engagement.value_counts().to_frame("members").to_markdown(), "\n")

    print("## Gained so far\n")
    got = (df.gained.str.strip() != "None yet").sum()
    print(f"{got} of {n} members ({got / n:.0%}) report gaining something (interview/offer/referral/mentorship).\n")


if __name__ == "__main__":
    main()
