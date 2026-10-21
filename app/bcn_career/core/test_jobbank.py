from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

from .jobbank import normalize_company, verified_only
from .models import GapReport, Profile, SkillProfile, VerifiedEmployer

POSTINGS = [
    {'title': 'Bookkeeper', 'company': 'ACME BOOKKEEPING LTD.', 'job_number': '1', 'url': 'https://jb/1'},
    {'title': 'Bookkeeper', 'company': 'Unknown Co', 'job_number': '2', 'url': 'https://jb/2'},
    {'title': 'Bookkeeper', 'company': 'Shady Inc', 'job_number': '3', 'url': 'https://jb/3'},
]
MATCH = {
    'job_id': 'x', 'job_title': 'Bookkeeper', 'sector': 'finance', 'tier': 2, 'score': 85,
    'band': 'strong', 'core_matched': ['Excel'], 'core_missing': [], 'supporting_matched': [],
    'supporting_missing': [], 'cert_missing': False, 'cert_capped': False,
    'terminology_note': None, 'special_warning': None, 'recommended_actions': [],
    'missing_certifications': [], 'target_bump': False, 'credential_bump': False,
}


class VerifiedOnlyTests(TestCase):
    def setUp(self):
        VerifiedEmployer.objects.create(name='Acme Bookkeeping', website='https://acme.ca',
                                        email_domain='acme.ca', status='verified',
                                        notes='Website and Chamber listing checked')
        VerifiedEmployer.objects.create(name='Shady', website='https://shady.ca', status='suspect')
        VerifiedEmployer.objects.create(name='Unknown Co', website='https://unknown.ca')

    def test_new_employer_starts_unchecked_and_is_hidden(self):
        self.assertEqual(VerifiedEmployer.objects.get(name='Unknown Co').status, 'pending')
        self.assertNotIn('2', [j['job_number'] for j in verified_only(POSTINGS)])

    def test_verifying_needs_a_logged_check_and_sets_date(self):
        from django.core.exceptions import ValidationError
        e = VerifiedEmployer(name='New Co', website='https://new.ca', status='verified')
        with self.assertRaises(ValidationError):
            e.full_clean()
        e.notes = 'Own website lists the role; Red Deer Chamber member'
        with self.assertRaises(ValidationError):
            e.full_clean()
        e.email_domain = 'info@new.ca'
        e.full_clean()
        e.save()
        self.assertIsNotNone(e.verified_at)
        e.status = 'suspect'
        e.save()
        self.assertIsNone(e.verified_at)

    def test_normalize_company(self):
        self.assertEqual(normalize_company('Acme Bookkeeping Ltd.'), normalize_company('ACME BOOKKEEPING'))

    def test_only_verified_employers_pass_and_are_marked(self):
        jobs = verified_only(POSTINGS)
        self.assertEqual([j['job_number'] for j in jobs], ['1'])
        self.assertTrue(jobs[0]['verified_by_bcn'])

    def test_api_hides_unverified(self):
        u = User.objects.create_user('api@x.ca', 'api@x.ca', 'longpass123')
        self.client.force_login(u)
        with patch('core.views.jb_search', return_value=POSTINGS):
            data = self.client.get('/api/jobs/?q=bookkeeper').json()
        self.assertEqual(data['count'], 1)
        self.assertEqual(data['jobs'][0]['company'], 'ACME BOOKKEEPING LTD.')

    def test_results_page_shows_only_verified_with_badge(self):
        u = User.objects.create_user('m@x.ca', 'm@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=u, city='Red Deer')
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['Excel'])
        gr = GapReport.objects.create(user=u, skill_profile=sp, results=[MATCH])
        self.client.force_login(u)
        session = self.client.session
        session['gap_report_id'] = str(gr.id)
        session.save()
        with patch("core.views.jb_search", return_value=POSTINGS):
            resp = self.client.get('/results/')
        html = resp.content.decode()
        self.assertIn('Acme Bookkeeping'.lower(), html.lower())
        self.assertNotIn('Unknown Co', html)
        self.assertNotIn('Shady', html)
        self.assertIn('Employer verified by BCN', html)

    def test_results_page_hides_section_when_nothing_verified(self):
        VerifiedEmployer.objects.all().delete()
        u = User.objects.create_user('n@x.ca', 'n@x.ca', 'longpass123')
        Profile.objects.create(user=u)
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['Excel'])
        gr = GapReport.objects.create(user=u, skill_profile=sp, results=[MATCH])
        self.client.force_login(u)
        session = self.client.session
        session['gap_report_id'] = str(gr.id)
        session.save()
        with patch('core.views.jb_search', return_value=POSTINGS):
            html = self.client.get('/results/').content.decode()
        self.assertNotIn('Unknown Co', html)
        self.assertNotIn('Job Bank', html)

