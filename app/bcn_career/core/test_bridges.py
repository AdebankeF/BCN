from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from .bridges import BRIDGES, QUICK_ENTRY, bridges_for
from .matching import cert_cap, get_results_for_user
from .models import GapReport, JobTitle, Profile, SkillProfile
from .newsletter import report_body
from .normalize import normalize_skills, normalize_title
from .test_jobbank import MATCH


class WorkWhileYouQualifyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_bridge_roles_exist_and_need_no_licence(self):
        for licensed, options in BRIDGES.items():
            self.assertTrue(JobTitle.objects.filter(id=licensed).exists(), licensed)
            for b in options:
                job = JobTitle.objects.get(id=b)
                if b not in QUICK_ENTRY:
                    self.assertGreater(cert_cap(job), 70, f'{b} needs a licence, so it is not a bridge for {licensed}')

    def test_every_licensed_health_role_has_bridges(self):
        for j in JobTitle.objects.filter(sector='health_community'):
            if j.missing_certifications and cert_cap(j) <= 70 and j.id not in QUICK_ENTRY:
                self.assertIn(j.id, BRIDGES, j.id)

    def test_designer_role_is_not_capped_as_licensed(self):
        self.assertGreater(cert_cap(JobTitle.objects.get(id='architect')), 70)

    def test_doctor_title_maps_to_physician_and_bridges(self):
        eq = normalize_title('Medical Officer')
        self.assertEqual(eq['job_ids'][0], 'physician')
        self.assertIn('clinical_research_coordinator', eq['job_ids'])
        self.assertIn('protected title', eq['note'])

    def test_pharmacist_sees_start_now_roles_in_results(self):
        skills = normalize_skills(['Dispensing', 'Patient counselling', 'Drug interactions', 'Pharmacy law',
                                   'Inventory management', 'Customer service', 'Attention to detail'])
        ids = [r['job'].id for r in get_results_for_user(skills, ['health_community'], current_title='Pharmacist')]
        self.assertIn('pharmacist', ids)
        self.assertIn('pharmacy_assistant', ids)

    def test_gcp_cloud_skill_does_not_count_as_clinical(self):
        self.assertNotIn('Good Clinical Practice', normalize_skills(['GCP']))

    def _member(self, job_id):
        u = User.objects.create_user('q@x.ca', 'q@x.ca', 'pw', first_name='Ada')
        Profile.objects.create(user=u)
        sp = SkillProfile.objects.create(user=u, source='manual_entry', extracted_skills=['Excel'])
        job = JobTitle.objects.get(id=job_id)
        gr = GapReport.objects.create(user=u, skill_profile=sp, results=[dict(MATCH, job_id=job.id, job_title=job.title)])
        return u, gr

    def test_card_shows_work_while_you_qualify(self):
        u, gr = self._member('physician')
        self.client.force_login(u)
        s = self.client.session; s['gap_report_id'] = str(gr.id); s.save()
        html = self.client.get('/results/').content.decode()
        self.assertIn('Work while you qualify', html)
        self.assertIn('Clinical Research Coordinator', html)

    def test_no_box_for_unlicensed_roles(self):
        self.assertEqual(bridges_for('data_analyst'), [])

    def test_report_email_lists_bridges(self):
        u, gr = self._member('pharmacist')
        self.assertIn('Work while you qualify: Pharmacy Assistant', report_body(u, gr))


class LegalRolesNotLicensedTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_legal_assistant_and_paralegal_not_capped_as_licensed(self):
        for job_id in ('legal_assistant', 'paralegal'):
            self.assertEqual(cert_cap(JobTitle.objects.get(id=job_id)), 85, job_id)
