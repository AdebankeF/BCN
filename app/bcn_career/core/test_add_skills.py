from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from .models import GapReport, Profile, SkillProfile
from .reports import match_skill_profile


@patch('core.views.jb_search', return_value=[])
class AddSkillsFromResultsTests(TestCase):
    """'I have these' (Banks, 2026-10-23): a skill missing from a resume isn't a skill the member lacks."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def setUp(self):
        self.user = User.objects.create_user('ada', 'ada@x.ca', 'Plantain-Harbour-7')
        Profile.objects.create(user=self.user, target_sectors=['marketing'])
        self.sp = SkillProfile.objects.create(user=self.user, source='resume_upload', extracted_skills=['Issues management',
                                                                                'Crisis communication'])
        self.gr = GapReport.objects.create(user=self.user, skill_profile=self.sp,
                                           results=match_skill_profile(self.sp, ['marketing']))
        self.client.force_login(self.user)

    def score(self, gr, job_id):
        return next(r['score'] for r in gr.results if r['job_id'] == job_id)

    def test_ticked_skills_raise_the_score(self, _jb):
        before = self.score(self.gr, 'issues_management_advisor')
        r = self.client.post('/results/add-skills/', {'job_id': 'issues_management_advisor',
                                                      'skills': ['Media relations', 'Briefing notes']})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r['Location'].endswith('#job-issues_management_advisor'))
        new = GapReport.objects.filter(user=self.user).order_by('-created_at').first()
        self.assertNotEqual(new.id, self.gr.id)
        row = next(x for x in new.results if x['job_id'] == 'issues_management_advisor')
        self.assertGreater(row['score'], before)
        self.assertEqual(row['previous_score'], before)
        self.assertEqual(row['previous_reason'], 'added')
        self.sp.refresh_from_db()
        self.assertIn('Media relations', self.sp.extracted_skills)
        page = self.client.get('/results/').content.decode()
        self.assertIn(f"was {before}%", page)

    def test_only_that_roles_skills_are_accepted(self, _jb):
        self.client.post('/results/add-skills/', {'job_id': 'issues_management_advisor',
                                                  'skills': ['<script>x</script>', 'Python']})
        self.sp.refresh_from_db()
        self.assertEqual(self.sp.extracted_skills, ['Issues management', 'Crisis communication'])

    def test_results_card_offers_the_tick_boxes(self, _jb):
        html = self.client.get('/results/').content.decode()
        self.assertIn('Update my score with the skills I ticked', html)
        self.assertIn('Core skills not found in your resume', html)

    def test_needs_login_and_post(self, _jb):
        self.assertEqual(self.client.get('/results/add-skills/').status_code, 302)  # back to results, not a blank page
        self.client.logout()
        r = self.client.post('/results/add-skills/', {'job_id': 'issues_management_advisor'})
        self.assertEqual(r.status_code, 302)
        self.assertIn('login', r['Location'])
