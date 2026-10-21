"""Member data deletion and resume retention (Banks, 2026-10-21)."""
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone


def _delete_resume_file(sp):
    if sp.resume_file:
        sp.resume_file.delete(save=False)  # removes the file from disk


@transaction.atomic
def delete_member(user):
    """Delete a member and everything that identifies them.

    Payment records stay for tax law but lose the link to the person (user set to
    null). Everything else (profile, skills, resumes on disk, reports, share links,
    Talent Pool consent and introductions, connections, newsletter consent,
    outcomes, email-failure log rows) is deleted.
    """
    from .models import KitFailure, SkillProfile, Transaction
    for sp in SkillProfile.objects.filter(user=user):
        _delete_resume_file(sp)
    KitFailure.objects.filter(user=user).delete()
    if user.email:
        KitFailure.objects.filter(email__iexact=user.email).delete()
    Transaction.objects.filter(user=user).update(user=None)
    user.delete()  # cascades to every other table


def last_activity(user):
    from .models import GapReport, SkillProfile
    times = [user.last_login, user.date_joined]
    sp = SkillProfile.objects.filter(user=user).order_by('-created_at').first()
    gr = GapReport.objects.filter(user=user).order_by('-created_at').first()
    times += [sp and sp.created_at, gr and gr.created_at]
    return max(t for t in times if t)


def purge_old_resumes(now=None):
    """Delete resume files of members inactive for RESUME_RETENTION_DAYS. Skills stay.
    Returns how many files were deleted."""
    from .models import SkillProfile
    cutoff = (now or timezone.now()) - timedelta(days=settings.RESUME_RETENTION_DAYS)
    deleted = 0
    for sp in (SkillProfile.objects.exclude(resume_file='').exclude(resume_file=None)
               .select_related('user')):
        if last_activity(sp.user) < cutoff:
            _delete_resume_file(sp)
            sp.resume_file = None
            sp.save(update_fields=['resume_file'])
            deleted += 1
    return deleted
