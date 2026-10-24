from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

from .models import GapReport, Profile, SkillProfile
from .test_jobbank import MATCH


class MyProfileTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('p@x.ca', 'p@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=self.u, city='Calgary', country='Canada', show_in_directory=True,
                               target_sectors=['finance'], journey_stage='been_here')
        self.client.force_login(self.u)

    def test_name_in_header_links_to_profile(self):
        html = self.client.get('/profile/').content.decode()
        header = html[html.index('<header'):html.index('</header>')]
        self.assertIn('<span class="max-w-[8rem] truncate">Ada</span>', header)
        self.assertIn('href="/profile/"', header)

    def test_edit_account_details_keeps_directory_settings(self):
        r = self.client.post('/profile/', {'section': 'account', 'first_name': 'Adebanke',
                                           'last_name': 'Falade', 'city': 'Airdrie', 'country': 'Canada'})
        self.assertContains(r, 'Account details saved.')
        self.u.refresh_from_db()
        self.assertEqual((self.u.first_name, self.u.last_name, self.u.profile.city), ('Adebanke', 'Falade', 'Airdrie'))
        self.assertTrue(self.u.profile.show_in_directory)

    def test_account_requires_first_name(self):
        r = self.client.post('/profile/', {'section': 'account', 'first_name': '', 'city': 'X', 'country': 'Y'})
        self.assertContains(r, 'First name is required')
        self.u.refresh_from_db()
        self.assertEqual(self.u.first_name, 'Ada')

    def test_profile_shows_resume_and_links(self):
        SkillProfile.objects.create(user=self.u, source='manual_entry', extracted_skills=['Excel', 'IFRS standards'])
        html = self.client.get('/profile/').content.decode()
        self.assertIn('Excel, IFRS standards', html)
        self.assertIn('Finance &amp; Banking / AML', html)
        self.assertIn('Upload a new resume', html)

    def test_sector_and_journey_return_to_profile(self):
        self.assertRedirects(self.client.post('/sector/?from=profile', {'sectors': ['technology']}), '/profile/')
        self.assertRedirects(self.client.post('/journey/?from=profile', {'journey_stage': 'just_arrived'}), '/profile/')
        self.assertRedirects(self.client.post('/journey/', {'journey_stage': 'been_here'}), '/sector/')

    def test_results_open_latest_report_without_session(self):
        sp = SkillProfile.objects.create(user=self.u, source='manual_entry', extracted_skills=['Excel'])
        GapReport.objects.create(user=self.u, skill_profile=sp, results=[MATCH])
        with patch('core.views.jb_search', return_value=[]):
            r = self.client.get('/results/')
        self.assertEqual(r.status_code, 200)
