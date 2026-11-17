import re

from django.test import TestCase

from .employers import BOARDS, EMPLOYERS, MODELS


class HiringFromCanadaTests(TestCase):
    """Who's hiring from Canada (Banks, 2026-10-23), from the global employer scan."""

    def test_page_is_public_and_grouped(self):
        r = self.client.get('/careers/hiring-from-canada/')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        for _, label, _ in MODELS:
            self.assertIn(label, html)
        for e in EMPLOYERS:
            self.assertIn(e[4], html)
        self.assertIn('You need the right to work in Canada now', html)
        self.assertIn('International employers hiring from Canada', html)
        for name in ['National Bank of Canada', 'OpenText', 'CharityVillage']:
            self.assertNotIn(name, html)

    def test_left_out_employers_stay_out(self):
        names = {e[0] for e in EMPLOYERS}
        # International only (Banks, 2026-10-23): Canadian employers are kept aside, not shown
        from .employers import CANADIAN_EMPLOYERS
        for name in [e[0] for e in CANADIAN_EMPLOYERS] + ['Buffer', 'Doist', 'SafetyWing', 'Revolut', 'IRC',
                     'Relief International', 'Oscar Health', 'Western Financial Group']:
            self.assertNotIn(name, names)

    def test_no_salaries_or_percentages(self):
        for e in EMPLOYERS:
            self.assertIsNone(re.search(r'\$|\d+ ?%|\d{2,},\d{3}', e[5]), e[0])
        for b in BOARDS:
            self.assertIsNone(re.search(r'\$|\d+ ?%', b[2]), b[0])

    def test_every_entry_is_well_formed(self):
        for name, model, nonprofit, fields, url, catch in EMPLOYERS:
            self.assertIn(model, {m[0] for m in MODELS}, name)
            self.assertTrue(url.startswith('http'), name)
            self.assertTrue(fields and catch, name)

    def test_one_explore_link_in_header_and_tabs_on_each_page(self):
        home = self.client.get('/').content.decode()
        header = home[home.index('<header'):home.index('</header>')]
        # Banks, 2026-11-17: Hiring across Canada replaced Emerging as the first tab
        self.assertIn('href="/careers/hiring-across-canada/"', header)
        self.assertNotIn('/careers/resume-template/', header)
        self.assertNotIn('/careers/hiring-from-canada/', header)
        for url in ['/careers/hiring-across-canada/', '/careers/hiring-from-canada/', '/careers/resume-template/']:
            html = self.client.get(url).content.decode()
            self.assertIn('aria-label="Explore careers"', html, url)
            self.assertIn('aria-current="page"', html, url)

    def test_share_buttons_near_the_top_and_bottom(self):
        # Banks, 2026-10-23: the bottom row alone was easy to miss on long pages
        for url in ['/careers/hiring-from-canada/', '/careers/resume-template/']:
            self.assertEqual(self.client.get(url).content.decode().count('data-share-url='), 2, url)

    def test_in_sitemap(self):
        self.assertContains(self.client.get('/sitemap.xml'), '/careers/hiring-from-canada/')
