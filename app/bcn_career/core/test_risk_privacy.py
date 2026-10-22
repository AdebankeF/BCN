from django.core.management import call_command
from django.test import TestCase

from .jobs_risk_privacy import RISK_PRIVACY_JOBS
from .matching import cert_cap, score_match
from .models import SECTOR_CHOICES, SECTOR_STATUS, JobTitle
from .normalize import normalize_title, skills_in_text
from .role_summaries import ROLE_INFO
from .us_titles import US_TITLES


class RiskPrivacyTests(TestCase):
    """Risk & Privacy roles (Banks, 2026-10-22). Hiring is person by person, so no certificate caps a score."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_sector_and_roles_exist(self):
        self.assertIn(('risk_privacy', 'Risk & Privacy'), SECTOR_CHOICES)
        self.assertEqual(SECTOR_STATUS['risk_privacy'], 'complete')
        self.assertEqual(JobTitle.objects.filter(sector='risk_privacy').count(), len(RISK_PRIVACY_JOBS))

    def test_every_role_has_summary_and_us_titles(self):
        for job in RISK_PRIVACY_JOBS:
            self.assertIn(job['id'], ROLE_INFO, job['id'])
            self.assertIn(job['id'], US_TITLES, job['id'])

    def test_no_certificate_caps_the_score(self):
        for job in JobTitle.objects.filter(sector='risk_privacy'):
            self.assertEqual(cert_cap(job), 100, job.id)
            self.assertEqual(job.missing_certifications, [], job.id)

    def test_nigerian_titles_map_to_the_new_roles(self):
        self.assertEqual(normalize_title('Data Protection Officer')['job_ids'][0], 'privacy_analyst')
        self.assertEqual(normalize_title('Head, Risk Management')['job_ids'][0], 'enterprise_risk_analyst')
        self.assertEqual(normalize_title('IT Auditor')['job_ids'][0], 'it_risk_grc_analyst')
        self.assertEqual(normalize_title('Underwriter')['job_ids'][0], 'insurance_underwriter')
        self.assertEqual(normalize_title('Risk Officer')['job_ids'][0], 'operational_risk_analyst')

    def test_lawyers_are_pointed_to_privacy(self):
        n = normalize_title('Lawyer')
        self.assertIn('privacy_analyst', n['job_ids'])
        self.assertIn('privacy', n['note'])

    def test_ndpr_resume_scores_well_for_privacy_without_a_certificate(self):
        text = ('Data protection officer. Led NDPR compliance, data protection impact assessments, '
                'data mapping and records of processing, handled data breach response and wrote privacy policy '
                'development guidance.')
        skills = skills_in_text(text) + ['Policy development']
        result = score_match(skills, JobTitle.objects.get(id='privacy_analyst'))
        self.assertGreaterEqual(result['score'], 75)
        self.assertFalse(result['cert_capped'])

    def test_loan_underwriting_is_not_insurance_underwriting(self):
        self.assertNotIn('Insurance underwriting', skills_in_text('Loan underwriting and credit analysis'))
