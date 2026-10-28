from django.contrib.auth.models import User
from django.test import TestCase

from unittest.mock import patch

from .models import GapReport, Profile, ShareToken, SkillProfile


BASE = {'sector': 'finance', 'tier': 1, 'core_matched': ['Excel'], 'total_core': 2,
        'core_missing': ['FINTRAC knowledge'], 'supporting_missing': ['Report writing'],
        'cert_capped': True, 'terminology_note': '"Relationship Officer" is usually called X',
        'special_warning': '', 'recommended_actions': ['CAMS certification'],
        'missing_certifications': ['CAMS']}


class SharePageTests(TestCase):
    def setUp(self):
        self.u = u = User.objects.create_user('s@x.ca', 's@x.ca', 'longpass123', first_name='Ada')
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['Excel'])
        gr = GapReport.objects.create(user=u, skill_profile=sp, results=[
            dict(BASE, job_title='AML Analyst', score=82, band='strong'),
            dict(BASE, job_title='Business Analyst', score=64, band='close'),
        ])
        self.gr = gr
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

    def test_public_page_hides_gaps_certs_and_title_notes(self):
        html = self.client.get('/results/abc123/').content.decode()
        for private in ['FINTRAC knowledge', 'Report writing', 'CAMS', 'Capped',
                        'Relationship Officer', 'Core skills not found']:
            self.assertNotIn(private, html)

    def test_no_first_name_never_shows_email(self):
        self.u.first_name = ''
        self.u.save()
        html = self.client.get('/results/abc123/').content.decode()
        self.assertNotIn('s@x.ca', html)
        self.assertNotIn('>s<', html)
        self.assertIn('A BCN member', html)


class ShareLinkConsentTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('m@x.ca', 'm@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=self.u)
        sp = SkillProfile.objects.create(user=self.u, source='manual_entry', extracted_skills=['Excel'])
        self.gr = GapReport.objects.create(user=self.u, skill_profile=sp, results=[
            dict(BASE, job_title='AML Analyst', score=82, band='strong')])
        self.client.force_login(self.u)
        session = self.client.session
        session['gap_report_id'] = str(self.gr.id)
        session.save()

    def test_viewing_results_creates_no_public_link(self):
        with patch('core.views.jb_search', return_value=[]):
            self.client.get('/results/')
        self.assertFalse(ShareToken.objects.exists())

    def test_member_turns_link_on_then_off(self):
        data = self.client.post('/results/share-link/', {'action': 'on'}).json()
        st = ShareToken.objects.get()
        self.assertTrue(data['url'].endswith(f'/results/{st.token}/'))
        self.assertGreaterEqual(len(st.token), 20)
        # Asking again reuses the same link
        self.assertEqual(self.client.post('/results/share-link/', {'action': 'on'}).json()['url'], data['url'])
        self.client.post('/results/share-link/', {'action': 'off'})
        self.assertEqual(self.client.get(f'/results/{st.token}/').status_code, 404)

    def test_share_link_needs_post_and_login(self):
        self.assertEqual(self.client.get('/results/share-link/').status_code, 405)
        self.client.logout()
        self.client.post('/results/share-link/', {'action': 'on'})
        self.assertFalse(ShareToken.objects.exists())
