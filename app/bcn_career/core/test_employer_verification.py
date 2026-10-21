from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase

from .jobbank import verified_only
from .models import VERIFICATION_VALID_DAYS, VerifiedEmployer, clean_domain, email_domain_problem

JOB = {'title': 'Bookkeeper', 'company': 'Acme Ltd', 'job_number': '1', 'url': 'https://jb/1'}
TODAY = date(2026, 10, 21)


def make(**kw):
    fields = dict(name='Acme', website='https://www.acme.ca', email_domain='acme.ca',
                  status='verified', notes='info@acme.ca on acme.ca/contact; Red Deer Chamber member')
    fields.update(kw)
    e = VerifiedEmployer(**fields)
    e.full_clean()
    e.save()
    return e


class EmailDomainTests(TestCase):
    def test_clean_domain(self):
        for value in ['info@Acme.ca', '@acme.ca', 'https://www.acme.ca/jobs', ' acme.ca. ']:
            self.assertEqual(clean_domain(value), 'acme.ca')

    def test_domain_must_match_website(self):
        self.assertIsNone(email_domain_problem('https://www.acme.ca', 'acme.ca'))
        self.assertIsNone(email_domain_problem('https://acme.ca', 'hr.acme.ca'))
        self.assertIn('does not match', email_domain_problem('https://acme.ca', 'acme-jobs.ca'))
        self.assertIn('does not match', email_domain_problem('https://acme.ca', 'notacme.ca'))

    def test_free_mail_and_listing_sites_refused(self):
        self.assertIn('free-mail', email_domain_problem('https://acme.ca', 'gmail.com'))
        self.assertIn('free-mail', email_domain_problem('https://acme.ca', 'shaw.ca'))
        self.assertIn('own site', email_domain_problem('https://facebook.com/acme', 'facebook.com'))
        self.assertIn('own site', email_domain_problem('https://acme.wixsite.com', 'acme.wixsite.com'))

    def test_verified_needs_confirmed_domain(self):
        with self.assertRaises(ValidationError) as cm:
            make(email_domain='')
        self.assertIn('email_domain', cm.exception.message_dict)
        with self.assertRaises(ValidationError):
            make(email_domain='acme@gmail.com')
        e = make(email_domain='Info@ACME.ca')
        self.assertEqual(e.email_domain, 'acme.ca')

    def test_pending_needs_no_domain(self):
        make(status='pending', email_domain='', notes='')


class ExpiryTests(TestCase):
    def test_shown_until_six_months_then_hidden(self):
        e = make()
        e.verified_at = TODAY
        e.save()
        last_day = TODAY + timedelta(days=VERIFICATION_VALID_DAYS - 1)
        self.assertEqual(len(verified_only([JOB], today=last_day)), 1)
        self.assertEqual(verified_only([JOB], today=last_day + timedelta(days=1)), [])
        self.assertEqual(e.verification_expires, last_day + timedelta(days=1))

    def test_bulk_updates_that_skip_clean_still_hide(self):
        make()
        VerifiedEmployer.objects.update(email_domain='gmail.com')
        self.assertEqual(verified_only([JOB]), [])
        VerifiedEmployer.objects.update(email_domain='')
        self.assertEqual(verified_only([JOB]), [])

    def test_name_alone_never_enough(self):
        # An employer verified before email domains were required stays hidden
        make()
        VerifiedEmployer.objects.update(email_domain='')
        self.assertFalse(VerifiedEmployer.objects.get().is_currently_verified())


class RecheckActionTests(TestCase):
    def setUp(self):
        staff = User.objects.create_superuser('admin@x.ca', 'admin@x.ca', 'longpass123')
        self.client.force_login(staff)

    def test_recheck_renews_valid_and_refuses_incomplete(self):
        old = TODAY - timedelta(days=400)
        make()
        make(name='Old Co', website='https://old.ca', email_domain='old.ca')
        VerifiedEmployer.objects.update(verified_at=old)
        VerifiedEmployer.objects.filter(name='Old Co').update(email_domain='')
        self.assertEqual(verified_only([JOB], today=TODAY), [])
        resp = self.client.post('/admin/core/verifiedemployer/', {
            'action': 'mark_rechecked',
            '_selected_action': list(VerifiedEmployer.objects.values_list('pk', flat=True)),
        }, follow=True)
        self.assertContains(resp, 'Renewed 1 employer')
        self.assertContains(resp, 'Old Co')
        self.assertNotEqual(VerifiedEmployer.objects.get(name='Acme').verified_at, old)
        self.assertEqual(VerifiedEmployer.objects.get(name='Old Co').verified_at, old)

    def test_admin_pages_load(self):
        make()
        self.assertEqual(self.client.get('/admin/core/verifiedemployer/?verification=expired').status_code, 200)
        self.assertEqual(self.client.get('/admin/core/verifiedemployer/add/').status_code, 200)
        self.assertEqual(self.client.get('/admin/talent/employerrole/add/').status_code, 200)
