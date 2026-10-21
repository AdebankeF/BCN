import re

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from .models import GapReport, JobTitle, Profile, SkillProfile
from .newsletter import report_body
from .role_summaries import ROLE_INFO
from .test_jobbank import MATCH


class RoleSummaryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_every_role_has_a_summary_and_typical_day(self):
        missing = [j.id for j in JobTitle.objects.all() if not j.summary or not j.day_to_day]
        self.assertEqual(missing, [])

    def test_no_summaries_for_roles_that_dont_exist(self):
        self.assertEqual(set(ROLE_INFO) - set(JobTitle.objects.values_list('id', flat=True)), set())

    def test_summaries_are_short_and_make_no_claims(self):
        for job_id, (summary, day) in ROLE_INFO.items():
            self.assertLessEqual(len(summary.split()), 40, job_id)
            self.assertEqual(summary.count('. '), 0, f'{job_id}: summary should be one sentence')
            self.assertLessEqual(len(day), 3, job_id)
            text = ' '.join([summary] + day).lower()
            self.assertIsNone(re.search(r'\$|\bsalary|in demand|high demand|\d+ ?%', text), job_id)

    def _member_with_report(self, job_id):
        u = User.objects.create_user('s@x.ca', 's@x.ca', 'pw', first_name='Ada')
        Profile.objects.create(user=u)
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['Excel'])
        job = JobTitle.objects.get(id=job_id)
        row = dict(MATCH, job_id=job.id, job_title=job.title)
        return u, GapReport.objects.create(user=u, skill_profile=sp, results=[row])

    def test_result_card_shows_summary_and_typical_day(self):
        u, gr = self._member_with_report('trust_safety_specialist')
        self.client.force_login(u)
        s = self.client.session; s['gap_report_id'] = str(gr.id); s.save()
        html = self.client.get('/results/').content.decode()
        self.assertIn('What this job is:', html)
        self.assertIn('Protects the users of apps and online platforms', html)
        self.assertIn('A typical day', html)

    def test_admin_edit_wins_over_file(self):
        JobTitle.objects.filter(id='claims_adjuster').update(summary='Edited in admin.')
        u, gr = self._member_with_report('claims_adjuster')
        self.client.force_login(u)
        s = self.client.session; s['gap_report_id'] = str(gr.id); s.save()
        self.assertContains(self.client.get('/results/'), 'Edited in admin.')

    def test_report_email_includes_summary(self):
        u, gr = self._member_with_report('ai_trainer')
        self.assertIn('What this job is: Teaches AI systems', report_body(u, gr))

    def test_admin_edit_to_summary_keeps_file_typical_day(self):
        from .role_summaries import info_for
        JobTitle.objects.filter(id='fraud_analyst').update(summary='Edited.', day_to_day=[])
        info = info_for('fraud_analyst')
        self.assertEqual(info['summary'], 'Edited.')
        self.assertEqual(info['day_to_day'], ROLE_INFO['fraud_analyst'][1])
