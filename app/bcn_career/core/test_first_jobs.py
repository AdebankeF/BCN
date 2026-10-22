from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .first_jobs import FIRST_JOB_IDS
from .models import JobTitle, Profile, SkillProfile
from .resume_parser import skills_from_text


class FirstJobsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def setUp(self):
        self.user = User.objects.create_user('ada@example.com', 'ada@example.com', 'S3cure-pass-123')
        Profile.objects.create(user=self.user, city='Calgary', country='Canada',
                               target_sectors=['retail_hospitality'])
        self.client.force_login(self.user)

    def manual(self, **extra):
        data = {'mode': 'manual', 'top_skills': 'Customer service, Excel', 'highest_credential': 'BSc Biology',
                'target_title': '', 'current_title': ''}
        data.update(extra)
        return self.client.post(reverse('resume'), data)

    def test_every_first_job_role_exists(self):
        self.assertEqual(JobTitle.objects.filter(id__in=FIRST_JOB_IDS).count(), len(FIRST_JOB_IDS))

    def test_resume_screen_offers_a_no_resume_path(self):
        r = self.client.get(reverse('resume'))
        self.assertContains(r, 'No resume? Answer a few quick questions')
        self.assertContains(r, "I don't have work experience yet")

    def test_no_experience_box_records_zero_years(self):
        self.manual(no_experience='on', years_experience='5')
        self.assertEqual(SkillProfile.objects.get(user=self.user).years_experience, 0)

    def test_volunteering_text_adds_skills_but_is_not_stored(self):
        text = 'Did customer service and social media for my church; used Excel for the budget'
        self.manual(top_skills='Teamwork', other_experience=text)
        sp = SkillProfile.objects.get(user=self.user)
        self.assertIn('Teamwork', sp.extracted_skills)
        self.assertGreater(len(sp.extracted_skills), 1)
        self.assertNotIn(text, str(sp.__dict__))

    def test_results_show_good_first_roles_only_for_new_to_work(self):
        self.manual(no_experience='on')
        self.client.post(reverse('skills'), {'skills': ['Customer service', 'Excel']})
        r = self.client.get(reverse('results'))
        self.assertContains(r, 'Good first roles')
        # chosen sector comes first
        first = r.context['first_jobs'][0]
        self.assertEqual(JobTitle.objects.get(id=first['job_id']).sector, 'retail_hospitality')

    def test_experienced_members_do_not_see_the_section(self):
        self.manual(years_experience='6')
        self.client.post(reverse('skills'), {'skills': ['Customer service', 'Excel']})
        r = self.client.get(reverse('results'))
        self.assertNotContains(r, 'Good first roles')

    def test_skills_from_text_finds_known_skills(self):
        self.assertIn('Excel', skills_from_text('I kept the club budget in Excel'))
