import logging
import os
import subprocess
import sys
from io import StringIO
from unittest.mock import patch

from django.conf import settings
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import RequestFactory, TestCase, override_settings
from django.utils.log import AdminEmailHandler

from . import ops

RUN_JOB = os.path.join(settings.BASE_DIR, 'deploy', 'run_job.sh')


class HealthzTests(TestCase):
    def test_ok_without_signing_in(self):
        r = self.client.get('/healthz/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.content, b'ok')
        self.assertIn('no-cache', r['Cache-Control'])

    def test_503_when_database_is_down(self):
        with patch.object(ops.connection, 'cursor', side_effect=Exception('gone')):
            r = self.client.get('/healthz/')
        self.assertEqual(r.status_code, 503)


@override_settings(ADMINS=[('BCN', 'alerts@x.ca')], DEBUG=False)
class ErrorEmailTests(TestCase):
    def setUp(self):
        cache.clear()

    def record(self, request, message='Internal Server Error: /signup/'):
        try:
            raise ValueError('boom')
        except ValueError:
            exc_info = sys.exc_info()
        rec = logging.LogRecord('django.request', logging.ERROR, __file__, 1, message, (), exc_info)
        rec.request = request
        rec.status_code = 500
        return rec

    def test_email_never_shows_what_members_typed(self):
        request = RequestFactory().post('/signup/', {'email': 'ada@x.ca', 'password1': 'Secret#12345'})
        AdminEmailHandler().emit(self.record(request))
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        self.assertIn('password1', body)  # which fields were sent is still useful
        self.assertNotIn('Secret#12345', body)
        self.assertNotIn('ada@x.ca', body)

    def test_one_email_per_kind_of_error_every_15_minutes(self):
        request = RequestFactory().get('/results/')
        self.assertTrue(ops.one_alert_per_gap(self.record(request, 'Internal Server Error: /results/')))
        self.assertFalse(ops.one_alert_per_gap(self.record(request, 'Internal Server Error: /results/')))
        self.assertTrue(ops.one_alert_per_gap(self.record(request, 'Internal Server Error: /skills/')))

    def test_live_settings_send_from_the_verified_address(self):
        self.assertEqual(settings.SERVER_EMAIL, settings.DEFAULT_FROM_EMAIL)
        self.assertEqual(settings.DEFAULT_EXCEPTION_REPORTER_FILTER, 'core.ops.HideAllFormValues')
        handlers = settings.LOGGING['loggers']['core.email_backend']['handlers']
        self.assertNotIn('mail_admins', handlers)  # a failed send never emails about itself


class JobFailedTests(TestCase):
    @override_settings(ADMINS=[('BCN', 'alerts@x.ca')])
    def test_emails_the_jobs_last_output(self):
        with patch('sys.stdin', StringIO('sqlite3: disk I/O error\n')):
            call_command('job_failed', 'backup', '1', stdout=StringIO())
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('"backup" failed', mail.outbox[0].subject)
        self.assertIn('disk I/O error', mail.outbox[0].body)
        self.assertEqual(mail.outbox[0].to, ['alerts@x.ca'])

    @override_settings(ADMINS=[])
    def test_no_address_no_email(self):
        with patch('sys.stdin', StringIO('')):
            call_command('job_failed', 'backup', '1', stdout=StringIO())
        self.assertEqual(mail.outbox, [])


class RunJobScriptTests(TestCase):
    def run_job(self, *command):
        env = dict(os.environ, BCN_APP=str(settings.BASE_DIR), BCN_PYTHON=sys.executable,
                   DJANGO_DEBUG='True', ERROR_ALERT_EMAIL='alerts@x.ca',
                   EMAIL_BACKEND='django.core.mail.backends.console.EmailBackend')
        return subprocess.run(['bash', RUN_JOB, 'demo', *command], env=env,
                              capture_output=True, text=True, timeout=120)

    def test_failure_sends_alert_and_keeps_exit_code(self):
        result = self.run_job('bash', '-c', 'echo disk full; exit 3')
        self.assertEqual(result.returncode, 3)
        self.assertIn('nightly job "demo" failed', result.stdout)
        self.assertIn('disk full', result.stdout)

    def test_success_sends_nothing(self):
        result = self.run_job('true')
        self.assertEqual(result.returncode, 0)
        self.assertNotIn('failed', result.stdout)

    def test_every_cron_job_goes_through_run_job(self):
        with open(os.path.join(settings.BASE_DIR, 'deploy', 'bcn-career.cron')) as f:
            jobs = [line for line in f if line.strip() and not line.startswith('#')]
        self.assertTrue(jobs)
        for line in jobs:
            self.assertIn('deploy/run_job.sh', line)
