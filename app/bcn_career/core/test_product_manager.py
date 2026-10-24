from django.core.management import call_command
from django.test import TestCase

from .matching import get_results_for_user
from .models import JobTitle
from .normalize import normalize_skills, normalize_title

# A realistic Product Manager profile, in the phrasing PMs use
PM_SKILLS = ['Product roadmap', 'User research', 'Product metrics', 'Stakeholder alignment', 'Agile Scrum',
             'Market research', 'Data analysis', 'Jira']


class ProductManagerRoleTests(TestCase):
    """Job digest check (2026-10-24): Product Manager is its own role, not a near fit for Product Owner."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_role_is_seeded_with_the_market_scan_skills(self):
        job = JobTitle.objects.get(id='product_manager')
        self.assertEqual(job.title, 'Product Manager')
        self.assertEqual(job.core_skills, ['Product roadmap', 'User research', 'Product metrics',
                                           'Stakeholder alignment', 'Agile/Scrum'])
        self.assertEqual(job.max_score_without_cert, 100)
        self.assertIn('owns the roadmap', job.terminology_gap)
        self.assertTrue(job.summary and job.day_to_day)

    def test_product_manager_titles(self):
        for title in ('Product Manager', 'Senior Product Manager', 'Group Product Manager',
                      'Lead Product Manager', 'Technical Product Manager'):
            self.assertEqual(normalize_title(title)['job_ids'][0], 'product_manager', title)

    def test_neighbouring_titles_keep_their_own_roles(self):
        # A bare pattern once pulled "Credit Evaluation Officer" into M&E; these must not drift to PM
        self.assertEqual(normalize_title('Product Owner')['job_ids'][0], 'product_owner')
        self.assertEqual(normalize_title('AI Product Manager')['job_ids'][0], 'ai_product_manager')
        self.assertEqual(normalize_title('Senior AI Product Manager')['job_ids'][0], 'ai_product_manager')
        self.assertEqual(normalize_title('Product Marketing Manager')['job_ids'][0], 'product_marketing_manager')
        self.assertEqual(normalize_title('Marketing Manager')['job_ids'][0], 'digital_marketing')

    def test_pm_profile_is_strong_for_pm_and_not_higher_for_product_owner(self):
        skills = normalize_skills(PM_SKILLS)
        results = {r['job'].id: r for r in get_results_for_user(skills, ['technology'])}
        pm = results['product_manager']
        self.assertEqual(pm['band'], 'strong')
        self.assertGreater(pm['score'], results['product_owner']['score'])

    def test_everyday_pm_wording_still_reaches_the_role(self):
        skills = normalize_skills(['Roadmap planning', 'Product strategy', 'Customer discovery', 'User interviews',
                                   'Success metrics', 'Product analytics', 'Stakeholder alignment', 'Scrum', 'Jira',
                                   'Market research'])
        results = {r['job'].id: r for r in get_results_for_user(skills, ['technology'])}
        self.assertEqual(results['product_manager']['band'], 'strong')

    def test_business_analyst_does_not_drift_into_product_manager(self):
        skills = normalize_skills(['Requirements gathering', 'Stakeholder management', 'User acceptance testing',
                                   'Process mapping', 'Jira', 'Agile Scrum', 'SQL', 'Data analysis'])
        results = {r['job'].id: r for r in get_results_for_user(skills, ['technology'])}
        self.assertNotEqual(results.get('product_manager', {}).get('band'), 'strong')
