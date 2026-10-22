"""What each role is usually called on US job boards (Banks, 2026-10-22: many members apply to US and
remote employers). Shown on the match card and the emerging careers page. Only roles where the US
wording differs from or adds to the Canadian title are listed.
"""

US_TITLES = {
    # Technology and AI
    'software_developer': ['Software Engineer'],
    'full_stack_developer': ['Full Stack Engineer', 'Software Engineer'],
    'mobile_developer': ['iOS Engineer', 'Android Engineer'],
    'devops_cloud': ['Site Reliability Engineer (SRE)', 'DevOps Engineer', 'Cloud Engineer'],
    'data_engineer': ['Data Engineer', 'Analytics Engineer'],
    'data_scientist': ['Machine Learning Engineer', 'Data Scientist'],
    'data_analyst': ['Data Analyst', 'Business Intelligence (BI) Analyst'],
    'cybersecurity_analyst': ['Information Security Analyst', 'SOC Analyst'],
    'quality_analyst': ['QA Engineer', 'Software Development Engineer in Test (SDET)'],
    'it_support': ['IT Support Specialist', 'Help Desk Technician'],
    'ux_designer': ['Product Designer', 'UX Designer'],
    'ai_llm_developer': ['AI Engineer', 'Generative AI Engineer', 'LLM Engineer'],
    'mlops_specialist': ['MLOps Engineer', 'ML Platform Engineer'],
    'ai_adoption_lead': ['AI Consultant', 'AI Strategist', 'AI Enablement Lead'],
    'ai_trainer': ['Data Annotator', 'AI Data Trainer'],
    'ai_evals_red_team': ['AI Red Teamer', 'AI Evaluation Engineer'],
    'ml_research_scientist': ['AI/ML Researcher', 'Research Scientist'],
    'ai_safety_researcher': ['Alignment Researcher', 'Research Scientist (Safety)'],
    'ai_policy_analyst': ['AI Policy Analyst', 'Tech Policy Analyst'],
    'trust_safety_specialist': ['Trust & Safety Analyst', 'Content Policy Analyst'],

    # Finance, banking and insurance
    'aml_analyst': ['BSA/AML Analyst', 'AML Investigator'],
    'compliance_officer': ['Compliance Analyst', 'Compliance Specialist'],
    'financial_analyst': ['Financial Analyst', 'Staff Accountant'],
    'accounts_payable': ['AP Specialist', 'AR Specialist'],
    'bookkeeper': ['Full-Charge Bookkeeper'],
    'personal_banking_advisor': ['Personal Banker', 'Universal Banker'],
    'client_services_officer': ['Client Service Associate'],
    'financial_advisor': ['Financial Advisor', 'Wealth Advisor'],
    'fraud_analyst': ['Fraud Investigator', 'Fraud Analyst'],
    'mortgage_agent': ['Mortgage Loan Originator (MLO)'],
    'insurance_broker': ['Insurance Agent', 'Insurance Producer'],
    'real_estate_agent': ['Realtor', 'Real Estate Agent'],
    'claims_adjuster': ['Claims Adjuster', 'Claims Examiner'],

    # Health, care and community
    'registered_nurse': ['Registered Nurse (RN)'],
    'licensed_practical_nurse': ['Licensed Practical Nurse (LPN)', 'Licensed Vocational Nurse (LVN)'],
    'personal_support_worker': ['Certified Nursing Assistant (CNA)', 'Home Health Aide'],
    'medical_laboratory_technologist': ['Medical Technologist', 'Clinical Laboratory Scientist'],
    'medical_lab_assistant': ['Phlebotomist', 'Lab Assistant'],
    'pharmacy_assistant': ['Pharmacy Clerk', 'Pharmacy Aide'],
    'physiotherapist': ['Physical Therapist (PT)'],
    'rehab_assistant': ['Physical Therapy Aide', 'Rehabilitation Aide'],
    'paramedic': ['Paramedic', 'EMT'],
    'medical_office_assistant': ['Medical Administrative Assistant', 'Medical Receptionist', 'Patient Coordinator'],
    'mental_health_counsellor': ['Mental Health Counselor', 'Therapist'],
    'early_childhood_educator': ['Preschool Teacher', 'Childcare Worker'],
    'clinical_research_coordinator': ['Clinical Research Coordinator (CRC)'],
    'drug_safety_associate': ['Pharmacovigilance Specialist', 'Drug Safety Associate'],
    'employment_counsellor': ['Career Counselor', 'Workforce Development Specialist'],
    'settlement_worker': ['Resettlement Caseworker', 'Immigrant Services Caseworker'],
    'community_support_worker': ['Case Manager', 'Community Health Worker'],

    # Business, people and operations
    'hr_generalist': ['HR Generalist', 'HR Business Partner'],
    'recruiter': ['Recruiter', 'Talent Acquisition Specialist', 'Sourcer'],
    'office_manager': ['Office Manager', 'Office Administrator'],
    'receptionist': ['Front Desk Coordinator', 'Receptionist'],
    'project_manager': ['Project Manager', 'Program Manager'],
    'product_owner': ['Product Owner', 'Product Manager'],
    'operations_analyst': ['Business Operations Analyst'],
    'account_manager': ['Account Manager', 'Account Executive'],
    'sales_representative': ['Account Executive', 'Sales Development Representative (SDR)'],
    'supply_chain_coordinator': ['Supply Chain Analyst'],
    'procurement_officer': ['Buyer', 'Purchasing Agent', 'Procurement Specialist'],
    'grant_writer': ['Development Officer', 'Fundraising Officer'],
    'communications_advisor': ['Communications Specialist', 'Public Affairs Specialist'],
    'digital_marketing': ['Digital Marketing Specialist', 'Growth Marketer'],
    'truck_driver': ['CDL-A Truck Driver'],
    'warehouse_associate': ['Fulfillment Associate', 'Warehouse Associate'],
    'security_guard': ['Security Officer'],
    'cook': ['Line Cook', 'Prep Cook'],
    # Risk & privacy
    'enterprise_risk_analyst': ['Enterprise Risk Analyst', 'Risk Manager', 'ERM Analyst'],
    'it_risk_grc_analyst': ['GRC Analyst', 'IT Risk Analyst', 'IT Audit Analyst'],
    'third_party_risk_analyst': ['Third-Party Risk Analyst', 'Vendor Risk Analyst', 'TPRM Analyst'],
    'business_continuity_analyst': ['Business Continuity Analyst', 'Resilience Analyst'],
    'insurance_underwriter': ['Underwriter', 'Commercial Lines Underwriter'],
    'privacy_analyst': ['Privacy Analyst', 'Privacy Specialist', 'Data Protection Analyst'],
    'privacy_program_manager': ['Privacy Program Manager', 'Privacy Manager'],
    'data_governance_analyst': ['Data Governance Analyst', 'Data Steward'],
    'architect': ['Architectural Designer', 'Job Captain'],
}


def us_titles_for(job_id):
    return US_TITLES.get(job_id, [])
