"""Every member confirms their email before using the app (Banks, 2026-10-24).

New members get a link when they sign up. Members who joined before this get one
the next time they sign in. Until they click it, every member page sends them to
"Check your email". Staff accounts are exempt (they sign in through /admin/).

The link is signed with the secret key, names the user and their email address,
and works for 7 days. Clicking it again is harmless.
"""
import logging

from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.urls import Resolver404, resolve, reverse
from django.utils import timezone

from . import throttle

log = logging.getLogger(__name__)

SALT = 'email-confirm'
LINK_MAX_AGE = 60 * 60 * 24 * 7
SENDS_PER_HOUR = 3

# Pages an unconfirmed member can still open: the confirm flow, signing out,
# public pages, deleting their account, and links from emails that must always work
OPEN_URL_NAMES = {
    'email_confirm_pending', 'email_confirm', 'email_confirm_resend', 'logout',
    'landing', 'emerging', 'resume_template', 'hiring_from_canada', 'employer_directory', 'directory_suggest',
    'robots', 'sitemap', 'llms', 'favicon', 'privacy', 'terms', 'share',
    'password_reset', 'password_reset_sent', 'password_reset_confirm', 'password_reset_complete',
    'delete_account', 'newsletter_unsubscribe', 'feedback_emails_off', 'talent_intro_respond', 'talent_reconfirm',
}


def is_confirmed(user):
    if user.is_staff:
        return True
    profile = getattr(user, 'profile', None)
    return bool(profile and profile.email_confirmed_at)


def make_token(user):
    return signing.dumps({'u': user.pk, 'e': user.email.lower()}, salt=SALT)


def user_for_token(token):
    """The user the link was made for, or None if it is forged, expired, or the
    account's email has changed since."""
    from django.contrib.auth.models import User
    try:
        data = signing.loads(token, salt=SALT, max_age=LINK_MAX_AGE)
    except signing.BadSignature:  # includes SignatureExpired
        return None
    user = User.objects.filter(pk=data.get('u')).first()
    if not user or user.email.lower() != data.get('e'):
        return None
    return user


def confirm(user):
    profile = user.profile
    if not profile.email_confirmed_at:
        profile.email_confirmed_at = timezone.now()
        profile.save(update_fields=['email_confirmed_at'])


def send_confirmation(user):
    """Email the member a confirmation link. Limited to SENDS_PER_HOUR per member.
    Returns 'sent', 'limited' or 'failed'."""
    if throttle.is_limited('email-confirm', user.pk, SENDS_PER_HOUR):
        return 'limited'
    from .signup_guard import email_budget_left
    if not email_budget_left():
        return 'limited'
    throttle.hit('email-confirm', user.pk, 60 * 60)
    link = settings.SITE_URL + reverse('email_confirm', args=[make_token(user)])
    body = render_to_string('emails/confirm_email.txt', {'user': user, 'link': link})
    try:
        send_mail('Confirm your email for the BCN career app', body, None, [user.email])
    except Exception:
        log.exception('Confirmation email failed for user %s', user.pk)
        return 'failed'
    return 'sent'


class EmailConfirmationMiddleware:
    """Sends signed-in, unconfirmed members to the "Check your email" page."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        if (getattr(settings, 'EMAIL_CONFIRMATION_REQUIRED', True)
                and user is not None and user.is_authenticated and not is_confirmed(user)
                and not request.path.startswith(('/admin/', '/static/'))
                and _url_name(request.path) not in OPEN_URL_NAMES):
            return redirect('email_confirm_pending')
        return self.get_response(request)


def _url_name(path):
    try:
        return resolve(path).url_name
    except Resolver404:
        return None
