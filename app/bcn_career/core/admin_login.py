"""The Django admin login (/admin/login/): a wrong-password limit and a 6-digit code.

- 2FA (security review, 2026-10-26): every admin also types a code from an
  authenticator app, so a stolen password alone can't open the admin. Set one up
  on the server with `manage.py setup_admin_2fa <username>`.
- Wrong passwords or codes are limited: 5 from one network for one username, 20
  for one username from anywhere, 10 from one network for any username. Locking
  someone out from a single network no longer locks them out everywhere. A lockout
  is logged and emailed to SECURITY_ALERT_EMAIL.
- An admin sign-in lasts 8 hours, not the members' 2 weeks.

The member login has its own limits in views.login_view.
"""
import functools
import logging

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.http import HttpResponse
from django_otp.admin import OTPAdminAuthenticationForm
from django_otp.plugins.otp_totp.models import TOTPDevice

from . import throttle

ADMIN_MAX_FAILURES = 5          # per username from one network
ADMIN_MAX_USER_FAILURES = 20    # per username from anywhere
ADMIN_MAX_IP_FAILURES = 10      # per network, any username
ADMIN_LOCKOUT_SECONDS = 30 * 60
ADMIN_SESSION_SECONDS = 8 * 60 * 60

log = logging.getLogger('bcn.security')


def _required():
    return getattr(settings, 'ADMIN_2FA_REQUIRED', True)


class AdminLoginForm(OTPAdminAuthenticationForm):
    """Username, password and the code. Without 2FA (only inside the test run) it is Django's own form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not _required():
            for name in ('otp_device', 'otp_token', 'otp_challenge'):
                self.fields.pop(name, None)

    def _chosen_device(self, user):
        # The page has no device menu: each admin has one authenticator app (setup_admin_2fa)
        return super()._chosen_device(user) or TOTPDevice.objects.devices_for_user(
            user, confirmed=True).first()

    def clean(self):
        if not _required():
            return super(OTPAdminAuthenticationForm, self).clean()
        return super().clean()


def require_2fa(site):
    """Make an admin site ask for the code and refuse sessions that never gave one."""
    site.login_form = AdminLoginForm
    site.login_template = 'admin/login_2fa.html'
    has_permission = site.has_permission
    site.has_permission = lambda request: has_permission(request) and (
        not _required() or request.user.is_verified())


def _alert_once(username, ip):
    if not cache.add(f'admin-lock-alert:{username}', 1, ADMIN_LOCKOUT_SECONDS):
        return
    log.warning('Admin login locked: username=%r ip=%s', username, ip)
    send_mail('BCN careers: admin login locked',
              f'Too many wrong passwords or codes on /admin/ for username "{username}" '
              f'(latest from IP {ip}). Logins are paused for 30 minutes. '
              'If this was not you, change the admin password.',
              None, [settings.SECURITY_ALERT_EMAIL], fail_silently=True)


def throttled(login_view):
    @functools.wraps(login_view)
    def wrapper(request, extra_context=None):
        if request.method != 'POST':
            return login_view(request, extra_context)
        username = request.POST.get('username', '').strip().lower()
        ip = throttle.client_ip(request)
        pair = f'{username}|{ip}'
        if (throttle.is_limited('admin-pair', pair, ADMIN_MAX_FAILURES)
                or throttle.is_limited('admin-user', username, ADMIN_MAX_USER_FAILURES)
                or throttle.is_limited('admin-ip', ip, ADMIN_MAX_IP_FAILURES)):
            return HttpResponse('Too many attempts. Please wait 30 minutes and try again.',
                                status=429, content_type='text/plain')
        response = login_view(request, extra_context)
        if request.user.is_authenticated and request.user.is_staff:
            throttle.reset('admin-pair', pair)
            request.session.set_expiry(ADMIN_SESSION_SECONDS)
            return response
        counts = (throttle.hit('admin-pair', pair, ADMIN_LOCKOUT_SECONDS),
                  throttle.hit('admin-user', username, ADMIN_LOCKOUT_SECONDS),
                  throttle.hit('admin-ip', ip, ADMIN_LOCKOUT_SECONDS))
        if (counts[0] >= ADMIN_MAX_FAILURES or counts[1] >= ADMIN_MAX_USER_FAILURES
                or counts[2] >= ADMIN_MAX_IP_FAILURES):
            _alert_once(username, ip)
        return response
    return wrapper
