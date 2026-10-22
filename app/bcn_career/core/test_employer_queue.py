from datetime import date, timedelta

from django.test import TestCase

from .jobbank import verified_only
from .models import VerifiedEmployer

TODAY = date(2026, 10, 21)
JOB = {'title': 'Bookkeeper', 'company': 'Acme Ltd', 'job_number': '1',
       'url': 'https://www.jobbank.gc.ca/jobposting/1', 'date_posted': 'October 20, 2026'}


def make(**kw):
    fields = dict(name='Acme', website='https://www.acme.ca', email_domain='acme.ca',
                  status='verified', notes='info@acme.ca on acme.ca/contact; Red Deer Chamber member')
    fields.update(kw)
    e = VerifiedEmployer(**fields)
    e.full_clean()
    e.save()
    return e


class UncheckedQueueTests(TestCase):
    def test_unverified_employer_is_queued_not_shown(self):
        self.assertEqual(verified_only([JOB], today=TODAY), [])
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.name, 'Acme Ltd')
        self.assertEqual(e.status, 'pending')
        self.assertEqual(e.times_seen, 1)
        self.assertEqual(e.last_seen, TODAY)
        self.assertEqual(e.example_posting_url, JOB['url'])

    def test_repeat_sightings_bump_once_a_day(self):
        verified_only([JOB], today=TODAY)
        verified_only([JOB], today=TODAY)
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.times_seen, 1)
        job2 = dict(JOB, url='https://www.jobbank.gc.ca/jobposting/2')
        verified_only([job2], today=TODAY + timedelta(days=1))
        e.refresh_from_db()
        self.assertEqual(e.times_seen, 2)
        self.assertEqual(e.last_seen, TODAY + timedelta(days=1))
        self.assertEqual(e.example_posting_url, job2['url'])

    def test_name_variants_share_one_row(self):
        verified_only([JOB], today=TODAY)
        verified_only([dict(JOB, company='ACME')], today=TODAY + timedelta(days=1))
        self.assertEqual(VerifiedEmployer.objects.count(), 1)
        self.assertEqual(VerifiedEmployer.objects.get().times_seen, 2)

    def test_stale_posting_is_not_queued(self):
        stale = dict(JOB, date_posted='August 1, 2026')
        self.assertEqual(verified_only([stale], today=TODAY), [])
        self.assertEqual(VerifiedEmployer.objects.count(), 0)

    def test_two_companies_one_call_each_queued_once(self):
        other = dict(JOB, company='Beta Inc', job_number='2')
        verified_only([JOB, other, dict(JOB, job_number='3')], today=TODAY)
        self.assertEqual(VerifiedEmployer.objects.count(), 2)
        for e in VerifiedEmployer.objects.all():
            self.assertEqual(e.times_seen, 1)


class QueueNeverTouchesKnownEmployersTests(TestCase):
    def test_verified_employer_shown_and_untouched(self):
        make()
        self.assertEqual(len(verified_only([JOB], today=TODAY)), 1)
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.status, 'verified')
        self.assertEqual(e.times_seen, 0)

    def test_lapsed_verified_employer_stays_verified(self):
        make()
        VerifiedEmployer.objects.update(verified_at=TODAY - timedelta(days=200))
        self.assertEqual(verified_only([JOB], today=TODAY), [])
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.status, 'verified')
        self.assertEqual(e.times_seen, 0)

    def test_suspect_employer_untouched(self):
        make(status='suspect')
        self.assertEqual(verified_only([JOB], today=TODAY), [])
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.status, 'suspect')
        self.assertEqual(e.times_seen, 0)

    def test_existing_pending_row_stays_pending(self):
        make(status='pending', email_domain='', notes='')
        verified_only([JOB], today=TODAY)
        e = VerifiedEmployer.objects.get()
        self.assertEqual(e.status, 'pending')
        self.assertEqual(e.times_seen, 1)
