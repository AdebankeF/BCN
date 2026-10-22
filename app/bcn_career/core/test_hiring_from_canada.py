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

    def test_left_out_employers_stay_out(self):
        names = {e[0] for e in EMPLOYERS}
        for name in ['Buffer', 'Doist', 'SafetyWing', 'Revolut', 'The Little Potato Company', 'IRC',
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
        self.assertIn('href="/careers/emerging/"', header)
        self.assertNotIn('/careers/resume-template/', header)
        self.assertNotIn('/careers/hiring-from-canada/', header)
        for url in ['/careers/emerging/', '/careers/hiring-from-canada/', '/careers/resume-template/']:
            html = self.client.get(url).content.decode()
            self.assertIn('aria-label="Explore careers"', html, url)
            self.assertIn('aria-current="page"', html, url)

    def test_in_sitemap(self):
        self.assertContains(self.client.get('/sitemap.xml'), '/careers/hiring-from-canada/')
