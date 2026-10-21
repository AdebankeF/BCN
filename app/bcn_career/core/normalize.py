"""
Title and skill normalization.
Maps job titles and skill phrasing common in Nigeria (and abroad generally)
to the Canadian titles and knowledge-base skills the matcher scores against.
Example: a Nigerian bank "Relationship Officer" is usually an "Account Manager"
or "Client Relations Manager" in Canada.

Plain lookup tables, no external AI. Edit the tables below to add equivalents.
Every job id must exist in seed_jobs; every canonical skill must be a skill
used in a knowledge-base job (tests check both).
"""

import re


# (foreign title patterns, Canadian title(s) to show, knowledge-base job ids[, note])
# The optional note replaces the default '"X" is usually called Y in Canada.'
# Patterns are matched as whole words after normalization, longest first, so
# "Senior Relationship Officer" and "Relationship Officer II" both match.
TITLE_EQUIVALENTS = [
    (['relationship officer', 'relationship manager', 'account officer', 'banking officer',
      'business development officer', 'business development manager', 'marketing officer',
      'corporate banking', 'personal banking advisor', 'personal banker', 'banker', 'banking'],
     'Account Manager or Client Relations Manager',
     ['account_manager', 'client_relations', 'customer_success_manager']),
    (['customer service officer', 'customer care officer', 'customer service representative',
      'customer representative', 'customer experience officer', 'front desk officer',
      'customer support specialist'],
     'Client Relations or Customer Success',
     ['client_relations', 'customer_success_manager']),
    (['internal control officer', 'internal control', 'mlro', 'aml cft officer', 'aml officer',
      'compliance officer', 'compliance analyst', 'compliance'],
     'Compliance Officer or AML Analyst',
     ['compliance_officer', 'aml_analyst']),
    (['internal auditor', 'audit officer', 'audit'],
     'Compliance Officer or Financial Analyst',
     ['compliance_officer', 'financial_analyst']),
    (['accountant', 'accounts officer', 'account clerk', 'accounts clerk', 'finance officer',
      'treasury officer', 'accounting'],
     'Financial / Accounting Analyst or Accounts Payable / Receivable Specialist',
     ['financial_analyst', 'accounts_payable']),
    (['credit analyst', 'credit officer', 'risk officer', 'loan officer'],
     'Financial Analyst or Underwriting Assistant',
     ['financial_analyst', 'underwriting_assistant']),
    (['payroll officer', 'salary officer'],
     'Payroll Specialist',
     ['payroll_specialist']),
    (['admin officer', 'administrative officer', 'admin manager', 'administrative manager',
      'office administrator', 'admin executive'],
     'Office Manager or Administrative Assistant',
     ['office_manager', 'data_entry_clerk']),
    (['personal assistant', 'secretary', 'executive secretary'],
     'Executive Assistant',
     ['executive_assistant', 'office_manager']),
    (['data entry officer', 'clerical officer', 'clerk', 'administrative assistant'],
     'Data Entry / Administrative Assistant',
     ['data_entry_clerk']),
    (['hr officer', 'hr manager', 'hr executive', 'personnel officer', 'personnel manager',
      'human resources officer', 'human resources'],
     'HR Generalist',
     ['hr_generalist']),
    (['learning and development officer', 'l d officer', 'training officer'],
     'Training Coordinator',
     ['training_coordinator']),
    (['systems analyst'],
     'Business Analyst',
     ['business_analyst']),
    (['it officer', 'ict officer', 'it support officer', 'it support administrator',
      'systems administrator', 'computer operator'],
     'IT Support / Desktop Analyst',
     ['it_support']),
    (['project officer', 'project support officer', 'project assistant'],
     'Project Coordinator',
     ['project_coordinator']),
    (['procurement officer', 'purchasing officer', 'store officer', 'storekeeper',
      'store keeper', 'procurement'],
     'Supply Chain Coordinator',
     ['supply_chain_coordinator']),
    (['logistics officer', 'dispatch officer', 'clearing and forwarding agent',
      'shipping officer', 'logistics'],
     'Logistics Coordinator',
     ['logistics_coordinator']),
    (['hse officer', 'hse coordinator', 'hse supervisor', 'safety officer', 'safety official'],
     'Health & Safety Coordinator',
     ['safety_coordinator']),
    (['brand manager', 'brand officer'],
     'Product Marketing Manager or Digital Marketing Specialist',
     ['product_marketing_manager', 'digital_marketing']),
    (['claims officer'],
     'Claims Adjuster',
     ['claims_adjuster']),
    (['underwriter', 'underwriting officer'],
     'Underwriting Assistant',
     ['underwriting_assistant']),
    (['legal officer', 'legal practitioner', 'legal adviser', 'legal advisor',
      'company secretary', 'counsel'],
     'Legal Assistant / Paralegal',
     ['legal_assistant', 'paralegal'],
     '"{original}" work needs an NCA assessment and a Law Society licence to practise in Canada. '
     'Legal Assistant / Paralegal roles are a common bridge in the meantime.'),
    (['software engineer', 'software developer', 'programmer', 'backend developer',
      'back end developer', 'java developer', 'python developer', 'net developer'],
     'Software Developer',
     ['software_developer', 'full_stack_developer'],
     '"{original}" is usually posted as Software Developer in Canada. In Alberta, Ontario and Quebec, '
     'the title "engineer" can require a provincial engineering licence.'),
    (['web developer', 'frontend developer', 'front end developer', 'full stack developer',
      'fullstack developer', 'full stack engineer'],
     'Full-Stack / Web Developer',
     ['full_stack_developer', 'software_developer']),
    (['mobile developer', 'ios developer', 'android developer', 'mobile engineer', 'flutter developer'],
     'Mobile Developer (iOS / Android)',
     ['mobile_developer']),
    (['devops engineer', 'cloud engineer', 'site reliability engineer', 'sre', 'platform engineer',
      'devops'],
     'Cloud / DevOps Specialist',
     ['devops_cloud']),
    (['data engineer', 'etl developer', 'big data engineer'],
     'Data Engineer / ETL Developer',
     ['data_engineer']),
    (['data scientist', 'machine learning engineer', 'ml engineer', 'ai engineer'],
     'Data Scientist / Machine Learning Developer',
     ['data_scientist']),
    (['quantitative analyst', 'quantitative researcher', 'quant analyst', 'quant researcher', 'quant'],
     'Quantitative Analyst',
     ['quant_analyst', 'quant_developer', 'model_validation_analyst']),
    (['quantitative developer', 'quant developer'],
     'Quantitative Developer',
     ['quant_developer', 'quant_analyst']),
    (['financial engineer', 'financial engineering'],
     'Quantitative Analyst or Derivatives / Structuring Analyst',
     ['quant_analyst', 'derivatives_structuring_analyst', 'model_validation_analyst'],
     '"{original}" is rarely a job title in Canada. The same work is usually posted as Quantitative '
     'Analyst, Derivatives / Structuring Analyst or Model Validation Analyst.'),
    (['market risk analyst', 'credit risk analyst', 'model risk analyst', 'model validation',
      'risk modeller', 'risk modeler'],
     'Model Validation / Quantitative Risk Analyst',
     ['model_validation_analyst']),
    (['structurer', 'derivatives analyst', 'derivatives trader', 'structured products'],
     'Derivatives / Structuring Analyst',
     ['derivatives_structuring_analyst', 'quant_analyst']),
    (['lecturer', 'lecturing', 'teaching', 'tutor'],
     'Teacher / Educator or Training Coordinator',
     ['teacher_educator', 'training_coordinator'],
     '"{original}" maps to Teacher / Educator (needs provincial certification) '
     'or Training Coordinator in Canada.'),
]

