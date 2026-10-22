"""Market scan, October 22, 2026 (Banks): 251 live Canadian postings for the 49 roles in jobs_lanes.py,
from Canada Job Bank first, then Indeed Canada and LinkedIn public listings (3-8 per role).

seed_jobs applies these on top of each role's definition. What changes:
- 'supporting': replaces the role's supporting skills. Generic ones (teamwork, attention to detail) give
  way to what postings actually named, often software. Kept to 3-5 so scores aren't diluted.
- 'core': replaces the core skills, only where postings clearly disagreed with ours.
- 'note': added to the role's "In Canadian words" text.

Not copied from the scan: its long skill phrases (resumes don't use that wording) and its "required"
certificate flags, many of which apply only in BC, Ontario or Quebec, or to one stream of a job.
Certificates stay Alberta-first as set in jobs_lanes.py. Repeat the scan every few months and update
this file. Thin evidence (flagged in the scan): small_business_owner, photographer,
community_support_worker, mental_health_counsellor, mortgage_agent.
"""

SCAN_DATE = '2026-10-22'

MARKET_SCAN = {
    # ── Health, care & community ──
    'registered_nurse': {
        'supporting': ['Electronic health records', 'Patient education', 'IV therapy', 'Wound care', 'Triage'],
        'note': 'Postings also ask for BLS (Basic Life Support); acute care adds ACLS.'},
    'licensed_practical_nurse': {
        'supporting': ['Infection prevention and control', 'Patient education', 'IV therapy', 'Phlebotomy',
                       'Palliative care'],
        'note': 'In Ontario the same job is called Registered Practical Nurse (RPN).'},
    'personal_support_worker': {
        'supporting': ['Meal preparation', 'First aid and CPR', 'Dementia care', 'Mobility assistance'],
        'note': 'Most postings ask for First Aid and CPR, a vulnerable-sector check and a TB test. Some '
                'employers accept foreign-trained nurses and nursing students in place of the certificate.'},
    'medical_laboratory_technologist': {
        'supporting': ['Laboratory information systems', 'Microscopy', 'Phlebotomy', 'Hematology',
                       'Clinical microbiology']},
    'pharmacy_technician': {
        'supporting': ['Patient service', 'Compounding', 'Insurance billing', 'Vaccine storage (cold chain)']},
    'physiotherapist': {
        'supporting': ['Patient education', 'Rehabilitation', 'Outcome measures', 'Discharge planning']},
    'social_worker': {
        'supporting': ['Trauma-informed practice', 'Advocacy', 'Cultural competence', 'Psychosocial assessment'],
        'note': 'Alberta also registers social workers with a diploma; health-authority case manager roles '
                'usually want an MSW.'},
    'mental_health_counsellor': {
        'supporting': ['Group facilitation', 'Trauma-informed practice', 'Cognitive behavioural therapy (CBT)',
                       'Substance use support'],
        'note': 'Rules differ by province: Ontario, Quebec, Nova Scotia and New Brunswick regulate the title; '
                'elsewhere employers usually ask for association membership, such as CCPA.'},
    'early_childhood_educator': {
        'note': 'Postings also ask for Emergency Child Care First Aid and CPR, and a criminal record and child '
                'intervention check.'},
    'medical_office_assistant': {
        'supporting': ['Medical billing', 'Confidentiality', 'Microsoft Office', 'Patient registration'],
        'note': 'Health authorities may test typing speed (around 40 words per minute). Some call this job '
                '"Unit Clerk".'},
    'paramedic': {
        'supporting': ['Crisis communication', 'IV therapy', 'Defibrillation', 'Oxygen therapy']},
    'settlement_worker': {
        'supporting': ['Languages other than English', 'Interpretation', 'Referrals', 'Workshop facilitation'],
        'note': 'Postings often ask for a community language (such as Arabic, Swahili, Somali, Punjabi, Hindi '
                'or Urdu) as well as English: a real advantage for newcomers. Many also ask for a driver\'s '
                'licence to take clients to appointments. In Alberta, AAISA certification is an asset.'},
    'community_support_worker': {
        'supporting': ['Mental health first aid', 'Trauma-informed practice', 'First aid and CPR',
                       'Activities of daily living']},
    'employment_counsellor': {
        'supporting': ['Labour market research', 'Group facilitation', 'Case notes', 'Barriers to employment']},

    # ── Transport, manufacturing & production ──
    'truck_driver': {
        'supporting': ['Customer service', 'Defensive driving', 'Electronic logging device (ELD)',
                       'Dangerous goods (TDG)'],
        'note': 'Class 1 in Alberta is the same as AZ in Ontario. TDG is needed only for dangerous goods.'},
    'warehouse_associate': {
        'core': ['Order picking', 'Shipping and receiving', 'Inventory management', 'Workplace safety',
                 'Packing and labelling'],
        'supporting': ['Handheld scanners', 'Pallet jack', 'Warehouse management system (WMS)',
                       'Forklift operation']},
    'forklift_operator': {
        'supporting': ['Inventory management', 'Handheld scanners', 'Reach truck', 'WHMIS'],
        'note': 'There is no government forklift licence in Canada: the certificate comes from a short '
                'employer or training-school course.'},
    'machine_operator': {
        'supporting': ['Reading work orders', 'Measuring tools', 'Reading blueprints', 'Lean manufacturing']},
    'manufacturing_quality_inspector': {
        'supporting': ['ISO 9001', 'Root cause analysis', 'Reading drawings', 'GD&T', 'Nonconformance reports']},
    'production_supervisor': {
        'supporting': ['Lean manufacturing', 'Root cause analysis', 'Scheduling', 'Six Sigma']},
    'dispatcher': {
        'core': ['Scheduling', 'Route planning', 'Radio and phone communication', 'Problem solving',
                 'Dispatch software (TMS)'],
        'supporting': ['GPS tracking', 'Data entry', 'Load boards (DAT or Loadlink)', 'Bills of lading'],
        'note': 'This is an office job: postings did not ask for a driver\'s licence.'},
    'cook': {
        'supporting': ['Menu planning', 'Inventory management', 'Allergy-safe cooking', 'Banquet and buffet service'],
        'note': 'The real entry requirement is a food handler or food safety certificate. Red Seal is preferred, '
                'and asked for mainly in hospitals and other institutions.'},

    # ── Retail, hospitality, sales & services ──
    'retail_sales_associate': {
        'supporting': ['Upselling', 'Inventory management', 'Visual merchandising', 'Loss prevention']},
    'store_manager': {
        'supporting': ['Merchandising', 'Loss prevention', 'Budgeting', 'Hiring', 'Sales reporting']},
    'sales_representative': {
        'supporting': ['Relationship building', 'Product knowledge', 'Cold calling', 'Pipeline management']},
    'real_estate_agent': {
        'supporting': ['CRM software', 'Marketing', 'MLS', 'Lead generation'],
        'note': 'Most real estate work is paid by commission, not salary.'},
    'insurance_broker': {
        'supporting': ['CRM software', 'Sales', 'Claims support', 'Cross-selling',
                       'Broker management systems (Epic or Compu-Quote)'],
        'note': 'Life and health insurance need a separate licence (LLQP).'},
    'mortgage_agent': {
        'supporting': ['Credit analysis', 'Sales', 'CRM software', 'Debt service ratios'],
        'note': 'Some salaried mortgage underwriter and administrator jobs hire before you are licensed and '
                'pay for the course.'},
    'food_service_supervisor': {
        'supporting': ['Inventory management', 'Training staff', 'Point of sale', 'Cost control']},
    'hotel_front_desk_agent': {
        'supporting': ['Hotel software (Opera)', 'Languages other than English', 'Upselling', 'Night audit'],
        'note': 'Opera is the hotel software most postings name. Postings also say "Guest Service Agent".'},
    'security_guard': {
        'supporting': ['CCTV monitoring', 'Customer service', 'First aid and CPR', 'De-escalation'],
        'note': 'Many postings require First Aid and CPR as well as the security licence.'},
    'property_manager': {
        'supporting': ['Budgeting', 'Property management software (Yardi)', 'Vendor management',
                       'Residential Tenancies Act'],
        'note': 'Yardi is the software postings name most often.'},
    'bookkeeper': {
        'supporting': ['Payroll', 'Excel', 'Sage 50', 'Government remittances', 'Financial statements']},
    'recruiter': {
        'supporting': ['LinkedIn Recruiter', 'Employment standards', 'Negotiation', 'Boolean search']},
    'facilities_manager': {
        'supporting': ['Space planning', 'Work order systems (CMMS)', 'Contract management',
                       'Preventive maintenance']},
    'receptionist': {
        'supporting': ['Mail handling', 'Confidentiality', 'Meeting room booking', 'Payment processing']},
    'small_business_owner': {
        'supporting': ['Sales', 'Social media', 'Supplier management', 'Cash flow management']},

    # ── Science, environment, agriculture & animals ──
    'laboratory_technician': {
        'supporting': ['Quality control', 'Chemistry', 'LIMS', 'Standard operating procedures (SOPs)'],
        'note': 'Industrial and environmental labs ask for a science diploma; medical labs are a separate '
                'regulated job (see Medical Laboratory Technologist).'},
    'environmental_technician': {
        'supporting': ['GIS', 'Report writing', 'Environmental regulations', 'Groundwater sampling',
                       'Chain of custody'],
        'note': 'A driver\'s licence is effectively required for field work. In Alberta, C.E.T. eligibility '
                '(ASET) is an asset.'},
    'veterinary_technician': {
        'supporting': ['Radiography', 'Anaesthesia monitoring', 'Record keeping', 'Venipuncture'],
        'note': 'Registration usually needs the VTNE, the national veterinary technician exam.'},
    'farm_supervisor': {
        'supporting': ['Agronomy', 'Animal health', 'Scheduling', 'Biosecurity']},
    'food_safety_specialist': {
        'supporting': ['Root cause analysis', 'Sanitation programs', 'Allergen management', 'CFIA inspections'],
        'note': 'Food plants also name BRCGS or other GFSI audit schemes.'},

    # ── Creative, language & built environment ──
    'graphic_designer': {
        'supporting': ['Figma', 'Print production', 'Motion graphics', 'Canva'],
        'note': 'A portfolio is required: most postings won\'t consider you without one.'},
    'videographer_video_editor': {
        'supporting': ['Motion graphics', 'Colour grading', 'Social media video', 'DaVinci Resolve or Final Cut'],
        'note': 'A portfolio or demo reel is required: some postings say applications without one are not '
                'considered.'},
    'photographer': {
        'supporting': ['Adobe Lightroom', 'Adobe Photoshop', 'Marketing', 'Booking and invoicing'],
        'note': 'Field, product and real estate jobs usually want a driver\'s licence and your own camera gear.'},
    'translator_interpreter': {
        'supporting': ['Translation software (Trados or memoQ)', 'Terminology research', 'Confidentiality',
                       'Subtitling'],
        'note': 'Translator jobs mostly want English and French; community and medical interpreting uses many '
                'other languages.'},
    'technical_writer': {
        'supporting': ['Markdown or HTML', 'MadCap Flare', 'Confluence', 'Version control'],
        'note': 'MadCap Flare is the tool postings name most often.'},
    'architect': {
        'supporting': ['Building envelope', 'Client communication', 'SketchUp', 'Specifications writing']},
    'urban_planner': {
        'supporting': ['Zoning bylaws', 'Report writing', 'Data analysis', 'Stakeholder engagement'],
        'note': 'RPP is required for senior roles; junior roles accept candidate membership.'},
}


def apply_scan(job):
    """Update one role definition (a dict) in place from the scan."""
    scan = MARKET_SCAN.get(job['id'])
    if not scan:
        return job
    if 'core' in scan:
        job['core_skills'] = list(scan['core'])
    if 'supporting' in scan:
        job['supporting_skills'] = list(scan['supporting'])
    if scan.get('note'):
        gap = job.get('terminology_gap', '')
        job['terminology_gap'] = (gap + ' ' + scan['note']).strip()
    return job
