from io import StringIO
from unittest import mock

import requests
from django.core.management import call_command
from django.test import SimpleTestCase

from . import link_check
from .link_check import BLOCKED, DEAD, MOVED, OK, check_url, public_links


def fake_get(status=200, html='<title>Careers</title><h1>Open roles</h1>', final_url=None):
    def get(url, **kwargs):
        r = mock.Mock(status_code=status, text=html, url=final_url or url)
        return r
    return get


class LinkCheckTests(SimpleTestCase):
    """Dead careers links (Banks, 2026-10-22: Grafana, Dropbox and The Humane League pages were 404)."""

    def test_working_page(self):
        self.assertEqual(check_url('https://example.com/careers', fake_get())[0], OK)

    def test_404_is_dead(self):
        self.assertEqual(check_url('https://example.com/jobs', fake_get(404)), (DEAD, '404'))

    def test_not_found_page_that_answers_200_is_dead(self):
        for html in ['<title>Page not found | Acme</title>', '<h1>We can’t find this page</h1>',
                     '<h2>404</h2><h1>Sorry, that page could not be found.</h1>']:
            self.assertEqual(check_url('https://example.com/careers', fake_get(html=html))[0], DEAD, html)

    def test_bot_wall_is_blocked_not_dead(self):
        for status in (403, 429):
            self.assertEqual(check_url('https://example.com/careers', fake_get(status))[0], BLOCKED)

    def test_redirect_to_homepage_is_moved(self):
        get = fake_get(final_url='https://example.com/')
        self.assertEqual(check_url('https://example.com/careers', get)[0], MOVED)
        self.assertEqual(check_url('https://careers.example.com/', fake_get())[0], OK)

    def test_unreachable_is_dead(self):
        def get(url, **kwargs):
            raise requests.ConnectionError('no route')
        self.assertEqual(check_url('https://example.com/careers', get)[0], DEAD)

    def test_slow_site_is_blocked_not_dead(self):
        def get(url, **kwargs):
            raise requests.ReadTimeout('slow')
        self.assertEqual(check_url('https://example.com/careers', get)[0], BLOCKED)

    def test_sends_browser_headers(self):
        get = mock.Mock(side_effect=fake_get())
        check_url('https://example.com/careers', get)
        self.assertIn('Chrome', get.call_args.kwargs['headers']['User-Agent'])

    def test_covers_every_public_link(self):
        from .emerging import SOURCES
        from .employers import BOARDS, EMPLOYERS
        urls = {link[2] for link in public_links()}
        for url in [e[4] for e in EMPLOYERS] + [b[1] for b in BOARDS] + [s[1] for s in SOURCES.values()]:
            self.assertIn(url, urls)

    def test_known_dead_links_are_gone(self):
        urls = {link[2] for link in public_links()}
        for dead in ['https://grafana.com/about/careers/', 'https://www.dropbox.com/jobs',
                     'https://thehumaneleague.org/careers']:
            self.assertNotIn(dead, urls)

    def test_command_lists_problems_and_fails_on_dead(self):
        links = [('Job boards', 'Good', 'https://good.example/jobs'), ('Job boards', 'Gone', 'https://gone.example/jobs')]

        def get(url, **kwargs):
            return fake_get(404 if 'gone' in url else 200)(url)
        out = StringIO()
        with mock.patch.object(link_check, 'public_links', return_value=links), \
                mock.patch.object(link_check.requests, 'get', get):
            with self.assertRaises(SystemExit):
                call_command('check_links', stdout=out)
        self.assertIn('DEAD    Job boards: Gone', out.getvalue())
        self.assertNotIn('Good', out.getvalue())
        self.assertIn('1 working, 1 dead', out.getvalue())
