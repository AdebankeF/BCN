"""One "share your experience" email, a few days after a member's first results (Banks, 2026-10-25).

It links the Job Testimonial Google Form (where members say whether BCN may use their story) and
BCN's Google review page. Everyone gets the same ask, with no reward: Google doesn't allow
picking only happy members or paying for reviews. Sent once, only to confirmed emails, with a
working opt-out link and BCN's mailing address (CASL).
"""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.core import signing
from django.core.mail import send_mail
from django.db.models import Min
from django.urls import reverse
from django.utils import timezone

from .newsletter import ADDRESS_FOOTER

FEEDBACK_OFF_SALT = 'feedback-emails-off'
DAYS_AFTER_RESULTS = 3
# Only members whose first results are this recent, so switching it on never emails the whole back catalogue
LOOKBACK_DAYS = 30
DAILY_CAP = 50
SUBJECT = 'Do you have 2 minutes to share your experience?'


def is_on():
    return bool(settings.STORY_FORM_URL or settings.GOOGLE_REVIEW_URL)


def feedback_off_link(user):
    token = signing.dumps(user.pk, salt=FEEDBACK_OFF_SALT)
    return settings.SITE_URL + reverse('feedback_emails_off', args=[token])


def due_members(now=None):
    """Confirmed members whose first results are 3 to 30 days old and who haven't had the email."""
    now = now or timezone.now()
    return (User.objects
            .filter(is_staff=False, profile__email_confirmed_at__isnull=False,
                    profile__experience_email_sent_at__isnull=True, profile__feedback_emails_off=False)
            .annotate(first_results=Min('gap_reports__created_at'))
            .filter(first_results__lte=now - timedelta(days=DAYS_AFTER_RESULTS),
                    first_results__gte=now - timedelta(days=LOOKBACK_DAYS))
            .select_related('profile')
            .order_by('first_results'))


def experience_body(user):
    lines = [f"Hi {user.first_name or 'there'},", "",
             "A few days ago you used the BCN career app to see where your experience fits in Canada. "
             "We'd love to hear how it went."]
    if settings.STORY_FORM_URL:
        lines += ["", f"Share your experience (2 minutes): {settings.STORY_FORM_URL}",
                  "The form asks whether we may share your story. Nothing is shared without your yes."]
    if settings.GOOGLE_REVIEW_URL:
        lines += ["", f"Leave us a Google review: {settings.GOOGLE_REVIEW_URL}"]
    lines += ["", "Your feedback helps us improve the app and helps other newcomers find us. Thank you."]
    return ("\n".join(lines) + ADDRESS_FOOTER
            + "\nYou're receiving this because you used the BCN career app."
            + f"\nStop emails like this: {feedback_off_link(user)}")


def send_experience_email(user):
    send_mail(SUBJECT, experience_body(user), settings.DEFAULT_FROM_EMAIL, [user.email])
    user.profile.experience_email_sent_at = timezone.now()
    user.profile.save(update_fields=['experience_email_sent_at'])


def turn_off(user):
    user.profile.feedback_emails_off = True
    user.profile.save(update_fields=['feedback_emails_off'])
