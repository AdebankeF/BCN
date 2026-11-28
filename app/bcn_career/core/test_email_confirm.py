import tempfile
from datetime import timedelta
from unittest import mock

from django.contrib.auth.models import User
from django.core import mail, signing
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from . import email_confirm
from .launch import run_checks
from .models import Profile, SkillProfile
from .test_phase2_data import docx_bytes

PASSWORD = 'Longpass123!'


def link_in(message):
    return next(line for line in message.body.splitlines() if '/confirm-email/' in line)


@override_settings(EMAIL_CONFIRMATION_REQUIRED=True, SITE_URL='https://careers.example',
                   EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class EmailConfirmationTests(TestCase):
    def setUp(self):
        cache.clear()

    def member(self, email='a@x.ca', confirmed=False, **profile):
        u = User.objects.create_user(email, email, PASSWORD, first_name='Ada')
        Profile.objects.create(user=u, city='Calgary', country='Canada',
                               email_confirmed_at=timezone.now() if confirmed else None, **profile)
        return u

    def signup(self, email='new@x.ca'):
        return self.client.post('/signup/', {
            'name': 'Ada Obi', 'email': email, 'city': 'Calgary', 'country': 'Canada',
            'password': PASSWORD, 'consent': 'on', 'age_confirm': 'on'})

    def test_signup_sends_link_and_blocks_app_until_clicked(self):
        r = self.signup()
        self.assertRedirects(r, '/confirm-email/')
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['new@x.ca'])
        for page in ['/journey/', '/resume/', '/results/', '/profile/', '/network/', '/talent/join/']:
            self.assertRedirects(self.client.get(page), '/confirm-email/', fetch_redirect_response=False)
        self.assertEqual(self.client.get('/api/jobs/?q=nurse').status_code, 302)

        link = link_in(mail.outbox[0])
        self.assertTrue(link.startswith('https://careers.example/confirm-email/'))
        r = self.client.get(link.replace('https://careers.example', ''))
        self.assertContains(r, 'Your email is confirmed')
        self.assertIsNotNone(Profile.objects.get(user__email='new@x.ca').email_confirmed_at)
        self.assertEqual(self.client.get('/journey/').status_code, 200)

    def test_existing_unconfirmed_member_gets_link_at_sign_in(self):
        self.member()
        r = self.client.post('/login/', {'email': 'a@x.ca', 'password': PASSWORD})
        self.assertRedirects(r, '/confirm-email/')
        self.assertEqual(len(mail.outbox), 1)

    def test_confirmed_member_signs_in_normally(self):
        self.member(confirmed=True)
        r = self.client.post('/login/', {'email': 'a@x.ca', 'password': PASSWORD})
        self.assertRedirects(r, '/journey/', fetch_redirect_response=False)
        self.assertEqual(len(mail.outbox), 0)

    def test_unconfirmed_member_can_still_sign_out_read_policies_and_delete(self):
        self.client.force_login(self.member())
        for page in ['/privacy/', '/terms/', '/', '/confirm-email/']:
            self.assertEqual(self.client.get(page).status_code, 200, page)
        r = self.client.post('/profile/delete/', {'password': PASSWORD, 'confirm_delete': '1'})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(email='a@x.ca').exists())

    def test_staff_are_exempt(self):
        admin = User.objects.create_user('boss', 'boss@x.ca', PASSWORD, is_staff=True)
        self.client.force_login(admin)
        self.assertEqual(self.client.get('/confirm-email/').status_code, 302)  # straight on to the app

    def test_bad_expired_and_stale_links_refused(self):
        u = self.member()
        self.assertEqual(self.client.get('/confirm-email/nonsense/').status_code, 400)
        old = timezone.now() - timedelta(days=8)
        with mock.patch('django.core.signing.time.time', return_value=old.timestamp()):
            expired = email_confirm.make_token(u)
        self.assertEqual(self.client.get(f'/confirm-email/{expired}/').status_code, 400)
        token = email_confirm.make_token(u)
        User.objects.filter(pk=u.pk).update(email='changed@x.ca')
        self.assertEqual(self.client.get(f'/confirm-email/{token}/').status_code, 400)
        forged = signing.dumps({'u': u.pk, 'e': 'changed@x.ca'}, salt='other')
        self.assertEqual(self.client.get(f'/confirm-email/{forged}/').status_code, 400)
        self.assertIsNone(Profile.objects.get(user=u).email_confirmed_at)

    def test_link_does_not_sign_anyone_in(self):
        u = self.member()
        r = self.client.get(f'/confirm-email/{email_confirm.make_token(u)}/')
        self.assertContains(r, 'Sign in')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_resend_is_limited(self):
        self.client.force_login(self.member())
        for _ in range(5):
            self.client.post('/confirm-email/resend/')
        self.assertEqual(len(mail.outbox), email_confirm.SENDS_PER_HOUR)

    def test_failed_send_shows_message_not_error(self):
        self.client.force_login(self.member())
        with mock.patch('core.email_confirm.send_mail', side_effect=OSError):
            r = self.client.post('/confirm-email/resend/', follow=True)
        self.assertContains(r, "couldn&#x27;t send")

    def test_unconfirmed_members_hidden_from_directory(self):
        hidden = self.member('hidden@x.ca', show_in_directory=True, target_sectors=['finance'])
        shown = self.member('shown@x.ca', confirmed=True, show_in_directory=True, target_sectors=['finance'])
        viewer = self.member('viewer@x.ca', confirmed=True)
        self.client.force_login(viewer)
        self.assertEqual(self.client.get(f'/network/{hidden.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/network/{shown.id}/').status_code, 200)

    def test_launch_check_requires_it(self):
        names = {name: ok for ok, name, _ in run_checks()}
        self.assertTrue(names['Members must confirm their email'])
        with override_settings(EMAIL_CONFIRMATION_REQUIRED=False):
            names = {name: ok for ok, name, _ in run_checks()}
        self.assertFalse(names['Members must confirm their email'])


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ResumeUploadLimitTests(TestCase):
    """Two resume uploads per member, ever, unless admin raises their limit (Banks, 2026-10-24)."""

    def setUp(self):
        cache.clear()
        self.u = User.objects.create_user('u@x.ca', 'u@x.ca', PASSWORD, first_name='Ada')
        Profile.objects.create(user=self.u, target_sectors=['finance'])
        self.client.force_login(self.u)

    def upload(self):
        data = docx_bytes(['Transaction monitoring and KYC'])
        return self.client.post('/resume/', {'mode': 'upload', 'resume': SimpleUploadedFile(
            'cv.docx', data, content_type='application/octet-stream')})

    def test_third_upload_refused_and_box_hidden(self):
        self.assertEqual(self.upload().status_code, 302)
        self.assertContains(self.client.get('/resume/'), '1 resume upload left')
        self.assertEqual(self.upload().status_code, 302)
        r = self.upload()
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, 'used both of your resume uploads', status_code=403)
        self.assertEqual(SkillProfile.objects.filter(user=self.u).count(), 2)
        page = self.client.get('/resume/')
        self.assertNotContains(page, 'id="upload-form"')
        # Typing skills in still works
        r = self.client.post('/resume/', {'mode': 'manual', 'top_skills': 'Excel, KYC'})
        self.assertEqual(r.status_code, 302)

    def test_purged_files_still_count(self):
        self.upload()
        self.upload()
        SkillProfile.objects.filter(user=self.u).update(resume_file=None)
        self.assertEqual(self.upload().status_code, 403)

    def test_admin_can_raise_the_limit(self):
        self.upload()
        self.upload()
        Profile.objects.filter(user=self.u).update(resume_upload_limit=3)
        self.assertEqual(self.upload().status_code, 302)


