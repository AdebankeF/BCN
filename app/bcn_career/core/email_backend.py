"""Send email through Zoho ZeptoMail's web API.

DigitalOcean blocks outgoing SMTP (ports 587 and 465) on every Droplet, so the
live site can't use Zoho Mail's SMTP server. ZeptoMail takes the same email
over HTTPS instead. Set ZEPTOMAIL_TOKEN (and ZEPTOMAIL_API_URL if the account
is not on zeptomail.com) in .env to switch it on.
"""
import logging
from email.utils import getaddresses, parseaddr

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

log = logging.getLogger(__name__)


def _addresses(values):
    return [{'email_address': {'address': addr, 'name': name or addr}}
            for name, addr in getaddresses(values) if addr]


class ZeptoMailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages:
            try:
                self._send(message)
                sent += 1
            except Exception:
                if not self.fail_silently:
                    raise
                log.exception('ZeptoMail could not send "%s"', message.subject)
        return sent

    def _send(self, message):
        name, address = parseaddr(message.from_email)
        payload = {
            'from': {'address': address, 'name': name or address},
            'to': _addresses(message.to),
            'subject': message.subject,
            'textbody': message.body,
        }
        if message.cc:
            payload['cc'] = _addresses(message.cc)
        if message.bcc:
            payload['bcc'] = _addresses(message.bcc)
        if message.reply_to:
            payload['reply_to'] = [{'address': a, 'name': n or a}
                                   for n, a in getaddresses(message.reply_to) if a]
        for content, mimetype in getattr(message, 'alternatives', []):
            if mimetype == 'text/html':
                payload['htmlbody'] = content
        # Accept the token as ZeptoMail's copy button gives it, prefix and all.
        token = settings.ZEPTOMAIL_TOKEN.strip().removeprefix('Zoho-enczapikey').strip()
        response = requests.post(
            settings.ZEPTOMAIL_API_URL, json=payload, timeout=15,
            headers={'Authorization': f'Zoho-enczapikey {token}',
                     'Accept': 'application/json'})
        if response.status_code >= 300:
            raise RuntimeError(f'ZeptoMail refused the email ({response.status_code}): {response.text[:300]}')
