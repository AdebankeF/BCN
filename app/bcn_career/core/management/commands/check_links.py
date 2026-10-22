import sys

from django.core.management.base import BaseCommand

from core.link_check import BLOCKED, DEAD, MOVED, OK, check_all


class Command(BaseCommand):
    help = 'Checks every outside link on the public pages (employer careers pages, job boards, sources).'

    def handle(self, *args, **opts):
        results = check_all()
        for where, name, url, result, detail in results:
            if result != OK:
                self.stdout.write(f'{result:<8}{where}: {name}  {url}  ({detail})')
        counts = {r: sum(1 for x in results if x[3] == r) for r in (OK, DEAD, MOVED, BLOCKED)}
        self.stdout.write(f"\n{counts[OK]} working, {counts[DEAD]} dead, {counts[MOVED]} moved, "
                          f"{counts[BLOCKED]} blocked (open those in a browser).")
        if counts[DEAD] or counts[MOVED]:
            sys.exit(1)
