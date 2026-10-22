from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from .models import Profile, SkillProfile, resume_path


class SecurityTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('a@x.ca', 'a@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=self.u, city='Calgary', country='Canada')
        self.client.force_login(self.u)

    def save_profile(self, link):
        return self.client.post('/profile/', {'show_in_directory': 'on', 'linkedin_url': link,
                                              'professional_headline': 'Analyst'})

    def test_javascript_link_rejected(self):
        r = self.save_profile('javascript:alert(document.cookie)')
        self.assertContains(r, 'starting with https://')
        self.assertEqual(Profile.objects.get(user=self.u).linkedin_url, '')
        self.save_profile('https://linkedin.com/in/ada')
        self.assertEqual(Profile.objects.get(user=self.u).linkedin_url, 'https://linkedin.com/in/ada')

    def test_old_unsafe_link_not_rendered_to_other_members(self):
        Profile.objects.filter(user=self.u).update(show_in_directory=True,
                                                   linkedin_url='javascript:alert(1)')
        other = User.objects.create_user('b@x.ca', 'b@x.ca', 'longpass123', first_name='Bo')
        Profile.objects.create(user=other)
        self.client.force_login(other)
        r = self.client.get(f'/network/{self.u.id}/')
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'javascript:')

    def test_resume_saved_under_random_name(self):
        path = resume_path(None, 'Adaobi Okafor Resume.pdf')
        self.assertTrue(path.startswith('resumes/'))
        self.assertNotIn('Okafor', path)
        self.assertTrue(path.endswith('.pdf'))

    def test_resumes_not_served_over_the_web(self):
        with override_settings(DEBUG=True):
            self.assertEqual(self.client.get('/media/resumes/x.pdf').status_code, 404)

    def test_duplicate_email_signup_shows_error_not_crash(self):
        self.client.logout()
        r = self.client.post('/signup/', {'name': 'Ada Two', 'email': 'A@x.ca', 'city': 'Calgary',
                                          'country': 'Canada', 'password': 'longpass-123',
                                          'consent': 'on', 'age_confirm': '1'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'already exists')
        self.assertEqual(User.objects.count(), 1)
