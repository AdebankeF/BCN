"""Emerging careers page (Banks, 2026-10-22): newer and growing careers members may not know.

Every entry names the published list it comes from. No figures, percentages or rankings on the page
(the no-invented-stats rule): members follow the source links for detail. Skilled trades and licensed
engineering roles stay out, as everywhere in the app. Review these lists each year.
"""

SOURCES = {
    'li_ca': ('LinkedIn Jobs on the Rise 2026, Canada',
              'https://www.bnnbloomberg.ca/business/2026/01/12/these-are-the-15-fastest-growing-jobs-in-canada-according-to-linkedin/'),
    'li_us': ('LinkedIn Jobs on the Rise 2026, United States',
              'https://www.beckershospitalreview.com/workforce/25-fastest-growing-jobs-in-the-us-linkedin'),
    'wef': ('World Economic Forum, Future of Jobs Report 2025',
            'https://www.weforum.org/publications/the-future-of-jobs-report-2025/in-full/2-jobs-outlook/'),
    'bls': ('US Bureau of Labor Statistics, Employment Projections 2025-35',
            'https://www.bls.gov/news.release/ecopro.nr0.htm'),
}

# (career, what it is, sources, who it suits, app role id, honest note)
EMERGING = [
    ('AI Engineer',
     'Builds products and tools on top of AI models, such as assistants, search over company documents and automation.',
     ['li_ca', 'li_us'], 'Software developers, data scientists and IT professionals', 'ai_llm_developer', ''),
    ('AI Consultant / AI Strategist',
     'Helps organisations decide where AI fits, then guides teams to adopt it safely.',
     ['li_ca', 'li_us'], 'Business analysts, project managers, trainers and change managers', 'ai_adoption_lead', ''),
    ('Data Annotator / AI Trainer',
     'Writes, checks and corrects AI answers, often using knowledge from your own profession.',
     ['li_us'], 'Accountants, nurses, lawyers, teachers and other subject experts', 'ai_trainer',
     'Much of this is contract work. Never pay to join a platform.'),
    ('AI / Machine Learning Researcher',
     'Invents and tests new AI methods, including making AI systems safer.',
     ['li_ca', 'li_us'], 'Researchers, lecturers and engineers with strong maths and coding', 'ml_research_scientist', ''),
    ('AI and Machine Learning Specialist',
     'Builds and improves the models that let software predict, classify and recommend.',
     ['wef'], 'Data analysts, statisticians and software developers', 'data_scientist', ''),
    ('Big Data Specialist / Data Engineer',
     'Builds the systems that collect, clean and move large amounts of data.',
     ['wef'], 'Database administrators, software developers and data analysts', 'data_engineer', ''),
    ('FinTech Engineer',
     'Builds the software behind digital banking, payments and investing.',
     ['wef'], 'Software developers, especially with banking experience', 'software_developer',
     'In Canada this is usually posted as Software Developer at a financial or fintech company.'),
    ('Security Management Specialist / Information Security Analyst',
     'Protects organisations from cyber attacks and manages security risk.',
     ['wef'], 'IT support, network and compliance professionals', 'cybersecurity_analyst', ''),
    ('Fraud Investigator',
     'Detects and investigates fraud such as scams, stolen cards and fake accounts.',
     ['li_ca'], 'Bank, AML and compliance professionals', 'fraud_analyst', ''),
    ('Database Analyst',
     'Looks after an organisation\'s databases and turns their data into reports.',
     ['li_ca'], 'Data analysts and IT professionals', 'data_analyst', ''),
    ('IT Support Specialist',
     'Keeps staff computers, accounts and software working.',
     ['li_ca'], 'Anyone with hands-on IT or help desk experience', 'it_support', ''),
    ('Data Center Technician',
     'Installs and maintains the servers and equipment inside data centres that run cloud and AI services.',
     ['li_us'], 'IT support and network technicians', 'it_support',
     'The BCN app has no data centre role yet. IT Support is the usual way in.'),
    ('Psychotherapist',
     'Helps people with mental health concerns through talking therapy.',
     ['li_ca'], 'Counsellors, psychologists and social workers', 'mental_health_counsellor',
     'Regulated in some provinces, such as Ontario.'),
    ('Psychiatric Nurse Practitioner',
     'An advanced practice nurse who assesses, diagnoses and treats mental health conditions.',
     ['li_us', 'bls'], 'Registered nurses ready for graduate study', 'registered_nurse',
     'Needs an RN licence first, then a nurse practitioner master\'s degree and licence.'),
    ('Health Care Aide / Home Health Aide',
     'Supports people with daily living at home, in care homes and in hospitals.',
     ['bls'], 'Caregivers, nursing assistants and nurses trained abroad', 'personal_support_worker',
     'BLS names healthcare support among the fastest-growing groups of jobs.'),
    ('Healthcare Reimbursement Specialist',
     'Makes sure clinics and hospitals get paid correctly by insurers.',
     ['li_us'], 'Medical office, billing and insurance claims staff', 'medical_office_assistant',
     'Mostly a US role because of private health insurance. In Canada, look at medical billing and claims roles.'),
    ('Fundraising Officer',
     'Raises money for charities and non-profits through donors, grants and events.',
     ['li_us'], 'Grant writers, sales and relationship managers', 'grant_writer', ''),
    ('Public Affairs Specialist',
     'Manages how an organisation communicates with government, media and the public.',
     ['li_us'], 'Communications, PR and policy professionals', 'communications_advisor', ''),
    ('Founder',
     'Starts and runs a new business.',
     ['li_ca'], 'Anyone who has run a business, at home or abroad', 'small_business_owner', ''),
]

