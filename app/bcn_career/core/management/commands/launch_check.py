import sys

from django.core.management.base import BaseCommand

from core.launch import run_checks


class Command(BaseCommand):
    help = 'Pre-launch evidence: settings, admin passwords, migrations, old share links, resumes, profile links.'

    def handle(self, *args, **opts):
        checks = run_checks()
        for ok, name, evidence in checks:
            self.stdout.write(f"{'PASS' if ok else 'FAIL'}  {name}  ({evidence})")
        failed = sum(1 for ok, _, _ in checks if not ok)
        self.stdout.write(f'\n{len(checks) - failed} passed, {failed} failed.')
        if failed:
            sys.exit(1)
