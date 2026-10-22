from django.core.management import call_command
from django.test import TestCase

from .jobs_comms_engagement import COMMS_JOBS
from .matching import score_match
from .models import JobTitle
from .normalize import normalize_title
from .resume_parser import skills_from_text
from .role_summaries import ROLE_INFO
from .us_titles import US_TITLES

COMMS_RESUME = """
Community manager and communications professional. Founder & Community Lead: built and ran professional
communities across WhatsApp community channels, LinkedIn and YouTube; designed partner events, expert sessions
and virtual event operations; negotiated corporate partnerships, building relationships with industry
stakeholders; tracked community health through engagement data and turned it into stakeholder reporting.
Internal Communications Specialist: managed employee listening programs; led issues and crisis communications
and message development with stakeholder coordination; created communications playbooks and content guidelines;
reported on communications performance. Built a SharePoint intranet. Content creation for professional audiences.
"""


class CommsRolesTests(TestCase):
    """Communications, community and stakeholder roles (Banks, 2026-10-23)."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))

    def test_roles_have_summaries_and_us_titles(self):
        for job in COMMS_JOBS:
            self.assertTrue(JobTitle.objects.filter(id=job['id']).exists(), job['id'])
            self.assertIn(job['id'], ROLE_INFO, job['id'])
            self.assertIn(job['id'], US_TITLES, job['id'])

    def test_comms_resume_finds_strong_matches(self):
        skills = skills_from_text(COMMS_RESUME)
        for role in ['community_manager', 'internal_comms_specialist', 'stakeholder_engagement_advisor']:
            self.assertGreaterEqual(score_match(skills, JobTitle.objects.get(id=role))['score'], 80, role)
        self.assertGreaterEqual(score_match(skills, JobTitle.objects.get(id='issues_management_advisor'))['score'], 50)

    def test_titles_map(self):
        self.assertEqual(normalize_title('Internal Communications Specialist')['job_ids'][0],
                         'internal_comms_specialist')
        self.assertEqual(normalize_title('Issues Management Advisor')['job_ids'][0], 'issues_management_advisor')
        self.assertEqual(normalize_title('Community Lead')['job_ids'][0], 'community_manager')
        self.assertEqual(normalize_title('Head, Corporate Affairs')['job_ids'][0], 'government_relations_advisor')
        self.assertIn('stakeholder_engagement_advisor', normalize_title('Communications Officer')['job_ids'])

    def test_ai_risk_does_not_count_as_third_party_risk(self):
        result = score_match(['AI risk assessment'], JobTitle.objects.get(id='third_party_risk_analyst'))
        self.assertNotIn('Third-party risk', result['core_matched'])
