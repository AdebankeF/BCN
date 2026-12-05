"""Emailed results report and the newsletter consent list (Banks, 2026-10-21).

CASL: the report goes out whether or not the member ticks the newsletter box,
the box starts unticked, and every email carries BCN's mailing address and a
contact email. The unsubscribe link never expires.
"""
from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.urls import reverse
from django.utils import timezone

from .models import NEWSLETTER_CONSENT_TEXT, NewsletterSubscriber
from .bridges import bridges_for
from .role_summaries import info_for

UNSUBSCRIBE_SALT = 'newsletter-unsubscribe'
SOURCE_EMAIL_REPORT = 'career app – email report'
SOURCE_PROFILE = 'career app – profile page'

ADDRESS_FOOTER = (
    "\n\n— Black Catalyst Network\n"
    "600 1st Ave, Ste 330 PMB 92768, Seattle, WA 98104-2246 · info@blackcatalystnetwork.ca"
)


def unsubscribe_link(user):
    token = signing.dumps(user.pk, salt=UNSUBSCRIBE_SALT)
    return settings.SITE_URL + reverse('newsletter_unsubscribe', args=[token])


def newsletter_footer(user):
    """Footer for every newsletter email: address, contact and the unsubscribe link."""
    return (ADDRESS_FOOTER
            + "\nYou're receiving this because you asked for the BCN newsletter.\n"
            + f"Unsubscribe: {unsubscribe_link(user)}")


def subscribe(user, source):
    """Record (or renew) the member's consent with the exact wording they ticked."""
    sub, _ = NewsletterSubscriber.objects.update_or_create(user=user, defaults={
        'email': user.email,
        'consented_at': timezone.now(),
        'consent_text': NEWSLETTER_CONSENT_TEXT,
        'source': source,
        'unsubscribed_at': None,
    })
    return sub


def unsubscribe(user):
    NewsletterSubscriber.objects.filter(user=user, unsubscribed_at=None).update(
        unsubscribed_at=timezone.now())


def is_subscribed(user):
    return NewsletterSubscriber.objects.filter(user=user, unsubscribed_at=None).exists()


def _match_lines(rows):
    lines = []
    for r in rows:
        lines.append(f"• {r['job_title']}: {r['score']}%")
        summary = info_for(r['job_id'])['summary'] if r.get('job_id') else ''
        if summary:
            lines.append(f"  What this job is: {summary}")
        options = bridges_for(r['job_id']) if r.get('job_id') else []
        if options:
            lines.append(f"  Work while you qualify: {', '.join(b['title'] for b in options)}")
        gaps = r.get('core_missing') or []
        if gaps:
            lines.append(f"  Main gaps: {', '.join(gaps[:3])}")
        if r.get('cert_capped') and r.get('missing_certifications'):
            lines.append(f"  Your score stops at {r.get('cert_cap') or 70}% until you hold "
                         f"{' or '.join(r['missing_certifications'])}.")
        actions = r.get('recommended_actions') or []
        if actions:
            lines.append(f"  Next step: {actions[0]}")
            for a in actions[1:3]:
                lines.append(f"  After that: {a}")
    return lines


def report_body(user, report):
    strong = [r for r in report.results if r['band'] == 'strong']
    close = [r for r in report.results if r['band'] == 'close']
    parts = [f"Hi {user.first_name or 'there'},", "",
             "Here's a copy of your BCN career match results."]
    if strong:
        parts += ["", "STRONG MATCHES"] + _match_lines(strong)
    if close:
        parts += ["", "GOOD MATCHES, A FEW SKILLS MISSING"] + _match_lines(close)
    if not strong and not close:
        parts += ["", "No matches came out above 50% this time. Adding more skills or "
                      "other sectors can change that."]
    parts += ["",
              f"See your full results: {settings.SITE_URL}{reverse('results')}",
              "",
              "These scores are automated estimates, not a promise of a job, an interview or a salary."]
    body = "\n".join(parts) + ADDRESS_FOOTER
    body += "\nYou're receiving this because you asked us to email your report."
    if is_subscribed(user):
        body += f"\nUnsubscribe from the BCN newsletter: {unsubscribe_link(user)}"
    return body


def send_report(user, report):
    """Email the member their results. Never attaches the resume."""
    send_mail('Your BCN career match results', report_body(user, report),
              settings.DEFAULT_FROM_EMAIL, [user.email])
