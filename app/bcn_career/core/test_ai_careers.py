from django.core.management import call_command
from django.test import TestCase

from .matching import get_results_for_user, score_match
from .models import SECTOR_CHOICES, SECTOR_STATUS, JobTitle
from .normalize import normalize_skills, normalize_title

AI_ROLES = {'ai_safety_researcher', 'ai_evals_red_team', 'ai_policy_analyst', 'trust_safety_specialist',
            'ai_trainer', 'ai_adoption_lead', 'ml_research_scientist',
            'ai_llm_developer', 'mlops_specialist', 'ai_product_manager'}


class AICareersTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_ai_sector_is_selectable(self):
        self.assertIn(('ai', 'AI & Machine Learning'), SECTOR_CHOICES)
        self.assertEqual(SECTOR_STATUS['ai'], 'complete')

    def test_ai_sector_holds_all_ai_roles(self):
        self.assertEqual(set(JobTitle.objects.filter(sector='ai').values_list('id', flat=True)), AI_ROLES)

    def test_governance_role_stays_with_banks(self):
        self.assertEqual(JobTitle.objects.get(id='ai_governance_analyst').sector, 'finance')

    def test_aml_investigator_matches_trust_and_safety(self):
        skills = normalize_skills(['Fraud investigation', 'Case management', 'Risk assessment',
                                   'Compliance monitoring', 'Report writing'])
        self.assertGreaterEqual(score_match(skills, JobTitle.objects.get(id='trust_safety_specialist'))['score'], 50)

    def test_qa_tester_matches_evals(self):
        skills = normalize_skills(['Software testing', 'Python', 'LLM evaluation', 'Report writing'])
        self.assertGreaterEqual(score_match(skills, JobTitle.objects.get(id='ai_evals_red_team'))['score'], 50)

    def test_ai_roles_appear_for_members_choosing_ai(self):
        skills = normalize_skills(['Data annotation', 'Writing and editing', 'Attention to detail',
                                   'Quality control', 'Accounting'])
        ids = [r['job'].id for r in get_results_for_user(skills, ['ai'])]
        self.assertIn('ai_trainer', ids)

    def test_title_translations(self):
        self.assertEqual(normalize_title('Content Moderator')['job_ids'][0], 'trust_safety_specialist')
        self.assertEqual(normalize_title('Red Teamer')['job_ids'][0], 'ai_evals_red_team')
        self.assertEqual(normalize_title('Data Annotator')['job_ids'][0], 'ai_trainer')
        self.assertEqual(normalize_title('Alignment Researcher')['job_ids'][0], 'ai_safety_researcher')
        self.assertEqual(normalize_title('AI Governance Lead')['job_ids'][0], 'ai_governance_analyst')

    def test_pytorch_still_counts_for_data_science(self):
        self.assertIn('ML frameworks (scikit-learn or TensorFlow or PyTorch)', normalize_skills(['PyTorch']))

    def test_gig_warning_on_ai_trainer(self):
        self.assertIn('Never pay', JobTitle.objects.get(id='ai_trainer').special_warning)
