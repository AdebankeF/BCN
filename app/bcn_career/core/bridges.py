"""Work members can start now while they write the exams for a licensed role (Banks, 2026-10-22).

Licensed role id -> roles that need no licence (or only a short course). The match card shows
these under "Work while you qualify" whatever their score, and the report email lists them. Each licensed
role also gets a public page (core/work_while_you_qualify.py, free tools plan tool 3, Banks 2026-12-05).
"""

# Roles that need a certificate, but one you can get with a short course rather than exams over months.
# They count as start-now work, and don't need bridges of their own.
QUICK_ENTRY = {'early_childhood_educator', 'forklift_operator', 'security_guard'}

BRIDGES = {
    'physician': ['clinical_research_coordinator', 'drug_safety_associate', 'medical_office_assistant',
                  'personal_support_worker'],
    'pharmacist': ['pharmacy_assistant', 'drug_safety_associate', 'clinical_research_coordinator'],
    'pharmacy_technician': ['pharmacy_assistant', 'drug_safety_associate'],
    'registered_nurse': ['personal_support_worker', 'clinical_research_coordinator', 'medical_office_assistant'],
    'licensed_practical_nurse': ['personal_support_worker', 'medical_office_assistant'],
    'medical_laboratory_technologist': ['medical_lab_assistant', 'laboratory_technician',
                                        'clinical_research_coordinator'],
    'physiotherapist': ['rehab_assistant', 'personal_support_worker'],
    'paramedic': ['personal_support_worker', 'medical_office_assistant'],
    'social_worker': ['community_support_worker', 'settlement_worker', 'employment_counsellor'],
    'mental_health_counsellor': ['community_support_worker', 'settlement_worker'],
    'veterinary_technician': ['veterinary_assistant'],
    'teacher_educator': ['early_childhood_educator', 'training_coordinator', 'research_assistant'],
    'mechanical_engineer': ['project_coordinator', 'safety_coordinator', 'technical_writer'],
    'civil_engineer': ['project_coordinator', 'safety_coordinator', 'technical_writer'],
    'immigration_consultant': ['immigration_case_worker', 'settlement_worker', 'translator_interpreter'],
    'insurance_broker': ['client_services_officer', 'underwriting_assistant'],
    'mortgage_agent': ['personal_banking_advisor', 'credit_analyst'],
    'real_estate_agent': ['sales_representative', 'client_services_officer'],
}


def bridges_for(job_id):
    """[{'id', 'title', 'summary'}] for a licensed role, in the order above."""
    from .models import JobTitle
    from .role_summaries import info_for
    ids = BRIDGES.get(job_id, [])
    titles = dict(JobTitle.objects.filter(id__in=ids).values_list('id', 'title'))
    return [{'id': i, 'title': titles[i], 'summary': info_for(i)['summary']} for i in ids if i in titles]
