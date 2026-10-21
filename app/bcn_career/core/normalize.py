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
     'Account Manager, Client Relations Manager or Personal Banking Advisor',
     ['account_manager', 'client_relations', 'personal_banking_advisor', 'customer_success_manager']),
    (['teller', 'bank teller', 'cashier'],
     'Personal Banking Advisor / Financial Services Representative',
     ['personal_banking_advisor', 'client_services_officer']),
    (['customer service officer', 'customer care officer', 'customer service representative',
      'customer representative', 'customer experience officer', 'front desk officer',
      'customer support specialist'],
     'Client Relations, Customer Success or Client Services Officer',
     ['client_relations', 'customer_success_manager', 'client_services_officer', 'personal_banking_advisor']),
    (['internal control officer', 'internal control', 'mlro', 'aml cft officer', 'aml officer',
      'compliance officer', 'compliance analyst', 'compliance'],
     'Compliance Officer or AML Analyst',
     ['compliance_officer', 'aml_analyst']),
    (['internal auditor', 'audit officer', 'audit'],
     'Internal Auditor or Compliance Officer',
     ['internal_auditor', 'compliance_officer', 'financial_analyst']),
    (['accountant', 'accounts officer', 'account clerk', 'accounts clerk', 'finance officer',
      'treasury officer', 'accounting'],
     'Financial / Accounting Analyst or Accounts Payable / Receivable Specialist',
     ['financial_analyst', 'accounts_payable']),
    (['credit analyst', 'credit officer', 'loan officer', 'credit adjudicator'],
     'Credit Analyst / Credit Adjudicator',
     ['credit_analyst', 'financial_analyst', 'underwriting_assistant']),
    (['risk officer', 'risk analyst', 'operational risk', 'risk management officer'],
     'Operational Risk Analyst',
     ['operational_risk_analyst', 'model_validation_analyst']),
    (['fraud officer', 'fraud analyst', 'fraud investigator', 'fraud'],
     'Fraud Analyst / Investigator',
     ['fraud_analyst', 'aml_analyst']),
    (['financial adviser', 'financial advisor', 'financial planner', 'wealth manager',
      'investment adviser', 'investment advisor', 'investment officer'],
     'Financial Advisor / Planner',
     ['financial_advisor', 'personal_banking_advisor']),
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
    (['systems analyst', 'business systems analyst', 'it business analyst', 'functional analyst',
      'requirements analyst', 'business process analyst'],
     'Business Analyst or Business Systems Analyst',
     ['business_analyst', 'business_systems_analyst']),
    (['information security officer', 'information security analyst', 'security analyst',
      'soc analyst', 'cyber security analyst', 'cybersecurity analyst', 'security engineer'],
     'Cybersecurity Analyst',
     ['cybersecurity_analyst']),
    (['project manager', 'programme manager'],
     'Project Manager',
     ['project_manager', 'project_coordinator']),
    (['policy officer', 'policy analyst', 'policy adviser', 'policy advisor'],
     'Policy Analyst',
     ['policy_analyst', 'program_officer']),
    (['programme officer', 'program officer', 'monitoring and evaluation officer', 'm e officer',
      'm and e officer', 'grants officer'],
     'Program Officer / Program Coordinator',
     ['program_officer', 'project_coordinator']),
    (['communications officer', 'corporate communications', 'public relations officer', 'pr officer',
      'media officer', 'communications manager'],
     'Communications Advisor',
     ['communications_advisor', 'content_strategist']),
    (['it officer', 'ict officer', 'it support officer', 'it support administrator',
      'systems administrator', 'computer operator'],
     'IT Support / Desktop Analyst',
     ['it_support']),
    (['project officer', 'project support officer', 'project assistant'],
     'Project Coordinator or Program Officer',
     ['project_coordinator', 'program_officer']),
    (['procurement officer', 'purchasing officer', 'store officer', 'storekeeper',
      'store keeper', 'procurement'],
     'Procurement / Contracting Officer or Supply Chain Coordinator',
     ['procurement_officer', 'supply_chain_coordinator']),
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
    (['data scientist', 'machine learning engineer', 'ml engineer'],
     'Data Scientist / Machine Learning Developer',
     ['data_scientist', 'mlops_specialist']),
    (['ai engineer', 'genai engineer', 'gen ai engineer', 'generative ai engineer', 'llm engineer',
      'ai developer', 'prompt engineer'],
     'AI / LLM Application Developer',
     ['ai_llm_developer', 'data_scientist']),
    (['mlops engineer', 'ml platform engineer', 'machine learning operations', 'mlops'],
     'MLOps / Machine Learning Platform Specialist',
     ['mlops_specialist', 'devops_cloud']),
    (['ai product manager', 'ai product owner'],
     'AI Product Manager',
     ['ai_product_manager', 'product_owner']),
    (['ai safety researcher', 'alignment researcher', 'ai safety', 'interpretability researcher'],
     'AI Safety / Alignment Researcher',
     ['ai_safety_researcher', 'ml_research_scientist']),
    (['red teamer', 'red team', 'ai evaluator', 'model evaluator', 'ai tester', 'llm evaluator'],
     'AI Evaluations & Red-Teaming Specialist',
     ['ai_evals_red_team']),
    (['trust and safety', 'trust safety', 'content moderator', 'content moderation', 'integrity analyst'],
     'Trust & Safety Specialist',
     ['trust_safety_specialist']),
    (['ai trainer', 'data annotator', 'annotation specialist', 'data labeler', 'data labeller', 'ai tutor'],
     'AI Trainer / AI Data Specialist',
     ['ai_trainer']),
    (['ai policy', 'technology policy', 'digital policy'],
     'AI Policy Analyst',
     ['ai_policy_analyst', 'policy_analyst']),
    (['machine learning researcher', 'ml researcher', 'research scientist', 'applied scientist'],
     'Machine Learning Research Scientist or Applied Scientist',
     ['ml_research_scientist', 'data_scientist']),
    (['ai governance', 'responsible ai', 'ai risk', 'ai ethics'],
     'AI Governance / Responsible AI Analyst',
     ['ai_governance_analyst', 'model_validation_analyst']),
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
    'internal audit': ['Audit support', 'Internal audit'],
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
    'pytorch': ['ML frameworks (scikit-learn or TensorFlow or PyTorch)', 'Deep learning (PyTorch)'],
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
    # Business analysis
    'requirements elicitation': ['Requirements gathering'],
    'business requirements': ['Requirements gathering'],
    'gathering requirements': ['Requirements gathering'],
    'gathered requirements': ['Requirements gathering'],
    'requirements analysis': ['Requirements gathering'],
    'requirements documentation': ['Requirements gathering', 'Process documentation'],
    'brd': ['Requirements gathering'],
    'brds': ['Requirements gathering'],
    'frd': ['Requirements gathering'],
    'functional specifications': ['Requirements gathering'],
    'use cases': ['Requirements gathering'],
    'process mapping': ['Business process mapping (BPMN or Visio)', 'Process documentation'],
    'process modelling': ['Business process mapping (BPMN or Visio)', 'Process documentation'],
    'process modeling': ['Business process mapping (BPMN or Visio)', 'Process documentation'],
    'workflow mapping': ['Business process mapping (BPMN or Visio)'],
    'bpmn': ['Business process mapping (BPMN or Visio)'],
    'visio': ['Business process mapping (BPMN or Visio)'],
    'uat': ['User acceptance testing (UAT)'],
    'user acceptance testing': ['User acceptance testing (UAT)'],
    'user stories': ['User story writing'],
    'scrum': ['Agile/Scrum'],
    'agile methodology': ['Agile/Scrum'],
    'solution architecture': ['Solution design'],
    # Project management
    'project planning': ['Project planning', 'Project scheduling'],
    'waterfall': ['Agile or Waterfall delivery'],
    'agile delivery': ['Agile or Waterfall delivery'],
    'risk management': ['Risk management', 'Risk tracking'],
    'budget management': ['Budget management', 'Budget tracking'],
    'ms project': ['Microsoft Project or Asana'],
    # Cybersecurity
    'siem': ['Security monitoring (SIEM)'],
    'splunk': ['Security monitoring (SIEM)'],
    'qradar': ['Security monitoring (SIEM)'],
    'microsoft sentinel': ['Security monitoring (SIEM)'],
    'incident handling': ['Incident response'],
    'vulnerability assessment': ['Vulnerability management'],
    'penetration testing': ['Vulnerability management'],
    'firewall': ['Network security'],
    'firewalls': ['Network security'],
    'access management': ['Identity and access management (IAM)'],
    # AI
    'llm': ['Large language models (LLMs)'],
    'llms': ['Large language models (LLMs)'],
    'large language model': ['Large language models (LLMs)'],
    'generative ai': ['Large language models (LLMs)', 'Generative AI tools (e.g. Microsoft Copilot, ChatGPT)'],
    'genai': ['Large language models (LLMs)'],
    'openai api': ['Large language models (LLMs)'],
    'rag': ['Retrieval-augmented generation (RAG)'],
    'retrieval augmented generation': ['Retrieval-augmented generation (RAG)'],
    'langchain': ['LangChain or LlamaIndex'],
    'llamaindex': ['LangChain or LlamaIndex'],
    'pinecone': ['Vector databases'],
    'faiss': ['Vector databases'],
    'chromadb': ['Vector databases'],
    'pgvector': ['Vector databases'],
    'prompt design': ['Prompt engineering'],
    'mlflow': ['MLflow or Kubeflow'],
    'kubeflow': ['MLflow or Kubeflow'],
    'sagemaker': ['Model deployment', 'Cloud platform (AWS/Azure/GCP)'],
    'vertex ai': ['Model deployment', 'Cloud platform (AWS/Azure/GCP)'],
    'model serving': ['Model deployment'],
    'machine learning': ['AI/ML fundamentals'],
    'artificial intelligence': ['AI/ML fundamentals'],
    'product strategy': ['Product roadmap'],
    'ai ethics': ['Responsible AI'],
    'ai governance': ['Responsible AI', 'AI risk assessment'],
    'model risk': ['Model risk management'],
    # AI safety and AI careers
    'deep learning': ['Deep learning (PyTorch)'],
    'red teaming': ['Testing methodology', 'Security testing'],
    'model evaluation': ['Testing methodology'],
    'llm evaluation': ['Testing methodology', 'Large language models (LLMs)'],
    'test cases': ['Testing methodology'],
    'software testing': ['Testing methodology', 'Quality assurance'],
    'quality control': ['Quality assurance'],
    'qa testing': ['Testing methodology', 'Quality assurance'],
    'annotation': ['Data labelling'],
    'data annotation': ['Data labelling'],
    'labelling': ['Data labelling'],
    'labeling': ['Data labelling'],
    'content moderation': ['Content moderation', 'Policy enforcement'],
    'policy enforcement': ['Policy enforcement'],
    'compliance monitoring': ['Policy enforcement'],
    'published papers': ['Research publications'],
    'publications': ['Research publications'],
    'research methodology': ['Research methods'],
    'academic research': ['Research methods'],
    'copilot': ['Generative AI tools (e.g. Microsoft Copilot, ChatGPT)'],
    'chatgpt': ['Generative AI tools (e.g. Microsoft Copilot, ChatGPT)'],
    'change management': ['Change management'],
    # Banking (branch, credit, fraud, risk)
    'retail banking': ['Banking products'],
    'teller operations': ['Cash handling'],
    'till management': ['Cash handling'],
    'mutual funds': ['Investment products'],
    'wealth management': ['Investment products', 'Financial planning'],
    'investment advisory': ['Investment products'],
    'credit appraisal': ['Credit analysis'],
    'loan appraisal': ['Credit analysis', 'Loan underwriting'],
    'credit evaluation': ['Credit analysis'],
    'loan processing': ['Loan underwriting'],
    'financial analysis': ['Financial statement analysis'],
    'fraud prevention': ['Fraud detection'],
    'fraud monitoring': ['Fraud detection'],
    'fraud investigation': ['Fraud detection', 'Investigation'],
    'rcsa': ['Risk and control self-assessment (RCSA)'],
    'operational risk': ['Operational risk management'],
    'controls testing': ['Control testing'],
    'audit report': ['Audit reporting'],
    # Public sector
    'memo writing': ['Briefing notes'],
    'briefing note': ['Briefing notes'],
    'policy formulation': ['Policy development'],
    'public consultation': ['Stakeholder consultation'],
    'community engagement': ['Stakeholder consultation'],
    'monitoring and evaluation': ['Program evaluation'],
    'programme management': ['Program delivery'],
    'program management': ['Program delivery'],
    'programme implementation': ['Program delivery'],
    'grant administration': ['Program delivery'],
    'tendering': ['RFP preparation and evaluation'],
    'tender evaluation': ['RFP preparation and evaluation'],
    'bid evaluation': ['RFP preparation and evaluation'],
    'rfp': ['RFP preparation and evaluation'],
    'rfq': ['RFP preparation and evaluation'],
    'contract administration': ['Contract management'],
    'public procurement': ['Procurement planning', 'Procurement policy and trade agreements'],
    'public relations': ['Media relations', 'Communications planning'],
    'press releases': ['Media relations', 'Writing and editing'],
    'copywriting': ['Writing and editing'],
    'proofreading': ['Writing and editing'],
    'french': ['French language'],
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
            if len(entry) > 3:
                note = entry[3]
            else:
                # "Compliance Officer" -> "Compliance Officer or AML Analyst" would repeat itself:
                # name only the other titles.
                others = [t for t in re.split(r',\s*|\s+or\s+', canadian)
                          if t.strip().lower() != original.lower()]
                if len(others) < len(re.split(r',\s*|\s+or\s+', canadian)) and others:
                    note = '"{original}" is used in Canada too. Also search for ' + ' or '.join(others) + '.'
                else:
                    note = '"{original}" is usually called {canadian} in Canada.'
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


def skills_in_text(text, with_positions=False):
    """Knowledge-base skills implied by foreign phrasing found in free text (e.g. a resume).

    With with_positions, returns (position of the phrase in the cleaned text, skill) pairs.
    """
    cleaned = _clean(text)
    found = {}
    for phrase, canonical in SKILL_EQUIVALENTS.items():
        m = re.search(r'(^| )' + re.escape(_clean(phrase)) + r'( |$)', cleaned)
        if m:
            for c in canonical:
                if c not in found or m.start() < found[c]:
                    found[c] = m.start()
    if with_positions:
        return [(pos, c) for c, pos in found.items()]
    return list(found)
