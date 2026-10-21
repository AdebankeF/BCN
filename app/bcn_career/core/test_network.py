from django.contrib.auth.models import User
from django.test import TestCase

from .models import Profile


class NetworkTests(TestCase):
    def setUp(self):
        self.me = User.objects.create_user('a@x.ca', 'a@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=self.me, target_sectors=['finance'])
        self.fin = User.objects.create_user('b@x.ca', 'b@x.ca', 'longpass123', first_name='Bola')
        Profile.objects.create(user=self.fin, target_sectors=['finance'], show_in_directory=True)
        tech = User.objects.create_user('c@x.ca', 'c@x.ca', 'longpass123', first_name='Chidi')
        Profile.objects.create(user=tech, target_sectors=['technology'], show_in_directory=True)
        self.client.force_login(self.me)

    def test_sector_filter_works_on_sqlite(self):
        r = self.client.get('/network/?sector=finance')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Bola')
        self.assertNotContains(r, 'Chidi')

    def test_connect_ignores_offsite_next(self):
        r = self.client.post(f'/network/connect/{self.fin.id}/', {'next': 'https://evil.example/'})
        self.assertEqual(r['Location'], f'/network/{self.fin.id}/')
        r = self.client.post(f'/network/connect/{self.fin.id}/', {'next': '/network/'})
        self.assertEqual(r['Location'], '/network/')
