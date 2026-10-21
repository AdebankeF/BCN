"""What each role actually is, in plain words, for members who match a job they've never heard of.

One sentence (what the job does) plus up to three "typical day" points per role, keyed by JobTitle id.
seed_jobs copies these onto each JobTitle. Describe the work only: no salaries, no demand claims,
no figures (Banks, 2026-10-22).
"""

ROLE_INFO = {
    # Finance & banking
    'aml_analyst': (
        'Helps banks and payment companies spot and report money laundering and terrorist financing by '
        'reviewing customers and unusual transactions.',
        ['Review alerts on unusual transactions', 'Check customer identity and risk (KYC)',
         'Write up findings and file reports to FINTRAC, Canada\'s financial intelligence unit, when needed']),
    'financial_analyst': (
        'Prepares and explains the numbers behind a business: financial statements, budgets and forecasts, '
        'so managers can make decisions.',
        ['Prepare monthly reports and reconciliations', 'Explain why results differ from budget',
         'Build forecasts and models in Excel']),
    'business_analyst': (
        'Works out what a business needs from a process or system, writes it down clearly, and helps the '
        'project team deliver it.',
        ['Run workshops with staff to gather requirements', 'Map current and future processes',
         'Write user stories and test that the result works']),
    'compliance_officer': (
        'Makes sure a company follows the laws and regulations that apply to it, and fixes gaps before '
        'regulators find them.',
        ['Review policies against new rules', 'Monitor and test controls', 'Train staff and report issues to management']),
    'research_analyst': (
        'Researches companies, markets or economic trends and turns the findings into reports that guide '
        'investment or business decisions.',
        ['Gather and clean data from many sources', 'Analyse trends and build models', 'Write research notes and charts']),
    'quant_analyst': (
        'Uses maths, statistics and code to price financial products, measure risk or build trading and '
        'investment models.',
        ['Build and test pricing or risk models', 'Write code in Python or similar', 'Explain model results to traders or risk teams']),
    'quant_developer': (
        'Writes the fast, reliable software that runs a financial firm\'s pricing, risk and trading models.',
        ['Turn models into production code', 'Improve speed and reliability of trading systems', 'Work closely with quants and traders']),
    'model_validation_analyst': (
        'Independently checks a bank\'s financial and AI models to confirm they work as intended and meet '
        'regulatory rules.',
        ['Test model assumptions and data', 'Re-run and challenge model results', 'Write validation reports for risk committees']),
    'derivatives_structuring_analyst': (
        'Helps design and price financial products such as options, swaps and structured notes for clients '
        'and the bank\'s own trading.',
        ['Price and model derivative products', 'Prepare term sheets and client proposals', 'Work with sales, trading and legal teams']),
    'ai_governance_analyst': (
        'Makes sure a bank, insurer or government uses AI safely and legally, by assessing AI risks and '
        'setting the rules for how models are built and used.',
        ['Review new AI use cases for risk', 'Check models against rules such as OSFI E-23', 'Write policies and report to risk committees']),
    'personal_banking_advisor': (
        'Helps everyday customers at a bank branch with accounts, savings, credit and simple investments.',
        ['Meet customers in branch or by phone', 'Open accounts and recommend products', 'Follow up to build long-term relationships']),
    'financial_advisor': (
        'Helps individuals and families plan their money: saving, investing, retirement, insurance and tax.',
        ['Meet clients to understand their goals', 'Build and review financial plans', 'Recommend and explain investments']),
    'credit_analyst': (
        'Decides whether a person or business can be trusted with a loan, and on what terms.',
        ['Review financial statements and credit reports', 'Assess the risk of each application', 'Recommend approve, decline or conditions']),
    'fraud_analyst': (
        'Detects and investigates fraud, such as stolen cards, scams and fake accounts, to protect customers '
        'and the company.',
        ['Review suspicious activity alerts', 'Contact customers and investigate cases', 'Record findings and block fraud patterns']),
    'operational_risk_analyst': (
        'Finds and reduces the risks that come from a company\'s own processes, people, systems and suppliers.',
        ['Run risk and control assessments', 'Track incidents and losses', 'Report risks and fixes to management']),
    'internal_auditor': (
        'Independently checks that a company\'s controls, processes and records work as they should, and '
        'recommends improvements.',
        ['Plan and carry out audits', 'Test controls and review evidence', 'Write audit reports and follow up on fixes']),
    'client_services_officer': (
        'Looks after customers\' day-to-day requests at a bank or financial company, by phone, email or in person.',
        ['Answer client questions and process requests', 'Fix account problems', 'Pass complex cases to specialists']),

    # Insurance & accounting
    'accounts_payable': (
        'Makes sure a company pays its bills and collects what it is owed, accurately and on time.',
        ['Process supplier invoices or customer payments', 'Match payments to records', 'Chase overdue amounts and fix errors']),
    'payroll_specialist': (
        'Makes sure employees are paid correctly and on time, with the right taxes and deductions.',
        ['Run payroll each pay period', 'Handle CPP, EI and tax deductions', 'Answer employee pay questions']),
    'underwriting_assistant': (
        'Supports insurance underwriters who decide what to insure and at what price.',
        ['Gather and check application details', 'Prepare files for underwriters', 'Update policies and answer broker questions']),
    'claims_adjuster': (
        'Investigates insurance claims, such as car accidents or home damage, and decides how much the '
        'insurer should pay.',
        ['Review claim details and evidence', 'Talk to customers, witnesses and repair shops', 'Agree a settlement and close the file']),

    # Technology
    'data_analyst': (
        'Turns raw data into answers: finds trends, builds reports and dashboards, and explains what the '
        'numbers mean.',
        ['Pull and clean data with SQL or Excel', 'Build dashboards in Power BI or Tableau', 'Present findings to managers']),
    'software_developer': (
        'Designs, writes and maintains the code behind apps, websites and business systems.',
        ['Write and review code', 'Fix bugs and add features', 'Work with a team in short sprints']),
    'it_support': (
        'Keeps staff computers, accounts and software working, and helps people when something goes wrong.',
        ['Answer help desk tickets', 'Set up laptops, accounts and access', 'Troubleshoot hardware and software problems']),
    'quality_analyst': (
        'Tests software before it reaches users, to catch bugs and make sure it works as intended.',
        ['Write and run test cases', 'Log and track bugs', 'Automate tests where possible']),
    'full_stack_developer': (
        'Builds both the parts of a website or web app users see and the systems behind it.',
        ['Build pages and features', 'Connect apps to databases and APIs', 'Fix bugs and deploy updates']),
    'mobile_developer': (
        'Builds and maintains apps for iPhone and Android phones.',
        ['Build app screens and features', 'Test on different devices', 'Release updates to the app stores']),
    'devops_cloud': (
        'Builds and runs the cloud systems and automation that let software teams release safely and often.',
        ['Manage cloud servers on AWS, Azure or GCP', 'Automate builds and deployments', 'Monitor systems and fix outages']),
    'data_engineer': (
        'Builds the pipelines that collect, clean and move data so analysts and data scientists can use it.',
        ['Build and schedule data pipelines', 'Design databases and data warehouses', 'Fix data quality problems']),
    'data_scientist': (
        'Uses statistics and machine learning to make predictions and find patterns that help a business decide.',
        ['Explore and prepare data', 'Build and test predictive models', 'Explain results to non-technical teams']),
    'cybersecurity_analyst': (
        'Protects a company\'s systems and data from hackers by watching for threats and responding to attacks.',
        ['Monitor security alerts', 'Investigate and respond to incidents', 'Check systems for weaknesses']),
    'business_systems_analyst': (
        'Connects business needs with technology, by working out how systems should change and making sure '
        'they do.',
        ['Gather requirements from users', 'Write specifications for developers', 'Test and support system changes']),

    # AI & machine learning
    'ai_llm_developer': (
        'Builds apps and tools that use AI language models, such as chat assistants, search over company '
        'documents and automated writing tools.',
        ['Connect apps to AI models through APIs', 'Build search over company documents (RAG)', 'Test AI answers for accuracy and safety']),
    'mlops_specialist': (
        'Puts machine learning models into real use and keeps them running reliably.',
        ['Deploy models to the cloud', 'Automate training and release pipelines', 'Monitor models for errors and drift']),
    'ai_product_manager': (
        'Decides what an AI product should do and leads the team that builds it, balancing user needs, '
        'business goals and AI risks.',
        ['Talk to users and set priorities', 'Write product plans and success measures', 'Work with engineers, designers and risk teams']),
    'ai_safety_researcher': (
        'Researches how to make advanced AI systems safe, honest and under human control.',
        ['Run experiments on AI models', 'Study how models work inside (interpretability)', 'Write up and share research findings']),
    'ai_evals_red_team': (
        'Tests AI systems to find where they fail or could be misused, before the public uses them.',
        ['Design tests for AI behaviour', 'Try to make models break their rules (red-teaming)', 'Report risks and help fix them']),
    'ai_policy_analyst': (
        'Researches the risks and benefits of AI and advises governments or organisations on rules and policies '
        'to manage them.',
        ['Research AI laws and risks', 'Write briefing notes and policy options', 'Consult experts and stakeholders']),
    'trust_safety_specialist': (
        'Protects the users of apps and online platforms from fraud, scams and harmful content by investigating '
        'cases and enforcing the platform\'s rules.',
        ['Review reported accounts and content', 'Investigate abuse, fraud and scam patterns', 'Apply and improve platform policies']),
    'ai_trainer': (
        'Teaches AI systems by writing, checking and correcting their answers, often using your own professional '
        'knowledge.',
        ['Write example questions and ideal answers', 'Rate and correct AI responses', 'Flag errors and unsafe answers']),
    'ai_adoption_lead': (
        'Helps an organisation start using AI tools well, by training staff, redesigning work and managing the change.',
        ['Train teams on tools like Copilot or ChatGPT', 'Find tasks AI can speed up', 'Track results and set safe-use guidelines']),
    'ml_research_scientist': (
        'Invents and tests new machine learning methods, and publishes or applies what works.',
        ['Design and run ML experiments', 'Read and write research papers', 'Turn research into working prototypes']),

    # Customer success, UX, product, marketing
    'customer_success_manager': (
        'Makes sure business customers get value from a product so they stay and grow, often at software companies.',
        ['Onboard and train new clients', 'Check in on account health', 'Solve problems and spot chances to grow']),
    'client_relations': (
        'Builds and keeps strong relationships with a company\'s key clients and makes sure their needs are met.',
        ['Meet and call clients regularly', 'Handle concerns and escalations', 'Find ways to grow the relationship']),
    'account_manager': (
        'Manages a set of client accounts, keeping clients happy and growing what they buy.',
        ['Meet clients and review their needs', 'Prepare proposals and renewals', 'Work with internal teams to deliver']),
    'ux_designer': (
        'Designs how apps and websites work and feel, based on research with real users.',
        ['Interview and test with users', 'Sketch wireframes and prototypes in Figma', 'Work with developers to build the design']),
    'product_owner': (
        'Decides what a software team builds next and makes sure each feature meets the business need.',
        ['Prioritise the team\'s backlog', 'Write and clarify user stories', 'Accept finished work and gather feedback']),
    'product_marketing_manager': (
        'Explains a product to the market: who it\'s for, why it matters and how to sell it.',
        ['Research customers and competitors', 'Write product messaging and launch plans', 'Equip sales teams with materials']),
    'digital_marketing': (
        'Promotes a business online through ads, search, email and social media, and measures what works.',
        ['Run Google and Meta ad campaigns', 'Improve search rankings (SEO)', 'Track results in analytics']),
    'content_strategist': (
        'Plans and creates the content, such as articles, web pages and emails, that helps an organisation reach '
        'its audience.',
        ['Plan content calendars', 'Write and edit content', 'Measure what content performs best']),
    'social_media_manager': (
        'Runs an organisation\'s social media accounts, growing its audience and engagement.',
        ['Plan and post content', 'Reply to comments and messages', 'Track growth and engagement']),
    'communications_advisor': (
        'Plans and writes how an organisation communicates with the public, media and staff.',
        ['Write news releases, web content and speeches', 'Handle media questions', 'Plan communications for projects and issues']),

    # HR, education, admin
    'hr_generalist': (
        'Handles a wide range of people matters at a company: hiring, onboarding, policies, employee relations '
        'and benefits.',
        ['Support hiring and onboarding', 'Advise managers on employee issues', 'Keep HR records and policies up to date']),
    'training_coordinator': (
        'Organises training programs so employees learn the skills they need.',
        ['Schedule courses and trainers', 'Track attendance and completion', 'Gather feedback and update materials']),
    'teacher_educator': (
        'Teaches students in schools or colleges, following the provincial curriculum.',
        ['Plan and deliver lessons', 'Assess student work', 'Meet parents and support each learner']),
    'research_assistant': (
        'Supports researchers at universities, hospitals or institutes with data collection, analysis and reports.',
        ['Collect and organise research data', 'Run basic analysis', 'Help prepare reports and papers']),
    'office_manager': (
        'Keeps an office running smoothly: administration, suppliers, schedules and support for staff.',
        ['Manage supplies, vendors and budgets', 'Coordinate schedules and meetings', 'Support staff and new hires']),
    'executive_assistant': (
        'Supports a senior leader by managing their time, communications and priorities.',
        ['Manage calendars and travel', 'Prepare documents and briefings', 'Handle emails and follow-ups']),
    'data_entry_clerk': (
        'Enters, checks and organises information in a company\'s systems and supports daily office tasks.',
        ['Enter and update records', 'Check data for errors', 'Handle filing, emails and phones']),
    'grant_writer': (
        'Writes funding applications and proposals that help organisations win grants and contracts.',
        ['Research funding opportunities', 'Write and edit proposals', 'Track deadlines and report to funders']),

    # Legal
    'legal_assistant': (
        'Supports lawyers by preparing documents, organising files and handling client communication.',
        ['Prepare and format legal documents', 'Organise case files and deadlines', 'Communicate with clients and courts']),
    'paralegal': (
        'Does legal work under a lawyer\'s supervision, and in Ontario can be licensed to represent clients in '
        'some matters.',
        ['Research law and draft documents', 'Prepare court and tribunal filings', 'Interview clients and manage files']),
    'immigration_consultant': (
        'Advises and represents people applying to immigrate, study or work in Canada, and must be licensed by '
        'the College of Immigration and Citizenship Consultants (CICC) to do so.',
        ['Assess clients\' immigration options', 'Prepare and submit applications', 'Answer government requests on files']),

    # Projects, operations, supply chain
    'project_coordinator': (
        'Keeps projects organised and on schedule by tracking tasks, meetings and documents for the project manager.',
        ['Update project plans and trackers', 'Book meetings and take notes', 'Follow up on tasks and risks']),
    'project_manager': (
        'Leads projects from start to finish, making sure they are delivered on time, on budget and to the right '
        'standard.',
        ['Plan scope, schedule and budget', 'Lead the team and remove blockers', 'Report progress and manage risks']),
    'operations_analyst': (
        'Studies how a business runs day to day and finds ways to make it faster, cheaper or better.',
        ['Analyse operational data', 'Map and improve processes', 'Report results to managers']),
    'supply_chain_coordinator': (
        'Makes sure materials and products are ordered, moved and delivered on time.',
        ['Place and track orders', 'Work with suppliers and carriers', 'Keep inventory records accurate']),
    'logistics_coordinator': (
        'Plans and tracks how goods are shipped and delivered.',
        ['Book shipments and carriers', 'Track deliveries and fix delays', 'Prepare shipping documents']),
    'procurement_officer': (
        'Buys the goods and services an organisation needs, following fair and open purchasing rules.',
        ['Prepare tenders and requests for proposal', 'Evaluate bids and negotiate contracts', 'Manage supplier relationships']),
    'safety_coordinator': (
        'Helps keep a workplace safe by running safety programs, inspections and training.',
        ['Inspect sites and fix hazards', 'Investigate incidents', 'Run safety training and keep records']),

    # Engineering
    'mechanical_civil_engineer': (
        'Designs and oversees buildings, roads, machines or systems, and must hold a provincial licence (P.Eng.) '
        'to practise as an engineer in Canada.',
        ['Design and check plans', 'Visit sites and solve technical problems', 'Make sure work meets codes and standards']),

    # Government & public sector
    'policy_analyst': (
        'Researches issues and advises government decision-makers on options, risks and impacts.',
        ['Research and analyse issues', 'Write briefing notes and recommendations', 'Consult stakeholders']),
    'program_officer': (
        'Runs a government or non-profit program day to day, from applications and funding to reporting on results.',
        ['Review applications and eligibility', 'Manage funding agreements', 'Track and report program results']),
}


def info_for(job_id):
    """{'summary', 'day_to_day'} for a role: the database copy (editable in admin) first,
    then this file, so saved reports show summaries without being re-scored."""
    from .models import JobTitle
    row = JobTitle.objects.filter(id=job_id).values('summary', 'day_to_day').first() or {}
    summary, day = ROLE_INFO.get(job_id, ('', []))
    # field by field, so an admin edit to one field never blanks the other
    return {'summary': row.get('summary') or summary, 'day_to_day': row.get('day_to_day') or day}
