from django.core.management import call_command
from django.test import TestCase

from .matching import get_results_for_user, score_match
from .models import JobTitle
from .normalize import normalize_title

DEV_SKILLS = ['JavaScript', 'React', 'Node.js', 'HTML', 'CSS', 'SQL', 'Git', 'REST APIs']
QUANT_SKILLS = ['Stochastic calculus', 'Option pricing', 'Python', 'C++', 'Statistical modelling',
                'Time series analysis', 'Monte Carlo simulation']


class TechAndQuantRolesTests(TestCase):
    """Beta feedback (2026-10-21): no software, quant or financial engineering roles to match."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_web_developer_gets_a_strong_dev_match(self):
        results = {r['job'].id: r for r in get_results_for_user(DEV_SKILLS, ['technology'])}
        self.assertIn('full_stack_developer', results)
        self.assertEqual(results['full_stack_developer']['band'], 'strong')

    def test_quant_gets_quant_roles_in_finance(self):
        results = {r['job'].id: r for r in get_results_for_user(
            QUANT_SKILLS + ['Bloomberg terminal', 'SQL'], ['finance'])}
        self.assertIn('quant_analyst', results)
        self.assertIn('quant_developer', results)
        # CFA/FRM are only preferred, so the cap is 85, not 70
        self.assertEqual(results['quant_analyst']['score'], 85)
        self.assertTrue(results['quant_analyst']['cert_capped'])

    def test_frm_lifts_the_cap(self):
        job = JobTitle.objects.get(id='quant_analyst')
        r = score_match(QUANT_SKILLS + ['Bloomberg terminal', 'SQL'], job, highest_credential='FRM')
        self.assertFalse(r['cert_capped'])
        self.assertGreater(r['score'], 85)

    def test_british_spelling_matches(self):
        job = JobTitle.objects.get(id='model_validation_analyst')
        r = score_match(['Credit risk modelling'], job)
        self.assertIn('Credit risk modeling', r['core_matched'])

    def test_financial_engineer_title_points_to_canadian_roles(self):
        eq = normalize_title('Senior Financial Engineer')
        self.assertIn('quant_analyst', eq['job_ids'])
        self.assertIn('rarely a job title', eq['note'])

    def test_software_engineer_title_maps_to_developer(self):
        self.assertIn('software_developer', normalize_title('Software Engineer II')['job_ids'])

    def test_quant_who_picked_technology_still_sees_quant_roles_by_title(self):
        results = {r['job'].id for r in get_results_for_user(
            QUANT_SKILLS, ['technology'], current_title='Quantitative Analyst')}
        self.assertIn('quant_analyst', results)
