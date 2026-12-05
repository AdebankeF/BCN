from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.urls import reverse

RECONFIRM_SALT = 'talent-reconfirm'

FOOTER = (
    "\n\n— BCN Talent · Black Catalyst Network\n"
    "600 1st Ave, Ste 330 PMB 92768, Seattle, WA 98104-2246 · info@blackcatalystnetwork.ca\n"
    "You're receiving this because you joined the BCN Talent Pool.\n"
    "Leave the Talent Pool: {leave_link}"
)


def _a_or_an(title):
    """'an Office Administrator', 'an HR Coordinator', 'a Bookkeeper'."""
    first = title.split()[0] if title.split() else ''
    if first[:1].lower() in 'aeiou':
        return 'an'
    if first.isupper() and first[:1] in 'FHLMNRSX':  # acronyms said letter by letter
        return 'an'
    return 'a'


def reconfirm_link(profile, action):
    token = signing.dumps(profile.user_id, salt=RECONFIRM_SALT)
    return settings.SITE_URL + reverse('talent_reconfirm', args=[token, action])


def send_introduction_request(intro):
    """Ask the candidate to approve sharing their profile for one role.
    Returns True if the email went out. A failure is logged and recorded, never
    raised: the request still shows on the member's profile page, and admin can
    resend it."""
    import logging
    from django.utils import timezone
    try:
        _send_introduction_email(intro)
    except Exception:
        logging.getLogger(__name__).exception('Introduction email failed for %s', intro.pk)
        return False
    intro.email_sent_at = timezone.now()
    intro.save(update_fields=['email_sent_at'])
    return True


def _send_introduction_email(intro):
    user = intro.talent.user
    role = intro.role
    link = lambda answer: settings.SITE_URL + reverse(
        'talent_intro_respond', args=[intro.token, answer])
    where = f" in {role.city}" if role.city else ''
    body = (
        f"Hi {user.first_name or 'there'},\n\n"
        f"An employer is hiring {_a_or_an(role.title)} {role.title}{where}. "
        f"Would you like BCN to share your profile with them?\n\n"
        f"Yes, share my profile: {link('yes')}\n"
        f"No thanks: {link('no')}\n\n"
        f"This link expires in {intro.expires_days} days. Nothing is shared unless you say yes."
        + FOOTER.format(leave_link=reconfirm_link(intro.talent, 'leave'))
    )
    send_mail('An employer is hiring for a role that fits your skills', body,
              settings.DEFAULT_FROM_EMAIL, [user.email])


def send_reconfirm(profile):
    """90-day check-in: still looking / update / leave."""
    body = (
        f"Hi {profile.user.first_name or 'there'},\n\n"
        "You're in the BCN Talent Pool. Please confirm:\n\n"
        f"Still looking: {reconfirm_link(profile, 'still')}\n"
        f"Update my details: {reconfirm_link(profile, 'update')}\n"
        f"Leave the pool: {reconfirm_link(profile, 'leave')}"
        + FOOTER.format(leave_link=reconfirm_link(profile, 'leave'))
    )
    send_mail('Are you still open to opportunities?', body,
              settings.DEFAULT_FROM_EMAIL, [profile.user.email])
