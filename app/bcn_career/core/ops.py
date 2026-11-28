"""Knowing when the live site breaks (system design check, 2026-10-26).

- `healthz`: a page an uptime monitor checks every few minutes. It answers
  "ok" only when the app can reach its database.
- Server errors are emailed to ERROR_ALERT_EMAIL (settings.LOGGING), at most
  one email per kind of error every 15 minutes and 20 an hour in all, with every
  form value and private link hidden.
- Nightly jobs that fail email the same address (deploy/run_job.sh).
"""
import hashlib
import logging
import re

from django.core.cache import cache
from django.db import connection
from django.http import HttpResponse
from django.views.debug import SafeExceptionReporterFilter
from django.utils.log import AdminEmailHandler
from django.views.decorators.cache import never_cache

from . import throttle

ALERT_GAP_SECONDS = 15 * 60


@never_cache
def healthz(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
    except Exception:
        return HttpResponse('database unreachable', status=503, content_type='text/plain')
    return HttpResponse('ok', content_type='text/plain')


class HideAllFormValues(SafeExceptionReporterFilter):
    """Error emails show which form fields were sent, never what was typed in them.

    Members type passwords, emails and resume details; none of it belongs in an inbox.
    Cookies and secret-looking settings are already hidden by Django's own filter.
    """

    def get_post_parameters(self, request):
        if request is None:
            return {}
        return {key: self.cleansed_substitute for key in request.POST}


# Pages whose addresses carry a private token: a reset link, a share link, an email answer link
_TOKEN_PATH = re.compile(
    r'(/(?:reset/[^/\s\'"]+|confirm-email|results(?!/(?:add-skills|email|share-link)/)|talent/intro'
    r'|talent/reconfirm|newsletter/unsubscribe|feedback/stop)/)[^/\s\'"]+')
ALERTS_PER_HOUR = 20


def hide_tokens(text):
    """Blank the private part of token links, so an error email never carries a working link."""
    return _TOKEN_PATH.sub(r'\1[hidden]', text)


def _kind(record):
    """What counts as "the same error": the page's view (not its exact address) and the exception type.
    Keying on the address let one broken page with changing links send an email per request."""
    exc_type = record.exc_info[0].__name__ if record.exc_info and record.exc_info[0] else ''
    request = getattr(record, 'request', None)
    match = getattr(request, 'resolver_match', None)
    if match:
        where = match.view_name
    else:
        where = re.sub(r'/[^/\s]*\d[^/\s]*', '/*', hide_tokens(record.getMessage()[:200]))
    return f'{record.name}|{where}|{exc_type}'


def one_alert_per_gap(record):
    """Logging filter: one email per kind of error every 15 minutes, and at most
    ALERTS_PER_HOUR emails an hour in all, so the inbox and ZeptoMail credits can't be flooded."""
    key = 'error-alert:' + hashlib.sha256(_kind(record).encode()).hexdigest()[:32]
    try:
        if not cache.add(key, 1, ALERT_GAP_SECONDS):
            return False
        return throttle.hit('error-alerts', 'site', 60 * 60) <= ALERTS_PER_HOUR
    except Exception:
        return True


class OneAlertPerGap(logging.Filter):
    """one_alert_per_gap as a logging filter, so settings.LOGGING can name it by its dotted path."""

    def filter(self, record):
        return one_alert_per_gap(record)


class TokenSafeAdminEmailHandler(AdminEmailHandler):
    """Django's error email, with private token links blanked in the subject and body."""

    def send_mail(self, subject, message, *args, **kwargs):
        if kwargs.get('html_message'):
            kwargs['html_message'] = hide_tokens(kwargs['html_message'])
        super().send_mail(hide_tokens(subject), hide_tokens(message), *args, **kwargs)
