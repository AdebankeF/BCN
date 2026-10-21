from datetime import date
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .jobbank import verified_only
from .matching import MATCHER_VERSION, cert_cap, get_results_for_user, score_match
from .models import GapReport, JobTitle, Profile, SkillProfile, VerifiedEmployer


class Phase1MatchingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def boosted(self, skills, job_id='client_relations', title='Client Relations Manager'):
        """(score with the target title, score without it) for one job."""
        def pick(rs):
            return next((r['score'] for r in rs if r['job'].id == job_id), None)
        return (pick(get_results_for_user(skills, ['customer_success'], target_title=title)),
                pick(get_results_for_user(skills, ['customer_success'])))

    def test_title_boost_needs_skill_evidence(self):
        # Only supporting skills shown: wanting the title is no evidence, so no boost
        job = JobTitle.objects.get(id='client_relations')
        skills = job.supporting_skills
        with_title, without = self.boosted(skills)
        self.assertEqual(with_title, without)

    def test_title_boost_scales_with_core_skills_shown(self):
        job = JobTitle.objects.get(id='client_relations')
        few = job.core_skills[:1] + job.supporting_skills
        many = job.core_skills[:3] + job.supporting_skills
        bump_few = self.boosted(few)[0] - self.boosted(few)[1]
        bump_many = self.boosted(many)[0] - self.boosted(many)[1]
        self.assertGreater(bump_few, 0)
        self.assertLess(bump_few, bump_many)
        self.assertLessEqual(bump_many, 15)

    def test_preferred_certs_cap_at_85(self):
        self.assertEqual(cert_cap(JobTitle.objects.get(id='research_analyst')), 85)
        self.assertEqual(cert_cap(JobTitle.objects.get(id='safety_coordinator')), 85)
        self.assertEqual(cert_cap(JobTitle.objects.get(id='mechanical_civil_engineer')), 70)
        job = JobTitle.objects.get(id='safety_coordinator')
        r = score_match(job.core_skills + job.supporting_skills, job)
        self.assertEqual(r['score'], 85)
        self.assertTrue(r['cert_capped'])


class RescoreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_rescore_stamps_version_keeps_old_score_and_tells_member(self):
        u = User.objects.create_user('a@x.ca', 'a@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=u, target_sectors=['customer_success'])
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['management'])
        # A report saved by the old, loose matcher
        gr = GapReport.objects.create(user=u, skill_profile=sp, results=[
            {'job_id': 'customer_success_manager', 'job_title': 'Customer Success Manager',
             'sector': 'customer_success', 'tier': 3, 'score': 38, 'band': 'not_shown',
             'core_matched': ['CRM software (Salesforce or HubSpot)'], 'core_missing': [],
             'supporting_matched': [], 'supporting_missing': []}])
        out = StringIO()
        call_command('rescore_reports', stdout=out)
        self.assertIn('Re-scored 1 reports', out.getvalue())
        gr.refresh_from_db()
        self.assertEqual(gr.matcher_version, MATCHER_VERSION)
        self.assertIsNotNone(gr.rescored_at)
        # Running it again does nothing: already on the current version
        call_command('rescore_reports', stdout=out)
        self.assertIn('Re-scored 0 reports', out.getvalue())

        self.client.force_login(u)
        with patch('core.views.jb_search', return_value=[]):
            html = self.client.get('/results/').content.decode()
        self.assertIn('Your scores changed because we fixed how we match', html)

    def test_new_reports_are_stamped(self):
        u = User.objects.create_user('b@x.ca', 'b@x.ca', 'longpass123', first_name='Bo')
        Profile.objects.create(user=u, target_sectors=['technology'])
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['ServiceNow'])
        self.client.force_login(u)
        s = self.client.session
        s['skill_profile_id'] = str(sp.id)
        s.save()
        self.client.post('/skills/', {'skills': ['ServiceNow', 'Microsoft 365']})
        gr = GapReport.objects.get(user=u)
        self.assertEqual(gr.matcher_version, MATCHER_VERSION)
        self.assertIsNone(gr.rescored_at)


class FreshVerifiedJobsTests(TestCase):
    def setUp(self):
        VerifiedEmployer.objects.create(name='Acme', website='https://acme.ca', status='verified',
                                        email_domain='acme.ca',
                                        notes='Website + Chamber listing checked')

    def test_stale_postings_hidden(self):
        jobs = [{'title': 'Bookkeeper', 'company': 'Acme', 'date_posted': 'October 15, 2026'},
                {'title': 'Bookkeeper', 'company': 'Acme', 'date_posted': 'June 2, 2026'},
                {'title': 'Bookkeeper', 'company': 'Acme', 'date_posted': 'sometime'}]
        kept = verified_only(jobs, today=date(2026, 10, 21))
        self.assertEqual([j['date_posted'] for j in kept], ['October 15, 2026', 'sometime'])

    def test_employer_without_logged_check_never_shows(self):
        # Saved around the admin form, so the model's clean() never ran
        VerifiedEmployer.objects.filter(name='Acme').update(notes='')
        self.assertEqual(verified_only([{'title': 'X', 'company': 'Acme'}]), [])


class UploadAsksForTitlesTests(TestCase):
    def test_upload_path_saves_credential_and_titles(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        u = User.objects.create_user('c@x.ca', 'c@x.ca', 'longpass123', first_name='Chi')
        Profile.objects.create(user=u)
        self.client.force_login(u)
        f = SimpleUploadedFile('cv.pdf', b'%PDF-1.4 not really', content_type='application/pdf')
        self.client.post('/resume/', {'mode': 'upload', 'resume': f, 'highest_credential': 'CAMS',
                                      'current_title': 'Relationship Officer', 'target_title': 'AML Analyst'})
        sp = SkillProfile.objects.get(user=u)
        self.assertEqual((sp.highest_credential, sp.current_title, sp.target_title),
                         ('CAMS', 'Relationship Officer', 'AML Analyst'))


class BookingLinkTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User
        self.user = User.objects.create_user('b@example.com', 'b@example.com', 'a-long-pass-123')
        self.client.force_login(self.user)

    def test_placeholder_shows_coming_soon(self):
        from django.test import override_settings
        for url in ['#', '', 'https://calendar.app.google/your-link-here']:
            with override_settings(BOOKING_URL=url):
                html = self.client.get(reverse('cta')).content.decode()
            self.assertIn('Coming soon', html)
            self.assertNotIn('your-link-here', html)

    def test_real_link_is_used(self):
        from django.test import override_settings
        with override_settings(BOOKING_URL='https://calendar.app.google/abc123'):
            html = self.client.get(reverse('cta')).content.decode()
        self.assertIn('https://calendar.app.google/abc123', html)
        self.assertNotIn('Coming soon', html)
