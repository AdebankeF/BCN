from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase

from .models import Profile

SIGNUP = {'name': 'Ada Obi', 'email': 'new@x.ca', 'city': 'Calgary', 'country': 'Canada', 'consent': 'on', 'age_confirm': '1'}


class LoginThrottleTests(TestCase):
    def setUp(self):
        cache.clear()
        self.u = User.objects.create_user('a@x.ca', 'a@x.ca', 'Correct-horse-42')
        Profile.objects.create(user=self.u)

    def test_locks_after_five_failures_even_with_right_password(self):
        for _ in range(5):
            self.client.post('/login/', {'email': 'a@x.ca', 'password': 'wrong'})
        r = self.client.post('/login/', {'email': 'a@x.ca', 'password': 'Correct-horse-42'})
        self.assertEqual(r.status_code, 429)
        self.assertContains(r, 'Too many attempts', status_code=429)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_success_resets_the_count(self):
        for _ in range(4):
            self.client.post('/login/', {'email': 'a@x.ca', 'password': 'wrong'})
        r = self.client.post('/login/', {'email': 'A@x.ca', 'password': 'Correct-horse-42'})
        self.assertEqual(r.status_code, 302)


class PasswordFloorTests(TestCase):
    def test_weak_passwords_rejected(self):
        for pw in ['short1', 'password123', '1234567890123', 'qwertyuiop']:
            r = self.client.post('/signup/', dict(SIGNUP, password=pw))
            self.assertEqual(r.status_code, 200, pw)
            self.assertFalse(User.objects.exists(), pw)

    def test_strong_password_accepted(self):
        r = self.client.post('/signup/', dict(SIGNUP, password='Plantain-Harbour-7'))
        self.assertEqual(r.status_code, 302)


class ApiJobsAccessTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_anonymous_refused(self):
        self.assertEqual(self.client.get('/api/jobs/?q=bookkeeper').status_code, 401)

    def test_member_throttled_and_bad_max_handled(self):
        u = User.objects.create_user('m@x.ca', 'm@x.ca', 'longpass123')
        self.client.force_login(u)
        with patch('core.views.jb_search', return_value=[]):
            self.assertEqual(self.client.get('/api/jobs/?q=x&max=abc').status_code, 200)
            codes = [self.client.get('/api/jobs/?q=x').status_code for _ in range(25)]
        self.assertIn(429, codes)


class ClientIpTests(TestCase):
    def request(self, **meta):
        from django.test import RequestFactory
        return RequestFactory().get('/', **meta)

    def test_uses_remote_addr_without_proxy(self):
        from .throttle import client_ip
        req = self.request(REMOTE_ADDR='10.0.0.5', HTTP_X_FORWARDED_FOR='1.2.3.4')
        self.assertEqual(client_ip(req), '10.0.0.5')

    def test_behind_proxy_uses_last_forwarded_address(self):
        from django.test import override_settings
        from .throttle import client_ip
        req = self.request(REMOTE_ADDR='127.0.0.1', HTTP_X_FORWARDED_FOR='6.6.6.6, 203.0.113.9')
        with override_settings(BEHIND_PROXY=True):
            self.assertEqual(client_ip(req), '203.0.113.9')
