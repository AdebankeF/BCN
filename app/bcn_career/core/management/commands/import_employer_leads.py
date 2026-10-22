"""Import website-checked outreach leads into the employer "to check" queue.

Reads outreach/alberta_leads.csv and creates VerifiedEmployer rows with status
"pending" (Not checked yet) for the leads whose website check passed, pre-filled
with the company website and email domain taken from the lead's public company
email. Nothing is ever imported as verified — Banks still confirms each one.

Skipped, always:
- leads marked SUSPECT (status or notes),
- Western Financial Group in any form (Banks works there — never contact),
- leads whose website check did not pass (no real website was confirmed).

Safe to run twice: employers are matched by normalized company name, existing
rows keep their status, and pre-filled fields are only filled where blank.
"""
import csv
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from core.jobbank import normalize_company
from core.models import FREE_MAIL_DOMAINS, VerifiedEmployer, clean_domain

DEFAULT_PATH = Path(settings.BASE_DIR).parent.parent / 'outreach' / 'alberta_leads.csv'
WESTERN_DOMAINS = ('westernfg.ca', 'westernfinancialgroup.ca')
IMPORT_MARKER = 'Imported from the outreach lead check'


def website_check_passed(status, notes):
    """True when the lead's website check passed: the status calls the company
    REAL and the status or notes show a real website was seen — "website
    verified" / "website loads", or a WEBSITE CHECK note that names the site.
    Anything that says there is no website is out, however real the company is."""
    status = (status or '').strip()
    if not status.upper().startswith('REAL'):
        return False
    text = f'{status}\n{notes or ''}'.lower()
    if 'no website' in text or 'no company website' in text:
        return False
    if 'website verified' in text or 'website loads' in text:
        return True
    return ('website check' in text
            and re.search(r'[a-z0-9-]+\.(ca|com|org|net)\b', text) is not None)


def lead_email_domain(public_email):
    """The company email domain from a lead's public email, else ''.
    Free mail (Gmail, Yahoo and the rest of FREE_MAIL_DOMAINS) never counts."""
    email = (public_email or '').strip()
    if '@' not in email:
        return ''
    domain = clean_domain(email)
    if not domain or domain in FREE_MAIL_DOMAINS:
        return ''
    if any(domain.endswith('.' + listed) for listed in FREE_MAIL_DOMAINS):
        return ''
    return domain


def is_western_financial(company, row):
    """Western Financial Group in any form (Banks works there — never contact)."""
    if 'western financial' in (company or '').lower():
        return True
    row_text = ' '.join(str(v or '') for v in row.values()).lower()
    return any(domain in row_text for domain in WESTERN_DOMAINS)


class Command(BaseCommand):
    help = ('Imports website-checked leads from outreach/alberta_leads.csv as '
            '"Not checked yet" employers, pre-filled for Banks to confirm. '
            'Never imports anything as verified.')

    def add_arguments(self, parser):
        parser.add_argument('path', nargs='?', default=str(DEFAULT_PATH),
                            help='Leads CSV to read (default: outreach/alberta_leads.csv)')

    def handle(self, *args, **opts):
        path = Path(opts['path'])
        if not path.exists():
            raise CommandError(f'Leads file not found: {path}')
        today = timezone.localdate()
        known = {normalize_company(e.name): e for e in VerifiedEmployer.objects.all()}
        counts = {'created': 0, 'updated': 0, 'already_listed': 0,
                  'suspect': 0, 'western': 0, 'not_checked': 0, 'no_company': 0}

        with path.open(newline='', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                company = (row.get('company') or '').strip()
                if not company:
                    counts['no_company'] += 1
                    continue
                status = (row.get('status') or '').strip()
                notes = row.get('notes') or ''
                if 'SUSPECT' in f'{status}\n{notes}'.upper():
                    counts['suspect'] += 1
                    continue
                if is_western_financial(company, row):
                    counts['western'] += 1
                    continue
                if not website_check_passed(status, notes):
                    counts['not_checked'] += 1
                    continue

                domain = lead_email_domain(row.get('public_email'))
                website = f'https://{domain}' if domain else ''
                source_link = (row.get('source_link') or '').strip()
                email_source = (row.get('email_source') or '').strip()
                note = (f'{IMPORT_MARKER} (outreach/alberta_leads.csv) on {today.isoformat()}: '
                        f'status was "{status}".'
                        + (f' Lead source: {source_link}.' if source_link else '')
                        + (f' Email source: {email_source}.' if email_source else '')
                        + ' Pre-filled from the lead, not verified — confirm before verifying.')

                key = normalize_company(company)
                employer = known.get(key)
                if employer is None:
                    employer = VerifiedEmployer.objects.create(
                        name=company, website=website, email_domain=domain,
                        status='pending', notes=note)
                    known[key] = employer
                    counts['created'] += 1
                elif employer.status != 'pending':
                    # Verified or suspect already — the import never touches it.
                    counts['already_listed'] += 1
                else:
                    changed = []
                    if not employer.website and website:
                        employer.website = website
                        changed.append('website')
                    if not employer.email_domain and domain:
                        employer.email_domain = domain
                        changed.append('email_domain')
                    if IMPORT_MARKER not in employer.notes:
                        employer.notes = (f'{employer.notes}\n{note}' if employer.notes else note)
                        changed.append('notes')
                    if changed:
                        employer.save(update_fields=changed)
                        counts['updated'] += 1
                    else:
                        counts['already_listed'] += 1

        self.stdout.write(
            f"Imported the website-checked leads from {path.name}: "
            f"{counts['created']} new 'Not checked yet' employers, "
            f"{counts['updated']} updated, {counts['already_listed']} already listed. "
            f"Skipped: {counts['suspect']} SUSPECT, {counts['western']} Western Financial Group, "
            f"{counts['not_checked']} without a passed website check, "
            f"{counts['no_company']} with no company name.")
