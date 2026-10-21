import re
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse


class ForgotPasswordTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user('ada@example.com', 'ada@example.com',
                                             'old-pass-1234', first_name='Ada')

    def reset_link(self):
        body = mail.outbox[-1].body
        return re.search(r'https?://[^/\s]+(/reset/\S+)', body).group(1)

    def test_login_page_links_to_reset(self):
        self.assertContains(self.client.get(reverse('login')), reverse('password_reset'))

    def test_full_reset_flow(self):
        r = self.client.post(reverse('password_reset'), {'email': 'Ada@Example.com'})
        self.assertRedirects(r, reverse('password_reset_sent'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['ada@example.com'])
        self.assertIn('Hi Ada', mail.outbox[0].body)
        r = self.client.get(self.reset_link(), follow=True)
        self.assertContains(r, 'Set a new password')
        r = self.client.post(r.redirect_chain[-1][0], {'new_password1': 'brand-new-pass-77',
                                                        'new_password2': 'brand-new-pass-77'})
        self.assertRedirects(r, reverse('password_reset_complete'))
        self.assertTrue(self.client.login(username='ada@example.com', password='brand-new-pass-77'))

    def test_link_works_only_once(self):
        self.client.post(reverse('password_reset'), {'email': 'ada@example.com'})
        link = self.reset_link()
        r = self.client.get(link, follow=True)
        self.client.post(r.redirect_chain[-1][0], {'new_password1': 'brand-new-pass-77',
                                                    'new_password2': 'brand-new-pass-77'})
        self.assertContains(self.client.get(link, follow=True), 'This link no longer works')

    def test_weak_new_password_is_refused(self):
        self.client.post(reverse('password_reset'), {'email': 'ada@example.com'})
        r = self.client.get(self.reset_link(), follow=True)
        r = self.client.post(r.redirect_chain[-1][0], {'new_password1': '12345678',
                                                        'new_password2': '12345678'})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(User.objects.get(pk=self.user.pk).check_password('old-pass-1234'))

    def test_unknown_email_looks_the_same_and_sends_nothing(self):
        r = self.client.post(reverse('password_reset'), {'email': 'nobody@example.com'})
        self.assertRedirects(r, reverse('password_reset_sent'))
        self.assertEqual(len(mail.outbox), 0)

    def test_send_failure_still_shows_check_email_page(self):
        with patch('django.contrib.auth.forms.PasswordResetForm.send_mail', side_effect=OSError('blocked')):
            r = self.client.post(reverse('password_reset'), {'email': 'ada@example.com'})
        self.assertRedirects(r, reverse('password_reset_sent'))

    def test_requests_are_rate_limited(self):
        for _ in range(3):
            self.client.post(reverse('password_reset'), {'email': 'ada@example.com'})
        r = self.client.post(reverse('password_reset'), {'email': 'ada@example.com'})
        self.assertEqual(r.status_code, 429)
        self.assertEqual(len(mail.outbox), 3)
