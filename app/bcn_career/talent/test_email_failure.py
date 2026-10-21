from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from core.models import Profile
from .models import EmployerRole, Introduction, TalentProfile


class IntroductionEmailFailureTests(TestCase):
    def setUp(self):
        self.member = User.objects.create_user('m@x.ca', 'm@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=self.member)
        self.t = TalentProfile(user=self.member, province='AB', work_authorized=True)
        self.t.opt_in(); self.t.save()
        self.role = EmployerRole.objects.create(company='Acme', title='Bookkeeper', city='Red Deer')
        self.admin = User.objects.create_superuser('boss', 'boss@x.ca', 'pw')
        self.client.force_login(self.admin)

    def add_intro(self):
        return self.client.post(reverse('admin:talent_introduction_add'),
                                {'talent': self.t.pk, 'role': self.role.pk}, follow=True)

    def test_failed_email_is_visible_to_admin_and_member_and_can_be_resent(self):
        with patch('talent.emails.send_mail', side_effect=OSError('SMTP down')):
            r = self.add_intro()
        intro = Introduction.objects.get()
        self.assertIsNone(intro.email_sent_at)
        self.assertContains(r, "didn&#x27;t send")

        # The member still hears about it on their profile page
        self.client.force_login(self.member)
        page = self.client.get('/profile/')
        self.assertContains(page, 'Bookkeeper')
        self.assertContains(page, 'Waiting for your answer')

        # Email works again: admin resends
        self.client.force_login(self.admin)
        self.client.post(reverse('admin:talent_introduction_changelist'),
                         {'action': 'resend_request', '_selected_action': [intro.pk]}, follow=True)
        intro.refresh_from_db()
        self.assertIsNotNone(intro.email_sent_at)
        self.assertEqual(len(mail.outbox), 1)

    def test_successful_email_is_recorded(self):
        self.add_intro()
        self.assertIsNotNone(Introduction.objects.get().email_sent_at)
