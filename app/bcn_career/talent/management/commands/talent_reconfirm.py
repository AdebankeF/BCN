from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db.models import F, Q
from django.utils import timezone

from talent.emails import send_reconfirm
from talent.models import Introduction, TalentProfile


class Command(BaseCommand):
    help = ('Email opted-in members not confirmed in 90 days (once per 90-day cycle), '
            'and close introduction requests nobody answered within 7 days.')

    def handle(self, *args, **opts):
        expired = Introduction.expire_pending()
        self.stdout.write(f'Expired {expired} unanswered introductions.')
        cutoff = timezone.now() - timedelta(days=90)
        stale = (
            TalentProfile.objects
            .filter(opted_in=True, last_confirmed_at__lt=cutoff)
            # Skip anyone already emailed since they last confirmed, so a daily run never repeats.
            .filter(Q(reconfirm_sent_at__isnull=True) | Q(reconfirm_sent_at__lt=F('last_confirmed_at')))
            .select_related('user')
        )
        sent = 0
        for p in stale:
            send_reconfirm(p)
            p.reconfirm_sent_at = timezone.now()
            p.save(update_fields=['reconfirm_sent_at'])
            sent += 1
        self.stdout.write(f'Sent {sent} reconfirm emails.')
