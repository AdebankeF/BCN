from django.contrib.auth.models import User
from django.test import TestCase

from .models import GapReport, ShareToken, SkillProfile


BASE = {'sector': 'finance', 'tier': 1, 'core_matched': ['Excel'], 'total_core': 2,
        'core_missing': [], 'supporting_missing': [], 'cert_capped': False,
        'terminology_note': '', 'special_warning': '', 'recommended_actions': [],
        'missing_certifications': []}


class SharePageTests(TestCase):
    def setUp(self):
        u = User.objects.create_user('s@x.ca', 's@x.ca', 'longpass123', first_name='Ada')
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['Excel'])
        gr = GapReport.objects.create(user=u, skill_profile=sp, results=[
            dict(BASE, job_title='AML Analyst', score=82, band='strong'),
            dict(BASE, job_title='Business Analyst', score=64, band='close'),
        ])
        self.st = ShareToken.objects.create(user=u, gap_report=gr, token='abc123')

    def test_public_share_page_renders_without_login(self):
        r = self.client.get('/results/abc123/')
        self.assertContains(r, "Ada's career matches")
        self.assertContains(r, 'AML Analyst')
        self.assertContains(r, 'Business Analyst')
        self.assertContains(r, 'Get my own free report')
        self.st.refresh_from_db()
        self.assertEqual(self.st.view_count, 1)

    def test_inactive_link_is_404(self):
        self.st.is_active = False
        self.st.save()
        self.assertEqual(self.client.get('/results/abc123/').status_code, 404)
