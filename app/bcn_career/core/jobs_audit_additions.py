"""Roles added by the October 2026 audit of the original roles (409 postings, Banks 2026-10-23).

- mechanical_civil_engineer is retired: no employer posts a combined title, and the two need different
  degrees, tools and P.Eng. registration. It becomes mechanical_engineer and civil_engineer.
- accounts_receivable: payables and receivables are posted as separate jobs.
- immigration_case_worker: the unlicensed support job members can enter, beside the licensed RCIC role.

seed_jobs adds these to its JOBS list and deletes RETIRED_IDS. Summaries live in role_summaries.ROLE_INFO.
"""

RETIRED_IDS = ['mechanical_civil_engineer']

ENGINEER_NOTE = ('Engineers trained abroad register with APEGA in Alberta (PEO in Ontario), which assesses your '
                 'degree by discipline. Most start as an Engineer-in-Training (EIT) while gaining Canadian '
                 'experience.')

AUDIT_NEW_JOBS = [
    {'id': 'mechanical_engineer', 'sector': 'engineering', 'title': 'Mechanical Engineer', 'tier': 2,
     'core_skills': ['HVAC design', 'Piping design', 'Plumbing and fire protection', 'AutoCAD', 'Revit MEP'],
     'supporting_skills': ['Load calculations (HAP or TRACE)', 'Pipe stress analysis (Caesar II)', 'P&IDs',
                           'Building codes', 'Equipment specifications'],
     'missing_certifications': ['P.Eng. licence (APEGA in Alberta)'],
     'terminology_gap': ENGINEER_NOTE,
     'recommended_actions': ['Start your APEGA application and register as an EIT',
                             'Learn Revit MEP and Canadian building codes (NBC and the Alberta Building Code)',
                             'Look at mechanical designer or project coordinator roles while you register'],
     'max_score_without_cert': 70},

    {'id': 'civil_engineer', 'sector': 'engineering', 'title': 'Civil Engineer', 'tier': 2,
     'core_skills': ['Municipal infrastructure design', 'Grading and drainage', 'Stormwater management',
                     'AutoCAD Civil 3D', 'Land development approvals'],
     'supporting_skills': ['Hydraulic modelling (HEC-RAS or PCSWMM)', 'Water distribution modelling', 'Bluebeam',
                           'Construction field reviews', 'Road design'],
     'missing_certifications': ['P.Eng. licence (APEGA in Alberta)'],
     'terminology_gap': ENGINEER_NOTE,
     'recommended_actions': ['Start your APEGA application and register as an EIT',
                             'Learn AutoCAD Civil 3D and your city\'s design standards',
                             'Look at civil designer, inspector or project coordinator roles while you register'],
     'max_score_without_cert': 70},

    {'id': 'accounts_receivable', 'sector': 'finance', 'title': 'Accounts Receivable / Collections Specialist',
     'tier': 1,
     'core_skills': ['Customer invoicing', 'Collections', 'Cash application', 'Accounts receivable aging',
                     'ERP systems'],
     'supporting_skills': ['Credit control', 'Account reconciliation', 'Excel', 'Customer communication'],
     'missing_certifications': [],
     'terminology_gap': 'Receivables is money coming in: invoicing customers and collecting payment. Postings '
                        'also say "Collections Specialist", "Credit and Collections" or, at small employers, '
                        '"Accounts Payable and Receivable Clerk".',
     'recommended_actions': ['Learn an accounting system such as QuickBooks, Sage 50 or SAP',
                             'Show collection results (for example, overdue balances reduced)',
                             'Apply to finance teams in distribution, construction and utilities'],
     'max_score_without_cert': 100},

    {'id': 'immigration_case_worker', 'sector': 'legal', 'title': 'Immigration Case Worker / Immigration Legal Assistant',
     'tier': 1,
     'core_skills': ['Immigration forms and applications', 'Document collection and review', 'IRCC online portal',
                     'Client communication', 'Case management'],
     'supporting_skills': ['Deadline tracking', 'Languages other than English', 'Legal correspondence',
                           'Confidentiality'],
     'missing_certifications': [],
     'terminology_gap': 'You prepare files under a licensed consultant (RCIC) or lawyer, who signs off. No licence '
                        'is needed for this job, but only a licensed person may give immigration advice for a fee.',
     'recommended_actions': ['Learn the IRCC online portals and the main application types',
                             'Apply to immigration law firms and RCIC practices',
                             'If you later want to advise clients yourself, look into the RCIC licence (CICC)'],
     'max_score_without_cert': 100},
]
