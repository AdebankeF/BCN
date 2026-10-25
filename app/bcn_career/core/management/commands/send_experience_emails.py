import logging

from django.core.management.base import BaseCommand

from core import feedback


class Command(BaseCommand):
    help = ('Send the one-time "share your experience" email to members whose first results are '
            f'{feedback.DAYS_AFTER_RESULTS}+ days old (at most {feedback.DAILY_CAP} a run). '
            'Does nothing until STORY_FORM_URL or GOOGLE_REVIEW_URL is set.')

    def handle(self, *args, **opts):
        if not feedback.is_on():
            self.stdout.write('Off: set STORY_FORM_URL or GOOGLE_REVIEW_URL in .env to turn it on.')
            return
        sent = 0
        for user in feedback.due_members()[:feedback.DAILY_CAP]:
            try:
                feedback.send_experience_email(user)
                sent += 1
            except Exception:  # one bad address never stops the rest
                logging.getLogger(__name__).exception('Experience email failed for user %s', user.pk)
        self.stdout.write(f'Sent {sent} experience emails.')
