"""Good first roles for people with no work experience yet: students, new graduates and
newcomers whose only credential is a degree (Banks, 2026-10-22).

These roles need no licence and are commonly open to people starting out. Results show them
first, under "Good first roles", when a member says they have no work experience yet.
"""
from .models import JobTitle
from .role_summaries import info_for

FIRST_JOB_IDS = [
    'receptionist', 'retail_sales_associate', 'hotel_front_desk_agent', 'data_entry_clerk',
    'client_services_officer', 'medical_office_assistant', 'pharmacy_assistant', 'rehab_assistant',
    'veterinary_assistant', 'research_assistant', 'ai_trainer', 'accounts_payable',
    'underwriting_assistant', 'warehouse_associate', 'machine_operator', 'dispatcher',
]

MAX_SHOWN = 6


def is_new_to_work(skill_profile):
    return skill_profile is not None and skill_profile.years_experience == 0


def first_job_cards(results, sectors):
    """Up to MAX_SHOWN first roles: the member's chosen sectors first, then the best scores."""
    scores = {r['job_id']: r.get('score') for r in results}
    sectors = set(sectors or [])
    jobs = list(JobTitle.objects.filter(id__in=FIRST_JOB_IDS))
    jobs.sort(key=lambda j: (j.sector not in sectors, -(scores.get(j.id) or 0),
                             FIRST_JOB_IDS.index(j.id)))
    return [{
        'job_id': j.id,
        'title': j.title,
        'sector': j.get_sector_display(),
        'summary': info_for(j.id)['summary'],
        'score': scores.get(j.id),
    } for j in jobs[:MAX_SHOWN]]
