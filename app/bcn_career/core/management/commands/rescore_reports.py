from django.core.management.base import BaseCommand

from core.matching import MATCHER_VERSION
from core.models import GapReport
from core.reports import rescore


class Command(BaseCommand):
    help = ('Re-run every saved report made with an older matcher, stamp it with the '
            'current matcher version, and keep each old score so members see what moved.')

    def handle(self, *args, **opts):
        stale = GapReport.objects.exclude(matcher_version=MATCHER_VERSION).select_related(
            'skill_profile', 'user__profile')
        total = changed = 0
        for report in stale.iterator():
            total += 1
            changed += rescore(report)
        self.stdout.write(f'Re-scored {total} reports to matcher {MATCHER_VERSION}; '
                          f'{changed} had scores or matches change.')