# Abbreviations in a title, expanded before matching ("Snr. RO" -> "senior relationship officer").
TITLE_ABBREVIATIONS = {
    'ro': 'relationship officer',
    'rm': 'relationship manager',
    'bdo': 'business development officer',
    'bdm': 'business development manager',
    'cso': 'customer service officer',
    'ico': 'internal control officer',
    'pa': 'personal assistant',
    'snr': 'senior',
    'sr': 'senior',
    'asst': 'assistant',
    'mgr': 'manager',
}

# Foreign skill phrasing -> knowledge-base skill names.
SKILL_EQUIVALENTS = {
    # Banking / compliance
    'customer due diligence': ['KYC/KYB'],
    'cdd': ['KYC/KYB'],
    'edd': ['KYC/KYB'],
    'enhanced due diligence': ['KYC/KYB'],
    'account opening': ['KYC/KYB'],
    'kyc': ['KYC/KYB'],
    'str filing': ['Transaction monitoring'],
    'suspicious transaction reporting': ['Transaction monitoring'],
    'nfiu reporting': ['Transaction monitoring'],
    'cbn regulations': ['Regulatory compliance'],
    'cbn guidelines': ['Regulatory compliance'],
    'regulatory returns': ['Regulatory compliance'],
    'internal control': ['Audit support', 'Risk assessment'],
    'internal audit': ['Audit support'],
    # Relationship / sales (Nigerian bank RO work)
    'deposit mobilization': ['Account management', 'Relationship building', 'Client relationship management'],
    'deposit mobilisation': ['Account management', 'Relationship building', 'Client relationship management'],
    'liability generation': ['Account management', 'Relationship building'],
    'portfolio management': ['Account management'],
    'customer relationship': ['Relationship management', 'Client relationship management'],
    'cross selling': ['Upselling'],
    'cross-selling': ['Upselling'],
    'customer service': ['Client communication', 'Issue resolution'],
    'complaints handling': ['Issue resolution'],
    'complaint resolution': ['Issue resolution'],
    # Accounting / payroll
    'bank reconciliation': ['Reconciliation'],
    'reconciliations': ['Reconciliation'],
    'quickbooks': ['ERP systems'],
    'sage': ['ERP systems'],
    'peachtree': ['ERP systems'],
    'ifrs': ['IFRS standards'],
    'paye': ['Payroll processing'],
    'pension remittance': ['Payroll processing'],
    'payroll administration': ['Payroll processing'],
    'budgeting': ['Budget tracking'],
    'mis reporting': ['Reporting'],
    # Office / admin
    'ms office': ['Microsoft Office'],
    'microsoft office suite': ['Microsoft Office'],
    'ms excel': ['Excel'],
    'microsoft excel': ['Excel'],
    'diary management': ['Calendar management'],
    'secretarial duties': ['Administrative management'],
    'front desk': ['Client communication'],
    # Supply chain / logistics
    'procurement': ['Vendor management', 'Vendor communication'],
    'store keeping': ['Inventory management'],
    'storekeeping': ['Inventory management'],
    'stock control': ['Inventory management'],
    'inventory control': ['Inventory management'],
    'clearing and forwarding': ['Customs documentation'],
    # Software
    'java': ['Python or Java'],
    'javascript': ['JavaScript or TypeScript'],
    'typescript': ['JavaScript or TypeScript'],
    'reactjs': ['React or Angular'],
    'react js': ['React or Angular'],
    'angular': ['React or Angular'],
    'nodejs': ['Node.js'],
    'node js': ['Node.js'],
    'html': ['HTML/CSS'],
    'css': ['HTML/CSS'],
    'git': ['Git/version control'],
    'github': ['Git/version control'],
    'kotlin': ['Swift or Kotlin'],
    'swiftui': ['Swift or Kotlin'],
    'flutter': ['Flutter or React Native'],
    'react native': ['Flutter or React Native'],
    'aws': ['Cloud platform (AWS/Azure/GCP)'],
    'azure': ['Cloud platform (AWS/Azure/GCP)'],
    'gcp': ['Cloud platform (AWS/Azure/GCP)'],
    'google cloud': ['Cloud platform (AWS/Azure/GCP)'],
    'docker': ['Docker/Kubernetes'],
    'kubernetes': ['Docker/Kubernetes'],
    'jenkins': ['CI/CD pipelines'],
    'github actions': ['CI/CD pipelines'],
    'terraform': ['Infrastructure as code (Terraform)'],
    'pyspark': ['Apache Spark'],
    'snowflake': ['Data warehousing (Snowflake or Redshift or BigQuery)'],
    'bigquery': ['Data warehousing (Snowflake or Redshift or BigQuery)'],
    'redshift': ['Data warehousing (Snowflake or Redshift or BigQuery)'],
    'tensorflow': ['ML frameworks (scikit-learn or TensorFlow or PyTorch)'],
    'pytorch': ['ML frameworks (scikit-learn or TensorFlow or PyTorch)'],
    'scikit learn': ['ML frameworks (scikit-learn or TensorFlow or PyTorch)'],
    'sklearn': ['ML frameworks (scikit-learn or TensorFlow or PyTorch)'],
    # Quantitative finance (British spellings are common on Nigerian resumes)
    'statistical modelling': ['Statistical modeling'],
    'statistics': ['Statistical modeling'],
    'econometrics': ['Statistical modeling', 'Time series analysis'],
    'credit risk modelling': ['Credit risk modeling'],
    'data modelling': ['Data modeling'],
    'option pricing': ['Derivatives pricing'],
    'options pricing': ['Derivatives pricing'],
    'black scholes': ['Derivatives pricing'],
    'value at risk': ['Market risk (VaR)'],
    'basel': ['OSFI guidelines (E-23, Basel III)'],
    'fixed income': ['Financial instruments'],
    'vba': ['Python or VBA'],
    # Other
    'hse': ['Safety regulations'],
    'staff training': ['Training delivery', 'Facilitation'],
    'stakeholder engagement': ['Stakeholder communication', 'Stakeholder management'],
}


