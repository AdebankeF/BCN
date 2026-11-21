"""Free tools (Banks, 2026-11-21): the resume check works without an account, and every title in
TITLE_EQUIVALENTS has a public "What's my job called in Canada?" page that leads into the career app."""
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from django.utils.html import escape

from . import throttle
from .normalize import TITLE_EQUIVALENTS, normalize_title
from .test_phase2_data import MediaTestCase, docx_bytes
from .test_resume_check import DOCX, GOOD
from .titles import display_name, entries

IP = '127.0.0.1'


class VisitorResumeCheckTests(MediaTestCase):
    def setUp(self):
        super().setUp()
        for name in ('resume-check-visitor-hour', 'resume-check-visitor-day'):
            throttle.reset(name, IP)
            self.addCleanup(throttle.reset, name, IP)

    def check(self, paragraphs):
        return self.client.post('/careers/resume-check/', {
            'resume': SimpleUploadedFile('cv.docx', docx_bytes(paragraphs), DOCX)})

    def test_page_is_public(self):
        r = self.client.get('/careers/resume-check/')
        self.assertContains(r, 'Check my resume')
        self.assertNotContains(r, 'My profile')

    def test_visitor_gets_feedback_and_a_way_into_the_app(self):
        r = self.check(GOOD.splitlines() + ['Date of birth: 1990'])
        self.assertContains(r, 'Take out your date of birth.')
        self.assertContains(r, 'See which roles this resume fits')
        self.assertContains(r, 'href="/signup/"')

    def test_visitor_limit(self):
        from .views import VISITOR_CHECKS_PER_HOUR
        for _ in range(VISITOR_CHECKS_PER_HOUR):
            self.assertEqual(self.check(['Ada']).status_code, 200)
        self.assertEqual(self.check(['Ada']).status_code, 429)

    def test_in_sitemap_and_not_blocked(self):
        self.assertContains(self.client.get('/sitemap.xml'), '/careers/resume-check/</loc>')
        robots = self.client.get('/robots.txt').content.decode()
        blocked = [line.split(': ', 1)[1] for line in robots.splitlines() if line.startswith('Disallow: ')]
        for path in ('/careers/resume-check/', '/careers/job-titles/', '/careers/job-titles/staff-accountant/'):
            self.assertFalse([b for b in blocked if path.startswith(b)], path)


class JobTitlePagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_every_title_has_a_page_with_a_way_into_the_app(self):
        self.assertEqual(len(entries()), len(TITLE_EQUIVALENTS))
        self.assertEqual(len({e['slug'] for e in entries()}), len(entries()))
        for e in entries():
            r = self.client.get(f"/careers/job-titles/{e['slug']}/")
            self.assertContains(r, escape(e['canadian_title']), msg_prefix=e['slug'])
            self.assertContains(r, 'href="/signup/"', msg_prefix=e['slug'])

    def test_every_title_matches_at_least_one_role(self):
        from .models import JobTitle
        known = set(JobTitle.objects.values_list('id', flat=True))
        for entry in TITLE_EQUIVALENTS:
            self.assertTrue(known & set(entry[2]), entry[0][0])

    def test_page_shows_note_and_roles(self):
        r = self.client.get('/careers/job-titles/licensed-vocational-nurse/')
        self.assertContains(r, 'Licensed vocational nurse in Canada')
        self.assertContains(r, 'a protected title in Canada that needs a provincial licence')
        self.assertContains(r, 'Roles it matches')

    def test_search_goes_to_the_page(self):
        r = self.client.get('/careers/job-titles/', {'q': 'Senior Staff Accountant'})
        self.assertRedirects(r, '/careers/job-titles/staff-accountant/')

    def test_unknown_title(self):
        r = self.client.get('/careers/job-titles/', {'q': 'Chief vibes officer'})
        self.assertContains(r, 'We don\'t have "Chief vibes officer" yet')

    def test_unknown_page_404(self):
        self.assertEqual(self.client.get('/careers/job-titles/nope/').status_code, 404)

    def test_all_titles_in_sitemap(self):
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('/careers/job-titles/</loc>', body)
        for e in entries():
            self.assertIn(f"/careers/job-titles/{e['slug']}/</loc>", body)

    def test_names_are_sentence_case(self):
        self.assertEqual(display_name('qa engineer'), 'QA engineer')
        self.assertEqual(display_name('ai governance and policy'), 'AI governance and policy')
        self.assertEqual(display_name('mlops engineer'), 'MLOps engineer')

    def test_no_figures_on_title_pages(self):
        for e in entries():
            body = self.client.get(f"/careers/job-titles/{e['slug']}/").content.decode()
            self.assertNotIn('$', body.split('<main')[-1].split('</main>')[0], e['slug'])

    def test_normalize_title_unchanged(self):
        self.assertEqual(normalize_title('Staff Accountant')['canadian_title'], TITLE_EQUIVALENTS[7][1])
        self.assertIsNone(normalize_title('Chief vibes officer'))
