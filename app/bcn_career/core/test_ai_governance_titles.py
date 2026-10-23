from django.core.management import call_command
from django.test import TestCase

from .models import JobTitle
from .normalize import normalize_title

# Titles from the "where the new jobs will be" list (2026-10-23): title -> roles it must lead with.
EXPECTED = {
    'AI Governance Lead': ['ai_governance_analyst'],
    'AI Risk Manager': ['ai_governance_analyst', 'enterprise_risk_analyst'],
    'AI Security Architect': ['cybersecurity_analyst', 'ai_evals_red_team'],
    'AI GRC Engineer': ['it_risk_grc_analyst', 'ai_governance_analyst'],
    'Agentic AI Security Engineer': ['cybersecurity_analyst', 'ai_evals_red_team'],
    'AI Red Team Specialist': ['ai_evals_red_team'],
    'Responsible AI Specialist': ['ai_governance_analyst'],
    'AI Compliance Officer': ['ai_governance_analyst', 'compliance_officer'],
    'AI Assurance & Audit Manager': ['internal_auditor', 'it_risk_grc_analyst', 'ai_governance_analyst'],
    'AI Model Risk Manager': ['model_validation_analyst', 'ai_governance_analyst'],
    'AI Privacy Engineer': ['privacy_analyst'],
    'AI Third-Party Risk Manager': ['third_party_risk_analyst', 'ai_governance_analyst'],
    'AI Safety & Evaluation Specialist': ['ai_evals_red_team', 'ai_safety_researcher'],
    'AI Governance & Policy Analyst': ['ai_policy_analyst', 'ai_governance_analyst'],
    'Security Architect': ['cybersecurity_analyst'],
    'Penetration Tester': ['cybersecurity_analyst'],
    'Product Manager': ['product_owner', 'ai_product_manager'],
    'Marketing Manager': ['digital_marketing'],
    'Growth Marketer': ['digital_marketing'],
    'UI Designer': ['ux_designer'],
}


class AIGovernanceTitleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_titles_lead_with_the_right_roles(self):
        for title, expected in EXPECTED.items():
            eq = normalize_title(title)
            self.assertIsNotNone(eq, title)
            self.assertEqual(eq['job_ids'][:len(expected)], expected, title)

    def test_every_mapped_role_exists(self):
        ids = set(JobTitle.objects.values_list('id', flat=True))
        for title in EXPECTED:
            for job_id in normalize_title(title)['job_ids']:
                self.assertIn(job_id, ids, title)

    def test_security_architect_is_not_a_buildings_architect(self):
        self.assertNotIn('architect', normalize_title('Security Architect')['job_ids'])
        self.assertEqual(normalize_title('Architect')['job_ids'], ['architect'])

    def test_older_meanings_still_hold(self):
        # "Marketer" is field sales and "Risk Manager" is enterprise risk; the new phrases must not take them.
        self.assertEqual(normalize_title('Marketer')['job_ids'], ['sales_representative'])
        self.assertEqual(normalize_title('Risk Manager')['job_ids'][0], 'enterprise_risk_analyst')
        self.assertEqual(normalize_title('AI Product Manager')['job_ids'][0], 'ai_product_manager')
