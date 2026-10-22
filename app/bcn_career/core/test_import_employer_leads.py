import csv
import io
import tempfile
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase

from .models import VerifiedEmployer

HEADER = ['company', 'town', 'role_posted', 'template', 'posted', 'public_email',
          'email_source', 'source_link', 'status', 'date_contacted', 'follow_up_1',
          'follow_up_2', 'reply', 'unsubscribed', 'notes']

VERIFIED = 'REAL (website verified 2026-10-07)'
CHAMBER = 'REAL (chamber member + website loads, checked 2026-10-07)'


def lead(company, email='', status=VERIFIED, notes='WEBSITE CHECK 2026-10-07: real company site'):
    row = dict.fromkeys(HEADER, '')
    row.update(company=company, public_email=email, status=status, notes=notes,
               source_link='https://www.jobbank.gc.ca/jobposting/1')
    return row


def run_import(rows):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'leads.csv'
        with path.open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=HEADER)
            w.writeheader()
            w.writerows(rows)
        out = io.StringIO()
        call_command('import_employer_leads', str(path), stdout=out)
        return out.getvalue()


class ImportEmployerLeadsTests(TestCase):
    def test_website_checked_lead_becomes_pending_prefilled(self):
        out = run_import([lead('Acme Bookkeeping', 'info@acmebookkeeping.ca')])
        self.assertIn('1 new', out)
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.status, 'pending')
        self.assertIsNone(e.verified_at)
        self.assertEqual(e.email_domain, 'acmebookkeeping.ca')
        self.assertEqual(e.website, 'https://acmebookkeeping.ca')
        self.assertIn('Imported from the outreach lead check', e.notes)
        self.assertEqual(e.times_seen, 0)

    def test_chamber_loads_status_counts_as_checked(self):
        run_import([lead('Chamber Co', 'hello@chamberco.ca', status=CHAMBER)])
        self.assertTrue(VerifiedEmployer.objects.filter(name='Chamber Co').exists())

    def test_suspect_partly_and_no_website_are_skipped(self):
        run_import([
            lead('Suspect Co', status='SUSPECT - do not contact'),
            lead('Partly Co', status='PARTLY VERIFIED (no website found 2026-10-07)'),
            lead('No Site Co', status='REAL company (verified 2026-10-07) but no website',
                 notes='WEBSITE CHECK 2026-10-07: No company website or public email found.'),
            lead('Unclear Co', status='UNCLEAR - website is an empty shell (2026-10-07)'),
        ])
        self.assertEqual(VerifiedEmployer.objects.count(), 0)

    def test_western_financial_group_skipped_in_every_form(self):
        run_import([
            lead('Western Financial Group', 'info@westernfinancialgroup.ca'),
            lead('Prairie Benefits Group', 'contact@westernfg.ca'),
            lead("Keddie's Tack & Western Wear", 'info@keddies.ca', status=CHAMBER),
        ])
        names = list(VerifiedEmployer.objects.values_list('name', flat=True))
        self.assertEqual(names, ["Keddie's Tack & Western Wear"])

    def test_free_mail_never_becomes_the_domain(self):
        run_import([lead('Gmail Owner Co', 'owner@gmail.com')])
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.email_domain, '')
        self.assertEqual(e.website, '')

    def test_no_public_email_still_imports(self):
        run_import([lead("Domino's Pizza", 'TO FIND',
                         status='REAL (chain store verified 2026-10-07)',
                         notes='WEBSITE CHECK 2026-10-07: real store (directory listing; dominos.ca chain)')])
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.status, 'pending')
        self.assertEqual(e.email_domain, '')

    def test_run_twice_is_idempotent(self):
        rows = [lead('Acme Bookkeeping', 'info@acmebookkeeping.ca')]
        run_import(rows)
        out = run_import(rows)
        self.assertIn('0 new', out)
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.notes.count('Imported from the outreach lead check'), 1)

    def test_existing_verified_employer_is_untouched(self):
        e = VerifiedEmployer(name='Acme Bookkeeping', website='https://acmebookkeeping.ca',
                             email_domain='acmebookkeeping.ca', status='verified',
                             notes='Checked by hand')
        e.full_clean()
        e.save()
        run_import([lead('Acme Bookkeeping', 'info@acmebookkeeping.ca')])
        e.refresh_from_db()
        self.assertEqual(e.status, 'verified')
        self.assertEqual(e.notes, 'Checked by hand')

    def test_blanks_filled_on_existing_pending(self):
        VerifiedEmployer.objects.create(name='Chamber Co', website='', status='pending')
        run_import([lead('Chamber Co', 'hello@chamberco.ca', status=CHAMBER)])
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.status, 'pending')
        self.assertEqual(e.website, 'https://chamberco.ca')
        self.assertEqual(e.email_domain, 'chamberco.ca')
        self.assertIn('Imported from the outreach lead check', e.notes)
