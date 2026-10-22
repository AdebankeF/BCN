import re

from django.core.management import call_command
from django.test import TestCase, override_settings

from .emerging import SOURCES


@override_settings(SITE_URL='https://careers.example.ca')
class A11yAndShareTests(TestCase):
    """Tester report, 2026-10-22: BC-03, BC-06, BC-07, and a share button on the public page."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def setUp(self):
        self.html = self.client.get('/careers/emerging/').content.decode()

    def test_bls_label_matches_the_release_the_link_serves(self):
        self.assertEqual(SOURCES['bls'][0], 'US Bureau of Labor Statistics, Employment Projections 2025-35')
        self.assertNotIn('2024-34', self.html)

    def test_logo_link_has_a_name(self):
        # The logo stays in the app (Banks, 2026-10-22); the main site is linked in the footer
        self.assertIn('href="/" class="flex items-center gap-2.5 shrink-0" '
                      'aria-label="BCN careers home"', self.html)
        self.assertIn('href="https://blackcatalystnetwork.ca" class="hover:underline"', self.html)

    def test_skip_link_goes_to_main(self):
        self.assertIn('<a href="#main"', self.html)
        self.assertLess(self.html.index('Skip to main content'), self.html.index('<header'))
        self.assertIn('<main id="main"', self.html)

    def test_every_new_tab_link_says_so(self):
        for page in ('/careers/emerging/', '/privacy/', '/signup/'):
            html = self.client.get(page).content.decode()
            links = re.findall(r'<a [^>]*target="_blank"[^>]*>.*?</a>', html, re.S)
            self.assertTrue(links, page)
            for link in links:
                self.assertIn('(opens in new tab)', link, page)

    def test_share_buttons(self):
        url = 'https%3A%2F%2Fcareers.example.ca%2Fcareers%2Femerging%2F'
        self.assertIn('data-share-url="https://careers.example.ca/careers/emerging/"', self.html)
        self.assertIn(f'linkedin.com/sharing/share-offsite/?url={url}', self.html)
        self.assertIn(f'wa.me/?text=Emerging%20careers', self.html)
        self.assertIn(url, self.html)
        self.assertIn('Copy link', self.html)
        self.assertEqual(self.html.count('js/share.js'), 1)

    def test_share_script_has_no_inline_handlers(self):
        box = self.html[self.html.index('data-share '):]
        self.assertNotIn('onclick', box[:box.index('data-share-status')])
