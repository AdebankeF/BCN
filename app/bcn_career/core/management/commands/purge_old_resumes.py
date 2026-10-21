from django.conf import settings
from django.core.management.base import BaseCommand

from core.accounts import purge_old_resumes


class Command(BaseCommand):
    help = 'Delete resume files of members inactive for RESUME_RETENTION_DAYS (run daily).'

    def handle(self, *args, **opts):
        n = purge_old_resumes()
        self.stdout.write(f'Deleted {n} resumes of members inactive for '
                          f'{settings.RESUME_RETENTION_DAYS} days.')
