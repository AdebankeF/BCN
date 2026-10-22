"""Limit wrong passwords on the Django admin login (/admin/login/).

The member login has its own limits in views.login_view; the admin page is
Django's own, so it is wrapped here. A lockout is logged and emailed to SECURITY_ALERT_EMAIL.
"""
import functools
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.http import HttpResponse

from . import throttle

ADMIN_MAX_FAILURES = 5          # per username, and per IP address (x2)
ADMIN_LOCKOUT_SECONDS = 30 * 60

log = logging.getLogger('bcn.security')


def throttled(login_view):
    @functools.wraps(login_view)
    def wrapper(request, extra_context=None):
        if request.method != 'POST':
            return login_view(request, extra_context)
        username = request.POST.get('username', '').strip().lower()
        ip = throttle.client_ip(request)
        if (throttle.is_limited('admin-user', username, ADMIN_MAX_FAILURES)
                or throttle.is_limited('admin-ip', ip, ADMIN_MAX_FAILURES * 2)):
            return HttpResponse('Too many attempts. Please wait 30 minutes and try again.',
                                status=429, content_type='text/plain')
        response = login_view(request, extra_context)
        if request.user.is_authenticated and request.user.is_staff:
            throttle.reset('admin-user', username)
            return response
        user_count = throttle.hit('admin-user', username, ADMIN_LOCKOUT_SECONDS)
        ip_count = throttle.hit('admin-ip', ip, ADMIN_LOCKOUT_SECONDS)
        if user_count == ADMIN_MAX_FAILURES or ip_count == ADMIN_MAX_FAILURES * 2:
            log.warning('Admin login locked: username=%r ip=%s', username, ip)
            send_mail('BCN careers: admin login locked',
                      f'{ADMIN_MAX_FAILURES} or more wrong passwords on /admin/ for '
                      f'username "{username}" from IP {ip}. Logins from it are paused '
                      f'for 30 minutes. If this was not you, change the admin password.',
                      None, [settings.SECURITY_ALERT_EMAIL], fail_silently=True)
        return response
    return wrapper
