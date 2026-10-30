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
