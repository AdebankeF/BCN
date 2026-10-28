from django.test import TestCase

from .views import LEGAL_UPDATED, PRIVACY_UPDATED


class LegalPagesTests(TestCase):
    """Privacy policy and Terms of use: public, linked from sign-up and the footer."""

    def test_pages_open_without_login(self):
        for url, heading, updated in (('/privacy/', 'Privacy policy', PRIVACY_UPDATED),
                                      ('/terms/', 'Terms of use', LEGAL_UPDATED)):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertContains(r, f'<h1>{heading}</h1>', html=False)
            self.assertContains(r, f'Last updated: {updated}')

    def test_signup_checkbox_links_open_in_new_tab(self):
        r = self.client.get('/signup/')
        self.assertNotContains(r, 'href="#"')
        self.assertContains(r, 'href="/privacy/" target="_blank" rel="noopener"')
        self.assertContains(r, 'href="/terms/" target="_blank" rel="noopener"')

    def test_footer_links_on_every_page(self):
        r = self.client.get('/')
        self.assertContains(r, 'href="/privacy/"')
        self.assertContains(r, 'href="/terms/"')

    def test_privacy_covers_contact_storage_and_regulator(self):
        r = self.client.get('/privacy/')
        for text in ('Black Catalyst Network Inc.', 'Privacy Officer', 'info@blackcatalystnetwork.ca',
                     'PIPA', 'PIPEDA',
                     'We never sell your data', 'DigitalOcean', 'Zoho ZeptoMail',
                     'stored in Canada', '6 months', 'oipc.ab.ca', '18 and over',
                     'Social Insurance Number'):
            self.assertContains(r, text)

    def test_terms_key_wording(self):
        r = self.client.get('/terms/')
        for text in ('Community referrals, no vouching, no guarantees.',
                     'candidates never pay', 'automated estimates',
                     'immigration, legal or financial advice', 'laws of Alberta'):
            self.assertContains(r, text)

    def test_no_employer_guarantee_licence_or_placement_claims(self):
        for url in ('/privacy/', '/terms/'):
            body = self.client.get(url).content.decode().lower()
            # Banks, 2026-10-21: no home address on the legal pages
            self.assertNotIn('belvedere', body, url)
            for banned in ('replacement guarantee', '90-day replacement', 'licence number', 'license number', 'placement', 'placed'):
                self.assertNotIn(banned, body, f'{banned!r} on {url}')
