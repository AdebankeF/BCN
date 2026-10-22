"""Security remediation plan, PR A: evidence that each fix works."""
import csv
import io
from datetime import timedelta
from unittest.mock import patch

from django.contrib.admin.sites import AdminSite
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import RequestFactory, TestCase, override_settings
from django.utils import timezone

from talent.admin import TalentProfileAdmin, export_csv
from talent.models import TalentProfile

from . import resume_parser
from .admin import NewsletterSubscriberAdmin, export_newsletter_csv
from .csv_safe import safe_cell, safe_row
from .models import GapReport, NewsletterSubscriber, Profile, ShareToken, SkillProfile


class CsvFormulaTests(TestCase):
    def test_formula_starts_are_quoted(self):
        for bad in ['=HYPERLINK("http://x")', '+1+1', '-2+3', '@SUM(A1)', '\tx', '\rx']:
            self.assertEqual(safe_cell(bad), "'" + bad)

    def test_normal_values_unchanged(self):
        self.assertEqual(safe_row(['Ada', 'a@x.ca', 7, None, '']), ['Ada', 'a@x.ca', 7, None, ''])

    def test_talent_export_escapes_names(self):
        u = User.objects.create_user('t@x.ca', 't@x.ca', 'longpass-123', first_name='=cmd|calc')
        TalentProfile.objects.create(user=u, opted_in=True, province='AB',
                                     last_confirmed_at=timezone.now())
        resp = export_csv(TalentProfileAdmin(TalentProfile, AdminSite()), None,
                          TalentProfile.objects.all())
        rows = list(csv.reader(io.StringIO(resp.content.decode())))
        self.assertEqual(rows[1][1], "'=cmd|calc")

    def test_newsletter_export_escapes_names(self):
        u = User.objects.create_user('n@x.ca', 'n@x.ca', 'longpass-123', first_name='@SUM(1)')
        NewsletterSubscriber.objects.create(user=u, email='n@x.ca', consent_text='yes', source='signup',
                                           consented_at=timezone.now())
        resp = export_newsletter_csv(NewsletterSubscriberAdmin(NewsletterSubscriber, AdminSite()),
                                     None, NewsletterSubscriber.objects.all())
        rows = list(csv.reader(io.StringIO(resp.content.decode())))
        self.assertEqual(rows[1][1], "'@SUM(1)")


class AdminLoginLimitTests(TestCase):
    def setUp(self):
        cache.clear()
        User.objects.create_superuser('boss', 'boss@x.ca', 'right-pass-123')

    def tearDown(self):
        cache.clear()

    def _try(self, password, username='boss'):
        return self.client.post('/admin/login/', {'username': username, 'password': password,
                                                  'next': '/admin/'})

    def test_locks_after_five_wrong_passwords_and_emails_alert(self):
        for _ in range(5):
            self.assertEqual(self._try('wrong').status_code, 200)
        self.assertEqual(self._try('right-pass-123').status_code, 429)  # even the right one
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('admin login locked', mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, ['info@blackcatalystnetwork.ca'])

    def test_right_password_logs_in_and_resets_count(self):
        for _ in range(4):
            self._try('wrong')
        self.assertEqual(self._try('right-pass-123').status_code, 302)
        self.client.logout()
        for _ in range(4):
            self._try('wrong')
        self.assertEqual(self._try('right-pass-123').status_code, 302)

    def test_per_ip_limit_covers_many_usernames(self):
        for i in range(10):
            self._try('wrong', username=f'guess{i}')
        self.assertEqual(self._try('right-pass-123').status_code, 429)


class ShareLinkHardeningTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('s@x.ca', 's@x.ca', 'longpass-123', first_name='Ada')
        Profile.objects.create(user=self.u)
        sp = SkillProfile.objects.create(user=self.u, source='manual_entry', extracted_skills=['Excel'])
        self.gr = GapReport.objects.create(user=self.u, skill_profile=sp, results=[
            dict(job_title='AML Analyst', score=82, band='strong')])

    def test_new_links_are_long_and_random(self):
        self.client.force_login(self.u)
        s = self.client.session
        s['gap_report_id'] = str(self.gr.id)
        s.save()
        url = self.client.post('/results/share-link/').json()['url']
        token = url.rstrip('/').rsplit('/', 1)[-1]
        self.assertGreaterEqual(len(token), 4 + 43)  # bcn- + 256 bits
        self.assertEqual(self.client.get(f'/results/{token}/').status_code, 200)

    def test_share_page_is_noindex(self):
        ShareToken.objects.create(user=self.u, gap_report=self.gr, token='bcn-' + 'a' * 43)
        r = self.client.get('/results/bcn-' + 'a' * 43 + '/')
        self.assertEqual(r['X-Robots-Tag'], 'noindex, nofollow')

    def test_link_expires_after_30_days(self):
        st = ShareToken.objects.create(user=self.u, gap_report=self.gr, token='bcn-' + 'b' * 43)
        ShareToken.objects.filter(pk=st.pk).update(created_at=timezone.now() - timedelta(days=31))
        self.assertEqual(self.client.get('/results/bcn-' + 'b' * 43 + '/').status_code, 404)

    def test_expired_link_is_replaced_when_member_shares_again(self):
        st = ShareToken.objects.create(user=self.u, gap_report=self.gr, token='bcn-' + 'c' * 43)
        ShareToken.objects.filter(pk=st.pk).update(created_at=timezone.now() - timedelta(days=31))
        self.client.force_login(self.u)
        s = self.client.session
        s['gap_report_id'] = str(self.gr.id)
        s.save()
        url = self.client.post('/results/share-link/').json()['url']
        self.assertNotIn('c' * 43, url)


class UploadLimitTests(TestCase):
    def setUp(self):
        cache.clear()
        self.u = User.objects.create_user('u@x.ca', 'u@x.ca', 'longpass-123', first_name='Ada')
        Profile.objects.create(user=self.u, target_sectors=['finance'])
        self.client.force_login(self.u)

    def tearDown(self):
        cache.clear()

    def test_eleventh_upload_in_an_hour_is_refused(self):
        for _ in range(10):
            f = SimpleUploadedFile('r.txt', b'not a resume', content_type='text/plain')
            self.client.post('/resume/', {'mode': 'upload', 'resume': f})
        f = SimpleUploadedFile('r.txt', b'not a resume', content_type='text/plain')
        r = self.client.post('/resume/', {'mode': 'upload', 'resume': f})
        self.assertEqual(r.status_code, 429)

    def test_pdf_reader_stops_at_page_cap(self):
        pages = []

        class Page:
            def extract_text(self):
                pages.append(1)
                return 'x'

        class Pdf:
            def __init__(self):
                self.pages = [Page() for _ in range(500)]

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        with patch.object(resume_parser, 'PDF_READY', True), \
                patch.object(resume_parser, 'pdfplumber', create=True) as plumber:
            plumber.open.return_value = Pdf()
            resume_parser.extract_text_from_pdf(io.BytesIO(b'%PDF'))
        self.assertEqual(len(pages), resume_parser.MAX_PDF_PAGES)


class SignupLimitTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def _signup(self, i):
        return self.client.post('/signup/', {
            'name': 'Ada Obi', 'email': f'new{i}@x.ca', 'city': 'Calgary', 'country': 'Canada',
            'password': 'longpass-123', 'consent': 'on', 'age_confirm': '1'})

    @patch('core.views.SIGNUPS_PER_IP_PER_HOUR', 3)
    def test_signups_per_network_are_capped(self):
        for i in range(3):
            self.assertEqual(self._signup(i).status_code, 302)
            self.client.logout()
        r = self._signup(99)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Too many new accounts')
        self.assertFalse(User.objects.filter(email='new99@x.ca').exists())


class DirectoryTests(TestCase):
    def setUp(self):
        self.me = User.objects.create_user('me@x.ca', 'me@x.ca', 'longpass-123', first_name='Me')
        Profile.objects.create(user=self.me)
        for i in range(30):
            u = User.objects.create_user(f'secret{i}@x.ca', f'secret{i}@x.ca', 'longpass-123')
            Profile.objects.create(user=u, show_in_directory=True)
        self.client.force_login(self.me)

    def test_directory_is_paged(self):
        r = self.client.get('/network/')
        self.assertEqual(len(r.context['members']), 24)
        self.assertContains(r, 'Page 1 of 2')
        self.assertEqual(len(self.client.get('/network/?page=2').context['members']), 6)

    def test_no_first_name_never_shows_email_part(self):
        html = self.client.get('/network/').content.decode()
        self.assertNotIn('secret1', html)
        self.assertIn('A BCN member', html)


class HeaderAndSettingsTests(TestCase):
    def test_permissions_policy_header(self):
        r = self.client.get('/')
        self.assertIn('camera=()', r['Permissions-Policy'])

    def test_unused_keys_removed(self):
        from django.conf import settings
        for name in ('ANTHROPIC_API_KEY', 'STRIPE_PUBLISHABLE_KEY', 'STRIPE_SECRET_KEY'):
            self.assertFalse(hasattr(settings, name), name)
