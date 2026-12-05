import csv
import io
from unittest.mock import patch

from django.contrib.admin.sites import AdminSite
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings

from . import newsletter
from .admin import NewsletterSubscriberAdmin, export_newsletter_csv
from .models import NEWSLETTER_CONSENT_TEXT, GapReport, NewsletterSubscriber, Profile, SkillProfile

ROW = {'sector': 'finance', 'tier': 1, 'core_matched': ['Excel'], 'total_core': 4,
       'core_missing': ['FINTRAC knowledge', 'KYC', 'Case writing', 'SQL'],
       'supporting_missing': [], 'cert_capped': False, 'missing_certifications': [],
       'terminology_note': '', 'special_warning': '',
       'recommended_actions': ['Take the FINTRAC course', 'Join an AML meetup']}


@override_settings(SITE_URL='https://careers.example.ca')
class EmailReportTests(TestCase):
    def setUp(self):
        cache.clear()
        jobbank = patch('core.views.jb_search', return_value=[])  # no network in tests
        jobbank.start()
        self.addCleanup(jobbank.stop)
        self.u = User.objects.create_user('ada@x.ca', 'ada@x.ca', 'Longpass123!', first_name='Ada')
        Profile.objects.create(user=self.u, city='Calgary', country='Canada', target_sectors=['finance'])
        sp = SkillProfile.objects.create(user=self.u, source='resume_upload', extracted_skills=['Excel'],
                                         resume_file='resumes/secret-resume.pdf')
        GapReport.objects.create(user=self.u, skill_profile=sp, results=[
            dict(ROW, job_title='AML Analyst', score=84, band='strong'),
            dict(ROW, job_title='Business Analyst', score=63, band='close'),
            dict(ROW, job_title='Actuary', score=30, band='not_shown'),
        ])
        self.client.force_login(self.u)

    def test_newsletter_box_starts_unticked(self):
        html = self.client.get('/results/').content.decode()
        self.assertIn('Email me my report', html)
        self.assertIn(NEWSLETTER_CONSENT_TEXT, html)
        box = html[html.index('name="newsletter"') - 20:html.index('name="newsletter"') + 120]
        self.assertNotIn('checked', box)

    def test_report_sends_without_opting_in(self):
        r = self.client.post('/results/email/')
        self.assertRedirects(r, '/results/', fetch_redirect_response=False)
        self.assertEqual(len(mail.outbox), 1)
        m = mail.outbox[0]
        self.assertEqual(m.to, ['ada@x.ca'])
        self.assertFalse(NewsletterSubscriber.objects.exists())
        body = m.body
        for expected in ['Hi Ada', 'AML Analyst: 84%', 'Business Analyst: 63%',
                         'FINTRAC knowledge', 'Take the FINTRAC course',
                         'https://careers.example.ca/results/',
                         '600 1st Ave, Ste 330 PMB 92768, Seattle, WA 98104-2246',
                         'info@blackcatalystnetwork.ca']:
            self.assertIn(expected, body)
        self.assertNotIn('Actuary', body)  # below 50%, not on the results as a match
        self.assertNotIn('Unsubscribe', body)

    def test_resume_never_attached(self):
        self.client.post('/results/email/', {'newsletter': 'on'})
        m = mail.outbox[0]
        self.assertEqual(m.attachments, [])
        self.assertNotIn('secret-resume', m.body)

    def test_consent_recorded_only_when_ticked(self):
        self.client.post('/results/email/')
        self.assertFalse(NewsletterSubscriber.objects.exists())
        self.client.post('/results/email/', {'newsletter': 'on'})
        sub = NewsletterSubscriber.objects.get(user=self.u)
        self.assertEqual(sub.email, 'ada@x.ca')
        self.assertEqual(sub.consent_text, NEWSLETTER_CONSENT_TEXT)
        self.assertEqual(sub.source, 'career app – email report')
        self.assertIsNotNone(sub.consented_at)
        self.assertIsNone(sub.unsubscribed_at)
        self.assertEqual(len(mail.outbox), 2)  # the report went out both times
        self.assertIn('Unsubscribe from the BCN newsletter', mail.outbox[1].body)

    def test_subscribed_member_is_not_asked_again(self):
        newsletter.subscribe(self.u, newsletter.SOURCE_EMAIL_REPORT)
        html = self.client.get('/results/').content.decode()
        self.assertNotIn('name="newsletter"', html)

    def test_get_does_not_send(self):
        self.assertEqual(self.client.get('/results/email/').status_code, 302)  # back to results, not a blank page
        self.assertEqual(len(mail.outbox), 0)

    def test_signed_out_cannot_send(self):
        self.client.logout()
        self.client.post('/results/email/')
        self.assertEqual(len(mail.outbox), 0)

    def test_rate_limited(self):
        for _ in range(7):
            self.client.post('/results/email/')
        self.assertEqual(len(mail.outbox), 5)

    def test_send_failure_shows_message(self):
        with override_settings(EMAIL_BACKEND='core.test_email_report.BrokenBackend'):
            with self.assertLogs('core.views', 'ERROR'):
                r = self.client.post('/results/email/', follow=True)
        self.assertContains(r, "couldn&#x27;t send the email")


