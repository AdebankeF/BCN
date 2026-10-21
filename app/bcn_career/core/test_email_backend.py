from unittest.mock import patch

from django.core import mail
from django.core.mail import EmailMultiAlternatives
from django.test import TestCase, override_settings

ZEPTO = dict(EMAIL_BACKEND='core.email_backend.ZeptoMailBackend', ZEPTOMAIL_TOKEN='tok123',
             ZEPTOMAIL_API_URL='https://api.zeptomail.ca/v1.1/email')


class FakeResponse:
    def __init__(self, status, text='{}'):
        self.status_code, self.text = status, text


@override_settings(**ZEPTO)
class ZeptoMailBackendTests(TestCase):
    @patch('core.email_backend.requests.post', return_value=FakeResponse(201))
    def test_sends_over_https_with_token(self, post):
        sent = mail.send_mail('Hello', 'Plain body', 'BCN Talent <info@blackcatalystnetwork.ca>',
                              ['Ada <ada@example.com>'])
        self.assertEqual(sent, 1)
        url = post.call_args.args[0]
        kwargs = post.call_args.kwargs
        self.assertEqual(url, 'https://api.zeptomail.ca/v1.1/email')
        self.assertEqual(kwargs['headers']['Authorization'], 'Zoho-enczapikey tok123')
        body = kwargs['json']
        self.assertEqual(body['from'], {'address': 'info@blackcatalystnetwork.ca', 'name': 'BCN Talent'})
        self.assertEqual(body['to'], [{'email_address': {'address': 'ada@example.com', 'name': 'Ada'}}])
        self.assertEqual(body['subject'], 'Hello')
        self.assertEqual(body['textbody'], 'Plain body')

    @override_settings(ZEPTOMAIL_TOKEN='Zoho-enczapikey tok123 ')
    @patch('core.email_backend.requests.post', return_value=FakeResponse(201))
    def test_token_pasted_with_prefix_still_works(self, post):
        mail.send_mail('Hi', 'b', 'info@blackcatalystnetwork.ca', ['a@example.com'])
        self.assertEqual(post.call_args.kwargs['headers']['Authorization'], 'Zoho-enczapikey tok123')

    @patch('core.email_backend.requests.post', return_value=FakeResponse(201))
    def test_html_alternative_is_included(self, post):
        m = EmailMultiAlternatives('Hi', 'text', 'info@blackcatalystnetwork.ca', ['a@example.com'])
        m.attach_alternative('<p>html</p>', 'text/html')
        m.send()
        self.assertEqual(post.call_args.kwargs['json']['htmlbody'], '<p>html</p>')

    @patch('core.email_backend.requests.post', return_value=FakeResponse(401, 'bad token'))
    def test_refusal_raises_so_callers_can_log_it(self, post):
        with self.assertRaises(RuntimeError):
            mail.send_mail('Hi', 'x', 'info@blackcatalystnetwork.ca', ['a@example.com'])

    @patch('core.email_backend.requests.post', return_value=FakeResponse(500))
    def test_fail_silently_returns_zero(self, post):
        self.assertEqual(mail.send_mail('Hi', 'x', 'info@blackcatalystnetwork.ca',
                                        ['a@example.com'], fail_silently=True), 0)
