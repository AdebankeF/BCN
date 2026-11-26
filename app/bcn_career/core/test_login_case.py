from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class LoginCaseTests(TestCase):
    def test_mixed_case_signup_email_can_sign_in(self):
        User.objects.create_user('Ada@Example.com', 'Ada@Example.com', 'S3cure-pass-123')
        r = self.client.post(reverse('login'), {'email': 'ada@example.com', 'password': 'S3cure-pass-123'})
        self.assertEqual(r.status_code, 302)

    def test_admin_with_plain_username_signs_in_by_email(self):
        User.objects.create_superuser('banks', 'Banks@Example.com', 'S3cure-pass-123')
        r = self.client.post(reverse('login'), {'email': 'banks@example.com', 'password': 'S3cure-pass-123'})
        self.assertEqual(r.status_code, 302)

    def test_wrong_password_still_fails(self):
        User.objects.create_user('ada@example.com', 'ada@example.com', 'S3cure-pass-123')
        r = self.client.post(reverse('login'), {'email': 'ada@example.com', 'password': 'nope'})
        self.assertContains(r, 'Invalid email or password')

    def test_signup_stores_email_lowercase(self):
        self.client.post(reverse('register'), {
            'name': 'Ada Obi', 'email': 'Ada@Example.com', 'city': 'Calgary', 'country': 'Canada',
            'password': 'S3cure-pass-123', 'consent': 'on', 'age_confirm': '1'})
        self.assertTrue(User.objects.filter(username='ada@example.com').exists())


class PasswordRuleTests(TestCase):
    def test_signup_rejects_password_without_number_or_symbol(self):
        r = self.client.post(reverse('register'), {
            'name': 'Ada Obi', 'email': 'ada@example.com', 'city': 'Calgary', 'country': 'Canada',
            'password': 'longenoughpassword', 'consent': 'on', 'age_confirm': '1'})
        self.assertContains(r, 'Add a number and a symbol (like ! @ # $) to your password.')
        self.assertFalse(User.objects.filter(username='ada@example.com').exists())

    def test_symbol_without_number_is_rejected(self):
        from django.contrib.auth.password_validation import validate_password
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            validate_password('long-enough-password')
        validate_password('long-enough-pass7')


class AgeConfirmTests(TestCase):
    def test_signup_requires_18_plus_confirmation(self):
        r = self.client.post(reverse('register'), {
            'name': 'Ada Obi', 'email': 'ada@example.com', 'city': 'Calgary', 'country': 'Canada',
            'password': 'S3cure-pass-123', 'consent': 'on'})
        self.assertContains(r, 'confirm you are 18 or older')
        self.assertFalse(User.objects.filter(username='ada@example.com').exists())

    def test_signup_page_shows_age_box_and_legal_pages_say_18(self):
        self.assertContains(self.client.get(reverse('register')), 'I confirm I am 18 or older')
        self.assertContains(self.client.get(reverse('terms')), '18 or older')
        self.assertContains(self.client.get(reverse('privacy')), 'under 18')


class ProfilelessAccountTests(TestCase):
    """Staff accounts made with createsuperuser have no member profile (2026-11-26: the admin's
    sign-in on /login/ crashed with "User has no profile")."""

    def test_staff_without_profile_signing_in_lands_on_admin(self):
        User.objects.create_superuser('admin', 'admin@example.com', 'S3cure-pass-123')
        r = self.client.post(reverse('login'), {'email': 'admin@example.com', 'password': 'S3cure-pass-123'})
        self.assertRedirects(r, reverse('admin:index'), fetch_redirect_response=False)

    def test_staff_without_profile_on_member_pages_goes_to_admin(self):
        staff = User.objects.create_superuser('admin', 'admin@example.com', 'S3cure-pass-123')
        self.client.force_login(staff)
        for name in ('journey', 'sector', 'resume', 'results', 'profile'):
            r = self.client.get(reverse(name))
            self.assertRedirects(r, reverse('admin:index'), fetch_redirect_response=False, msg_prefix=name)

    def test_member_missing_profile_gets_a_blank_one(self):
        from .models import Profile
        user = User.objects.create_user('ada@example.com', 'ada@example.com', 'S3cure-pass-123')
        self.client.force_login(user)
        r = self.client.get(reverse('resume'))
        self.assertNotEqual(r.status_code, 500)
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_uploads_left_is_zero_without_profile(self):
        from .views import resume_uploads_left
        staff = User.objects.create_superuser('admin', 'admin@example.com', 'S3cure-pass-123')
        self.assertEqual(resume_uploads_left(staff), 0)
