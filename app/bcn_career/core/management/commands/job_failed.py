import sys

from django.conf import settings
from django.core.mail import mail_admins
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Email ERROR_ALERT_EMAIL that a nightly job failed (called by deploy/run_job.sh; output on stdin).'

    def add_arguments(self, parser):
        parser.add_argument('job')
        parser.add_argument('status')

    def handle(self, job, status, **opts):
        output = '' if sys.stdin.isatty() else sys.stdin.read()[-4000:]
        if not settings.ADMINS:
            self.stdout.write('ERROR_ALERT_EMAIL is empty; no email sent.')
            return
        mail_admins(f'nightly job "{job}" failed',
                    f'The "{job}" job stopped with exit code {status}.\n\n'
                    f'Last lines of its output:\n\n{output or "(none)"}\n\n'
                    f'Full output on the server: journalctl -t bcn-{job}',
                    fail_silently=False)
        self.stdout.write(f'Alert sent for "{job}".')