def _clean(text):
    s = (text or '').lower()
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def _expand_abbreviations(text):
    return ' '.join(TITLE_ABBREVIATIONS.get(w, w) for w in text.split())


def _has_phrase(haystack, phrase):
    return re.search(r'(^| )' + re.escape(phrase) + r'( |$)', haystack) is not None


_PATTERNS = sorted(
    ((_clean(p), i) for i, entry in enumerate(TITLE_EQUIVALENTS) for p in entry[0]),
    key=lambda x: len(x[0]), reverse=True,
)


def normalize_title(title):
    """Map a title to its Canadian equivalent.

    Returns {'original', 'canadian_title', 'job_ids', 'note'}, or None when the
    title isn't in the table.
    """
    cleaned = _expand_abbreviations(_clean(title))
    if not cleaned:
        return None
    for pattern, i in _PATTERNS:
        if _has_phrase(cleaned, pattern):
            entry = TITLE_EQUIVALENTS[i]
            canadian, job_ids = entry[1], entry[2]
            original = ' '.join((title or '').split())
            note = entry[3] if len(entry) > 3 else '"{original}" is usually called {canadian} in Canada.'
            return {
                'original': original,
                'canadian_title': canadian,
                'job_ids': list(job_ids),
                'note': note.format(original=original, canadian=canadian),
            }
    return None


def normalize_skills(skills):
    """Return the user's skills plus the knowledge-base skills they're equivalent to.

    The original skills are kept (in order) so nothing the user typed is lost.
    """
    result = list(skills)
    seen = {_clean(s) for s in skills}
    for skill in skills:
        cleaned = _clean(skill)
        for phrase, canonical in SKILL_EQUIVALENTS.items():
            if _has_phrase(cleaned, _clean(phrase)):
                for c in canonical:
                    if _clean(c) not in seen:
                        seen.add(_clean(c))
                        result.append(c)
    return result


def skills_in_text(text):
    """Knowledge-base skills implied by foreign phrasing found in free text (e.g. a resume)."""
    cleaned = _clean(text)
    found = []
    for phrase, canonical in SKILL_EQUIVALENTS.items():
        if _has_phrase(cleaned, _clean(phrase)):
            for c in canonical:
                if c not in found:
                    found.append(c)
    return found
