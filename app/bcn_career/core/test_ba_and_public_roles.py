import io
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from . import resume_parser
from .matching import get_results_for_user, score_match
from .models import JobTitle
from .normalize import normalize_skills, normalize_title

# A typical Business Analyst resume, in the phrasing members actually use
BA_RESUME = """Business Analyst. Elicited business requirements from stakeholders and wrote BRDs.
Led user acceptance testing (UAT). Process mapping in Visio and BPMN; gap analysis.
Stakeholder management across operations, compliance and IT. Agile Scrum ceremonies, user stories in Jira.
SQL queries and Excel pivot tables, Power BI dashboards for KPI tracking. Documentation of processes.
Data analysis. Report writing. Change management. Project management. Communication, risk assessment,
problem solving."""


def resume_skills(text):
    with mock.patch.object(resume_parser, 'extract_text_from_pdf', return_value=text):
        skills, _, _ = resume_parser.extract_skills(io.BytesIO(b''), 'pdf')
    return skills


class BusinessAnalystMatchTests(TestCase):
    """Beta feedback (2026-10-21): a Business Analyst got no match above 50% and one weak one."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_resume_keeps_short_specific_skills(self):
        # The old 12-skill cap kept the longest phrases and dropped Jira and SQL
        skills = resume_skills(BA_RESUME)
        for s in ('Jira', 'SQL', 'Requirements gathering', 'User acceptance testing (UAT)'):
            self.assertIn(s, skills)
        self.assertLessEqual(len(skills), resume_parser.MAX_RESUME_SKILLS)

    def test_resume_skills_follow_document_order(self):
        skills = resume_skills('Jira and SQL. Later: stakeholder communication.')
        self.assertLess(skills.index('Jira'), skills.index('Stakeholder communication'))

    def test_ba_sees_business_analyst_from_any_sector(self):
        skills = resume_skills(BA_RESUME)
        for sectors in (['technology'], ['public_sector'], []):
            results = {r['job'].id: r for r in get_results_for_user(
                skills, sectors, target_title='Business Analyst', current_title='Senior Business Analyst')}
            self.assertIn('business_analyst', results, sectors)
            self.assertGreaterEqual(results['business_analyst']['score'], 80, sectors)

    def test_ba_gets_business_systems_analyst_in_technology(self):
        results = {r['job'].id: r for r in get_results_for_user(resume_skills(BA_RESUME), ['technology'])}
        self.assertIn('business_systems_analyst', results)
        self.assertGreaterEqual(results['business_systems_analyst']['score'], 50)

    def test_ba_certs_are_preferred_so_cap_is_85(self):
        job = JobTitle.objects.get(id='business_analyst')
        r = score_match(resume_skills(BA_RESUME), job)
        self.assertEqual(r['cert_cap'], 85)
        r = score_match(resume_skills(BA_RESUME), job, highest_credential='CBAP')
        self.assertFalse(r['cert_missing'])

    def test_one_word_title_does_not_name_a_job(self):
        # "Analyst" alone must not pull in every analyst job at 30%
        results = get_results_for_user(['Excel'], ['legal'], current_title='Analyst')
        self.assertEqual(results, [])


class NewRolesTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_public_sector_policy_analyst(self):
        skills = ['Policy research', 'Briefing note writing', 'Public consultation', 'Report writing',
                  'Policy formulation', 'Data analysis']
        results = {r['job'].id: r for r in get_results_for_user(skills, ['public_sector'])}
        self.assertIn('policy_analyst', results)
        self.assertEqual(results['policy_analyst']['band'], 'strong')
        self.assertIn('Canadian citizens', results['policy_analyst']['special_warning'])

    def test_monitoring_and_evaluation_titles_map_to_their_own_role(self):
        for title in ('M&E Officer', 'Monitoring and Evaluation Officer', 'MEL Specialist',
                      'Monitoring & Evaluation Advisor'):
            job_ids = normalize_title(title)['job_ids']
            self.assertEqual(job_ids[0], 'monitoring_and_evaluation_officer', title)
            self.assertIn('program_officer', job_ids, title)

    def test_monitoring_and_evaluation_profile_finds_the_role(self):
        skills = ['Monitoring and evaluation', 'Program evaluation', 'Data collection', 'Data analysis',
                  'Report writing']
        results = {r['job'].id for r in get_results_for_user(skills, ['public_sector'])}
        self.assertIn('monitoring_and_evaluation_officer', results)

    def test_monitoring_and_evaluation_has_no_certification_gate(self):
        job = JobTitle.objects.get(id='monitoring_and_evaluation_officer')
        self.assertEqual(job.missing_certifications, [])
        self.assertEqual(job.max_score_without_cert, 100)
        self.assertTrue(job.summary)
        self.assertTrue(job.day_to_day)

    def test_monitoring_and_evaluation_resume_wording_is_recognised(self):
        # International M&E wording matched only Excel before (6%)
        skills = ['Logframe', 'Baseline survey', 'Impact evaluation', 'Kobo Toolbox', 'Microsoft Excel']
        results = {r['job'].id for r in get_results_for_user(skills, ['public_sector'])}
        self.assertIn('monitoring_and_evaluation_officer', results)

    def test_monitoring_and_evaluation_report_writing_is_core(self):
        job = JobTitle.objects.get(id='monitoring_and_evaluation_officer')
        self.assertIn('Report writing', job.core_skills)
        self.assertNotIn('Report writing', job.supporting_skills)
        self.assertIn('Funder reporting', job.supporting_skills)
        self.assertIn('Funder reporting', normalize_skills(['Donor reporting']))

    def test_programme_officer_still_maps_to_program_officer(self):
        self.assertEqual(normalize_title('Programme Officer')['job_ids'][0], 'program_officer')
        job = JobTitle.objects.get(id='program_officer')
        self.assertTrue(job.summary)
        self.assertNotIn('M&E Officer', job.terminology_gap)

    def test_nigerian_banker_titles_reach_banking_roles(self):
        self.assertIn('personal_banking_advisor', normalize_title('Relationship Officer')['job_ids'])
        self.assertEqual(normalize_title('Credit Officer')['job_ids'][0], 'credit_analyst')
        self.assertEqual(normalize_title('Risk Officer')['job_ids'][0], 'operational_risk_analyst')
        self.assertEqual(normalize_title('Internal Auditor')['job_ids'][0], 'internal_auditor')
        # "Evaluation Officer" belongs to M&E, but not when it's a credit title
        self.assertEqual(normalize_title('Credit Evaluation Officer')['job_ids'][0], 'credit_analyst')
        self.assertEqual(normalize_title('Credit Evaluation and Monitoring Officer')['job_ids'][0],
                         'credit_analyst')
        for title in ('M&E Officer', 'Evaluation Officer'):
            self.assertEqual(normalize_title(title)['job_ids'][0], 'monitoring_and_evaluation_officer', title)

    def test_llm_developer(self):
        skills = ['Python', 'LLMs', 'RAG', 'AI agents', 'Prompt engineering', 'REST APIs', 'LangChain', 'Pinecone',
                  'LLM evaluation', 'AWS']
        results = {r['job'].id: r for r in get_results_for_user(skills, ['technology'])}
        self.assertEqual(results['ai_llm_developer']['score'], 100)

    def test_ai_titles(self):
        self.assertEqual(normalize_title('GenAI Engineer')['job_ids'][0], 'ai_llm_developer')
        self.assertEqual(normalize_title('MLOps Engineer')['job_ids'][0], 'mlops_specialist')
        self.assertEqual(normalize_title('Machine Learning Engineer')['job_ids'][0], 'data_scientist')
        self.assertEqual(normalize_title('AI Governance Lead')['job_ids'][0], 'ai_governance_analyst')

    def test_financial_advisor_licence_caps_at_70(self):
        job = JobTitle.objects.get(id='financial_advisor')
        skills = ['Financial planning', 'Mutual funds', 'Client needs assessment', 'RRSP and TFSA retirement planning',
                  'Regulatory compliance', 'CRM software']
        self.assertEqual(score_match(skills, job)['score'], 70)
