from django import template

from core.models import SECTOR_CHOICES

register = template.Library()
SECTOR_LABELS = dict(SECTOR_CHOICES)


@register.filter
def sector_label(code):
    """'insurance_accounting' -> 'Insurance & Accounting' (saved reports store the code)."""
    return SECTOR_LABELS.get(code, code)


@register.filter
def role_info(job_id):
    """What a role is, for the match card: {'summary', 'day_to_day'}."""
    from core.role_summaries import info_for
    return info_for(job_id)