@override_settings(EMAIL_CONFIRMATION_REQUIRED=True, SITE_URL='https://careers.example',
                   EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class SignupDoubleTapAndMailFailureTests(TestCase):
    """2026-11-26: a member tapped Create account, saw an error, yet the account existed,
    and signing in looked broken too. "Check your email" now says so when the link couldn't be sent.
    2026-11-28 (break test): sign-up no longer signs anyone in, because it let people guess passwords
    around the sign-in limits. A second tap points to sign-in with the email filled in."""
    def setUp(self):
        cache.clear()

    def signup(self, client=None, password=PASSWORD):
        return (client or self.client).post('/signup/', {
            'name': 'Ada Obi', 'email': 'new@x.ca', 'city': 'Calgary', 'country': 'Canada',
            'password': password, 'consent': 'on', 'age_confirm': 'on'})

    def test_second_tap_points_to_sign_in_with_the_email_filled_in(self):
        from django.test import Client
        self.assertRedirects(self.signup(), '/confirm-email/')
        r = self.signup(client=Client())  # the second tap carries no session from the first
        self.assertContains(r, 'already exists')
        self.assertContains(r, '/login/?email=new%40x.ca')
        self.assertNotIn('_auth_user_id', r.client.session)
        self.assertEqual(User.objects.filter(email='new@x.ca').count(), 1)

    def test_signup_with_someone_elses_email_still_says_it_exists(self):
        from django.test import Client
        self.signup()
        r = self.signup(client=Client(), password='Different-pass-9')
        self.assertContains(r, 'already exists')
        self.assertNotIn('_auth_user_id', r.client.session)

    def test_confirmed_member_who_signs_up_again_is_sent_to_sign_in(self):
        self.signup()
        Profile.objects.filter(user__email='new@x.ca').update(email_confirmed_at=timezone.now())
        from django.test import Client
        r = self.signup(client=Client())
        self.assertContains(r, 'already exists')
        self.assertNotIn('_auth_user_id', r.client.session)

    def test_check_your_email_page_is_honest_when_the_email_fails(self):
        with mock.patch('core.email_confirm.send_mail', side_effect=RuntimeError('ZeptoMail refused')):
            r = self.signup()
        self.assertRedirects(r, '/confirm-email/', fetch_redirect_response=False)
        page = self.client.get('/confirm-email/')
        self.assertContains(page, "couldn't send the link")
        self.assertNotContains(page, 'We sent a link')
        # The next try works and the page says so again
        self.client.post('/confirm-email/resend/')
        self.assertContains(self.client.get('/confirm-email/'), 'We sent a link')

    def test_signup_and_login_forms_send_once(self):
        for page in ('/signup/', '/login/'):
            html = self.client.get(page).content.decode()
            self.assertIn('data-submit-once', html, page)
            self.assertIn('js/submit_once.js', html, page)

    def test_admin_can_confirm_a_member_who_asks_for_help(self):
        from django.contrib.admin.sites import site
        from .admin import ProfileAdmin
        self.signup()
        admin = ProfileAdmin(Profile, site)
        req = mock.MagicMock()
        with mock.patch('core.admin.messages'):
            admin.confirm_email(req, Profile.objects.all())
        self.assertIsNotNone(Profile.objects.get(user__email='new@x.ca').email_confirmed_at)


@override_settings(EMAIL_CONFIRMATION_REQUIRED=True, SITE_URL='https://careers.example',
                   EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class ResendFromAdminTests(TestCase):
    """2026-11-26: ZeptoMail ran out of credits, so members who joined meanwhile never got a link."""
    def setUp(self):
        cache.clear()

    def test_admin_resends_links_to_unconfirmed_members_only(self):
        from django.contrib.admin.sites import site
        from .admin import ProfileAdmin
        for email, confirmed in [('a@x.ca', False), ('b@x.ca', False), ('c@x.ca', True)]:
            u = User.objects.create_user(email, email, PASSWORD, first_name='Ada')
            Profile.objects.create(user=u, city='Calgary', country='Canada',
                                   email_confirmed_at=timezone.now() if confirmed else None)
        with mock.patch('core.admin.messages') as msgs:
            ProfileAdmin(Profile, site).resend_confirmation(mock.MagicMock(), Profile.objects.all())
        self.assertEqual(sorted(m.to[0] for m in mail.outbox), ['a@x.ca', 'b@x.ca'])
        self.assertIn('Sent 2', msgs.info.call_args[0][1])
