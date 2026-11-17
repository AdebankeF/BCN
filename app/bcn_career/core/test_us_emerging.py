import re

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from .emerging import EMERGING, SHRINKING, SOURCES
from .models import GapReport, JobTitle, Profile, SkillProfile
from .normalize import normalize_title
from .test_jobbank import MATCH
from .test_lanes import TRADES
from .us_titles import US_TITLES


class USTitlesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_us_titles_point_at_real_roles(self):
        self.assertEqual(set(US_TITLES) - set(JobTitle.objects.values_list('id', flat=True)), set())

    def test_card_shows_us_titles(self):
        u = User.objects.create_user('u@x.ca', 'u@x.ca', 'pw', first_name='Ada')
        Profile.objects.create(user=u)
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['Excel'])
        gr = GapReport.objects.create(user=u, skill_profile=sp, results=[
            dict(MATCH, job_id='software_developer', job_title='Software Developer')])
        self.client.force_login(u)
        s = self.client.session; s['gap_report_id'] = str(gr.id); s.save()
        html = self.client.get('/results/').content.decode()
        self.assertIn('US titles:', html)
        self.assertIn('Software Engineer', html)
        self.assertIn('Explore emerging careers', html)

    def test_us_resume_titles_recognised(self):
        self.assertEqual(normalize_title('LVN')['job_ids'][0], 'licensed_practical_nurse')
        self.assertEqual(normalize_title('Certified Nursing Assistant')['job_ids'][0], 'personal_support_worker')
        self.assertEqual(normalize_title('Mortgage Loan Originator')['job_ids'][0], 'mortgage_agent')
        self.assertEqual(normalize_title('Account Executive')['job_ids'][0], 'sales_representative')
        self.assertEqual(normalize_title('Business Development Officer')['job_ids'][0], 'account_manager')


class EmergingCareersTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_page_is_public_and_lists_careers_with_sources(self):
        html = self.client.get('/careers/emerging/').content.decode()
        self.assertIn('Emerging careers', html)
        self.assertIn('AI Engineer', html)
        self.assertIn('Future of Jobs Report 2025', html)
        self.assertIn('Roles expected to shrink', html)

    def test_every_career_has_a_source_and_a_real_role(self):
        roles = set(JobTitle.objects.values_list('id', flat=True))
        for name, what, srcs, suits, role, note in EMERGING:
            self.assertTrue(srcs and all(s in SOURCES for s in srcs), name)
            self.assertIn(role, roles, name)
            self.assertNotIn(role, TRADES, name)
        for name, moves in SHRINKING:
            self.assertTrue(set(moves) <= roles, name)

    def test_no_figures_on_the_page(self):
        for name, what, srcs, suits, role, note in EMERGING:
            text = ' '.join([name, what, suits, note])
            self.assertIsNone(re.search(r'\d+ ?%|\$|#\d', text), name)

    def test_page_still_works_after_leaving_the_tabs(self):
        # Banks, 2026-11-17: Hiring across Canada took the Emerging tab; shared links to this page keep working
        self.assertContains(self.client.get('/'), 'href="/careers/hiring-across-canada/"')
        self.assertEqual(self.client.get('/careers/emerging/').status_code, 200)
