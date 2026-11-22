from django.core.management.base import BaseCommand

from directory.importer import DATA_FILE, import_list, load


class Command(BaseCommand):
    help = "Load BCN's employer list into Hiring across Canada. Safe to run on every deploy."

    def add_arguments(self, parser):
        parser.add_argument('path', nargs='?', default=str(DATA_FILE))

    def handle(self, *args, path, **options):
        counts = import_list(load(path))
        self.stdout.write(self.style.SUCCESS(
            'Hiring across Canada: {added} added, {updated} updated, {dropped} dropped, {skipped} skipped'.format(**counts)))
