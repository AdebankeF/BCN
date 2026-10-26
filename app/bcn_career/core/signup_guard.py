"""Stops the sign-up form being used to send BCN's email to strangers (security review, 2026-10-26).

- An email box holds exactly one address. "me@x.com,stranger@y.com" used to pass
  (the form only looked for an @), and the mail sender split it, so one sign-up
  emailed several people.
- Names go into the first line of BCN's emails, so they can't carry web addresses.
- Site-wide, at most SIGNUP_EMAILS_PER_HOUR confirmation emails go out each hour,
  whatever network they come from. Past that, sign-ups still work and members can
  ask for the link again later; info@ gets one alert.
"""
import logging
import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email

from . import throttle

log = logging.getLogger('bcn.security')

MAX_EMAIL_LENGTH = 150     # the username column holds the email
MAX_NAME_LENGTH = 60
SIGNUP_EMAILS_PER_HOUR = 200  # a community event with hundreds signing up at once is still fine

# "www.", "http://", or something ending in a common web ending ("win.com", "bit.ly")
_LINK_IN_NAME = re.compile(
    r'(://|www\.|@|\.(com|ca|net|org|io|co|me|ly|info|biz|xyz|top|site|online|link|app|ru|cn)\b)',
    re.IGNORECASE)


def email_problem(email):
    """What's wrong with a typed email address, or '' if it is one real-looking address."""
    if not email:
        return 'Valid email is required'
    if len(email) > MAX_EMAIL_LENGTH or re.search(r'[\s,;<>"]', email):
        return 'Enter one email address'
    try:
        validate_email(email)
    except ValidationError:
        return 'Valid email is required'
    return ''


def name_problem(name, label='Name'):
    """What's wrong with a typed name, or '' if it is fine. Names appear in emails."""
    if len(name) > MAX_NAME_LENGTH:
        return f'{label} must be {MAX_NAME_LENGTH} characters or fewer'
    if _LINK_IN_NAME.search(name):
        return f"{label} can't include a web or email address"
    return ''


def email_budget_left():
    """Take one confirmation email from this hour's site-wide budget. False once it's spent."""
    count = throttle.hit('signup-emails', 'site', 60 * 60)
    if count == SIGNUP_EMAILS_PER_HOUR + 1:
        log.warning('Site-wide confirmation email cap reached (%s this hour)', SIGNUP_EMAILS_PER_HOUR)
        send_mail('BCN careers: sign-up emails paused for the hour',
                  f'More than {SIGNUP_EMAILS_PER_HOUR} confirmation emails were asked for in the last hour. '
                  'New members can still sign up and ask for their link again later. If there was no event '
                  'today, someone may be using the sign-up form to send email to strangers.',
                  None, [settings.SECURITY_ALERT_EMAIL], fail_silently=True)
    return count <= SIGNUP_EMAILS_PER_HOUR
