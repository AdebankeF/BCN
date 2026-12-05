from django.test import SimpleTestCase, override_settings

from .context_processors import website_links


class WebsiteLinksTests(SimpleTestCase):
    @override_settings(NEW_WEBSITE_LIVE=True, WEBSITE_URL='https://blackcatalystnetwork.ca')
    def test_footer_skips_the_hidden_employers_page(self):
        # For employers is off the website until the business plan is final (Banks, 2026-12-05).
        hrefs = [href for href, _ in website_links()]
        self.assertNotIn('https://blackcatalystnetwork.ca/employers/', hrefs)
        self.assertIn('https://blackcatalystnetwork.ca/contact/', hrefs)
