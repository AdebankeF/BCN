"""The 25-scenario break test (2026-11-28): one test per failure it found, so none comes back."""
import copy
import logging.config
import re
import threading
from unittest import mock

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordResetForm
from django.core import mail
from django.core.cache import cache
from django.db import IntegrityError
from django.test import Client, TestCase, override_settings

from .models import Profile

PASSWORD = 'Purple-Mango-42x'


def member(email='ada@x.ca', password=PASSWORD):
    user = User.objects.create_user(username=email, email=email, password=password, first_name='Ada')
    Profile.objects.create(user=user, city='Calgary', country='Canada')
    return user


def signup(client, email='ada@x.ca', password=PASSWORD):
    return client.post('/signup/', {'name': 'Ada Obi', 'email': email, 'city': 'Calgary', 'country': 'Canada',
                                    'password': password, 'consent': 'on', 'age_confirm': 'on'})


def live_logging():
    """settings.LOGGING as the live server has it: error alerts on (the test run turns them off)."""
    config = copy.deepcopy(settings.LOGGING)
    for name in ('django', 'core', 'talent'):
        if 'mail_admins' not in config['loggers'][name]['handlers']:
            config['loggers'][name]['handlers'].append('mail_admins')
    return config


@override_settings(DEBUG=False, ADMINS=[('BCN', 'alerts@x.ca')],
                   EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class ErrorAlertTests(TestCase):
    """#1: the alert filter was a plain string, so with the live settings every error crashed
    the logging itself: a bare server page for members and no alert email."""

    def setUp(self):
        cache.clear()
        logging.config.dictConfig(live_logging())
        self.addCleanup(logging.config.dictConfig, settings.LOGGING)

    def test_server_error_shows_bcn_page_and_emails_one_alert(self):
        client = Client(raise_request_exception=False)
        with mock.patch('core.views.User.objects.create_user', side_effect=RuntimeError('boom')):
            r = signup(client)
        self.assertEqual(r.status_code, 500)
        self.assertTemplateUsed(r, '500.html')
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['alerts@x.ca'])
        self.assertNotIn(PASSWORD, mail.outbox[0].body)

    def test_failed_reset_email_still_shows_check_your_email(self):
        member()
        with mock.patch.object(PasswordResetForm, 'send_mail', side_effect=OSError('email service down')):
            r = self.client.post('/forgot-password/', {'email': 'ada@x.ca'})
        self.assertRedirects(r, '/forgot-password/sent/', fetch_redirect_response=False)


class SignupGuessingTests(TestCase):
    """#2: sign-up with an existing email and the right password used to sign in, with no per-member limit."""

    def setUp(self):
        cache.clear()
        member()

    def test_right_password_on_sign_up_never_signs_in(self):
        r = signup(Client())
        self.assertContains(r, 'already exists')
        self.assertNotIn('_auth_user_id', r.client.session)

    def test_locked_out_member_cant_get_in_through_sign_up(self):
        client = Client(REMOTE_ADDR='10.0.0.1')
        for i in range(5):
            client.post('/login/', {'email': 'ada@x.ca', 'password': f'wrong-{i}'})
        r = signup(Client(REMOTE_ADDR='10.0.0.1'))
        self.assertNotIn('_auth_user_id', r.client.session)

    def test_already_exists_links_to_sign_in_with_the_email_filled_in(self):
        r = signup(Client(), email='Ada@X.ca')
        self.assertContains(r, '/login/?email=ada%40x.ca')
        page = Client().get('/login/?email=ada%40x.ca')
        self.assertContains(page, 'value="ada@x.ca"')


class DoubleSignupTests(TestCase):
    """#3: two Create account taps reaching the server together showed an error page."""

    def test_account_made_by_the_other_tap_sends_to_sign_in(self):
        cache.clear()
        with mock.patch('core.views.User.objects.create_user',
                        side_effect=IntegrityError('UNIQUE constraint failed: auth_user.username')):
            r = signup(Client(), email='race@x.ca')
        self.assertRedirects(r, '/login/?email=race%40x.ca', fetch_redirect_response=False)


class LongEmailTests(TestCase):
    """#4: a pasted 100,000-character email made the database refuse the sign-in search."""

    def test_very_long_email_is_just_a_wrong_sign_in(self):
        cache.clear()
        r = Client().post('/login/', {'email': 'ab1 ' * 25000, 'password': 'x'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Invalid email or password')

    def test_very_long_email_in_the_link_is_not_filled_in(self):
        r = Client().get('/login/?email=' + 'a' * 300 + '@x.ca')
        self.assertNotContains(r, 'a' * 300)


class NoStoreTests(TestCase):
    """#5: the browser could show a member's page again with Back after signing out."""

    def test_member_pages_are_not_kept_but_public_pages_are_untouched(self):
        member()
        self.client.login(username='ada@x.ca', password=PASSWORD)
        self.assertIn('no-store', self.client.get('/profile/')['Cache-Control'])
        self.assertFalse(Client().get('/').has_header('Cache-Control'))


class SignOutTests(TestCase):
    """#6: "Sign out" was a link, so another website could sign a member out by loading it."""

    def setUp(self):
        member()
        self.client.login(username='ada@x.ca', password=PASSWORD)

    def test_loading_the_address_does_not_sign_out(self):
        r = self.client.get('/logout/')
        self.assertContains(r, 'Sign out of the BCN career app?')
        self.assertIn('_auth_user_id', self.client.session)

    def test_the_button_signs_out(self):
        r = self.client.post('/logout/')
        self.assertRedirects(r, '/', fetch_redirect_response=False)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_every_sign_out_is_a_form(self):
        for path in ('/profile/',):
            html = self.client.get(path).content.decode()
            self.assertNotRegex(html, r'<a [^>]*href="/logout/"')
            self.assertIn('action="/logout/"', html)

    def test_signed_out_visitor_goes_home(self):
        self.assertRedirects(Client().get('/logout/'), '/', fetch_redirect_response=False)


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class PasswordChangedEmailTests(TestCase):
    """#7: a reset nobody asked for went unnoticed."""

    def test_reset_sends_password_changed_email(self):
        cache.clear()
        member()
        self.client.post('/forgot-password/', {'email': 'ada@x.ca'})
        link = re.search(r'(/reset/\S+/)', mail.outbox[0].body).group(1)
        form = self.client.get(link, follow=True)
        url = form.redirect_chain[-1][0]
        self.client.post(url, {'new_password1': 'Brand-New-Pass-77', 'new_password2': 'Brand-New-Pass-77'})
        self.assertEqual(len(mail.outbox), 2)
        changed = mail.outbox[1]
        self.assertEqual(changed.subject, 'Your BCN career app password was changed')
        self.assertEqual(changed.to, ['ada@x.ca'])
        self.assertIn("If it wasn't", changed.body)


class EmailNameTests(TestCase):
    """#8: the emails used "BCN Careers", "BCN career account" and "BCN password", sent from "BCN Talent"."""

    def test_one_name_in_every_member_email(self):
        from django.template.loader import get_template
        for name in ('emails/confirm_email.txt', 'emails/password_reset.txt', 'emails/password_reset_subject.txt',
                     'emails/password_changed.txt'):
            source = open(get_template(name).origin.name).read()
            self.assertIn('BCN career app', source, name)
            self.assertNotIn('BCN Careers', source, name)
        self.assertTrue(settings.DEFAULT_FROM_EMAIL.startswith('Black Catalyst Network <'))
