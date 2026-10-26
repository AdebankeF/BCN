"""Knowing when the live site breaks (system design check, 2026-10-26).

- `healthz`: a page an uptime monitor checks every few minutes. It answers
  "ok" only when the app can reach its database.
- Server errors are emailed to ERROR_ALERT_EMAIL (settings.LOGGING), at most
  one email per kind of error every 15 minutes, with every form value hidden.
- Nightly jobs that fail email the same address (deploy/run_job.sh).
"""
import hashlib

from django.core.cache import cache
from django.db import connection
from django.http import HttpResponse
from django.views.debug import SafeExceptionReporterFilter
from django.views.decorators.cache import never_cache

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


def one_alert_per_gap(record):
    """Logging filter: let one email through per kind of error every 15 minutes."""
    # "Internal Server Error: /results/" + the exception's type, so one broken page
    # can't flood the inbox but a second, different break still gets through.
    exc_type = record.exc_info[0].__name__ if record.exc_info and record.exc_info[0] else ''
    kind = f'{record.name}|{record.getMessage()[:200]}|{exc_type}'
    key = 'error-alert:' + hashlib.sha256(kind.encode()).hexdigest()[:32]
    try:
        return cache.add(key, 1, ALERT_GAP_SECONDS)
    except Exception:
        return True