# US job titles for the career itself. The card falls back to the app role's US titles (us_titles.py)
# only when the career is posted under the same name as that role.
CAREER_US_TITLES = {
    'Database Analyst': ['Database Analyst', 'Data Analyst', 'Business Intelligence (BI) Analyst'],
    'Data Center Technician': ['Data Center Technician', 'Data Center Operations Technician',
                               'Critical Facilities Technician'],
    'Psychiatric Nurse Practitioner': ['Psychiatric-Mental Health Nurse Practitioner (PMHNP)',
                                       'Psychiatric Nurse Practitioner'],
    'Healthcare Reimbursement Specialist': ['Reimbursement Specialist', 'Medical Billing Specialist',
                                            'Revenue Cycle Specialist'],
    'Founder': ['Founder', 'Co-Founder', 'Entrepreneur', 'Small Business Owner'],
}

# Careers whose app role is a first step towards them, not the same job.
STARTING_POINT = {'Data Center Technician', 'Psychiatric Nurse Practitioner'}

# Roles the WEF Future of Jobs Report 2025 expects to shrink, with where the same skills can go.
SHRINKING = [
    ('Data Entry Clerk', ['data_analyst', 'ai_trainer', 'medical_office_assistant']),
    ('Bank Teller', ['personal_banking_advisor', 'client_services_officer', 'fraud_analyst']),
    ('Cashier', ['retail_sales_associate', 'customer_success_manager', 'store_manager']),
]

# Section headings on the page, in order, and which careers sit under each (critique, 2026-10-22).
GROUPS = [
    ('AI', ['AI Engineer', 'AI Consultant / AI Strategist', 'Data Annotator / AI Trainer',
            'AI / Machine Learning Researcher', 'AI and Machine Learning Specialist']),
    ('Technology and data', ['Big Data Specialist / Data Engineer', 'FinTech Engineer',
                             'Security Management Specialist / Information Security Analyst',
                             'Database Analyst', 'IT Support Specialist', 'Data Center Technician']),
    ('Health and care', ['Psychotherapist', 'Psychiatric Nurse Practitioner',
                         'Health Care Aide / Home Health Aide', 'Healthcare Reimbursement Specialist']),
    ('Finance, business and community', ['Fraud Investigator', 'Fundraising Officer',
                                         'Public Affairs Specialist', 'Founder']),
]