class BrokenBackend:
    def __init__(self, *a, **k):
        pass

    def send_messages(self, messages):
        raise RuntimeError('down')


@override_settings(SITE_URL='https://careers.example.ca')
class UnsubscribeTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('bo@x.ca', 'bo@x.ca', 'Longpass123!', first_name='Bo')
        Profile.objects.create(user=self.u, city='Calgary', country='Canada')
        newsletter.subscribe(self.u, newsletter.SOURCE_EMAIL_REPORT)

    def test_unsubscribe_from_profile(self):
        self.client.force_login(self.u)
        self.assertContains(self.client.get('/profile/'), 'Unsubscribe from the newsletter')
        self.client.post('/profile/', {'section': 'newsletter'})
        self.assertFalse(newsletter.is_subscribed(self.u))
        sub = NewsletterSubscriber.objects.get(user=self.u)
        self.assertIsNotNone(sub.unsubscribed_at)
        self.assertEqual(sub.consent_text, NEWSLETTER_CONSENT_TEXT)  # consent record kept

    def test_resubscribe_from_profile(self):
        newsletter.unsubscribe(self.u)
        self.client.force_login(self.u)
        self.client.post('/profile/', {'section': 'newsletter', 'newsletter': 'on'})
        sub = NewsletterSubscriber.objects.get(user=self.u)
        self.assertIsNone(sub.unsubscribed_at)
        self.assertEqual(sub.source, 'career app – profile page')

    def test_email_link_unsubscribes_without_sign_in(self):
        link = newsletter.unsubscribe_link(self.u)
        self.assertIn(link, newsletter.newsletter_footer(self.u))
        path = link.removeprefix('https://careers.example.ca')
        r = self.client.get(path)
        self.assertContains(r, 'Unsubscribe from the BCN newsletter?')
        self.assertTrue(newsletter.is_subscribed(self.u))  # opening the link alone changes nothing
        r = self.client.post(path)
        self.assertContains(r, "unsubscribed from the BCN newsletter")
        self.assertFalse(newsletter.is_subscribed(self.u))

    def test_tampered_link_is_404(self):
        self.assertEqual(self.client.post('/newsletter/unsubscribe/bad-token/').status_code, 404)
        self.assertTrue(newsletter.is_subscribed(self.u))

    def test_footer_has_address_and_contact(self):
        footer = newsletter.newsletter_footer(self.u)
        self.assertIn('600 1st Ave, Ste 330 PMB 92768, Seattle, WA 98104-2246', footer)
        self.assertIn('info@blackcatalystnetwork.ca', footer)

    def test_account_deletion_removes_record(self):
        from .accounts import delete_member
        delete_member(self.u)
        self.assertFalse(NewsletterSubscriber.objects.exists())


class NewsletterExportTests(TestCase):
    def test_csv_has_consent_columns(self):
        a = User.objects.create_user('a@x.ca', 'a@x.ca', 'Longpass123!', first_name='Ada')
        b = User.objects.create_user('b@x.ca', 'b@x.ca', 'Longpass123!', first_name='Bo')
        newsletter.subscribe(a, newsletter.SOURCE_EMAIL_REPORT)
        newsletter.subscribe(b, newsletter.SOURCE_EMAIL_REPORT)
        newsletter.unsubscribe(b)
        ma = NewsletterSubscriberAdmin(NewsletterSubscriber, AdminSite())
        resp = export_newsletter_csv(ma, None, NewsletterSubscriber.objects.order_by('email'))
        rows = list(csv.reader(io.StringIO(resp.content.decode())))
        self.assertEqual(rows[0], ['email', 'first_name', 'consented_at', 'consent_text',
                                   'source', 'unsubscribed', 'unsubscribed_at'])
        self.assertEqual(rows[1][:2], ['a@x.ca', 'Ada'])
        self.assertEqual(rows[1][3:6], [NEWSLETTER_CONSENT_TEXT, 'career app – email report', 'no'])
        self.assertEqual(rows[2][5], 'yes')
        self.assertTrue(rows[2][6])
