from django.core.management import call_command
from django.test import TestCase

from .matching import get_results_for_user, held_certifications, score_match
from .models import JobTitle

# CAMS is preferred, not required (2026-10 audit), so the cap without it is 85
AML_FULL = ['Transaction monitoring', 'KYC', 'Risk assessment', 'FINTRAC knowledge',
            'Case management', 'Excel', 'Report writing', 'Sanctions screening', 'Power BI', 'SQL']


class CertCapTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def job(self, job_id):
        return JobTitle.objects.get(id=job_id)

    def test_member_without_cert_is_capped(self):
        r = score_match(AML_FULL, self.job('aml_analyst'))
        self.assertEqual(r['score'], 85)
        self.assertTrue(r['cert_capped'])
        self.assertEqual(r['missing_certifications'], ['CAMS (preferred)'])

    def test_member_holding_cert_is_not_capped(self):
        for skills, credential in [(AML_FULL + ['CAMS'], ''),
                                   (AML_FULL + ['CAMS certified'], ''),
                                   (AML_FULL, 'CAMS'),
                                   (AML_FULL, 'Certified Anti-Money Laundering Specialist (CAMS)')]:
            r = score_match(skills, self.job('aml_analyst'), credential)
            self.assertFalse(r['cert_missing'], (skills, credential))
            self.assertFalse(r['cert_capped'])
            self.assertEqual(r['score'], 100)
            self.assertEqual(r['missing_certifications'], [])

    def test_skill_that_shares_the_cert_name_is_not_proof(self):
        # "AWS" is a cloud skill for this job, and "CPA enrollment" a skill for the other
        # "AWS" is a cloud skill for this job, so on its own it doesn't prove the certification
        dev = score_match(['Linux', 'AWS', 'Terraform'], self.job('devops_cloud'))
        self.assertTrue(dev['cert_missing'])
        dev = score_match(['Linux', 'AWS Certified Solutions Architect'], self.job('devops_cloud'))
        self.assertFalse(dev['cert_missing'])

    def test_either_alternative_counts(self):
        self.assertEqual(held_certifications([], 'Canadian Securities Course (CSC)', self.job('compliance_officer')),
                         ['CAMS or CSC (preferred)'])
        held = held_certifications([], 'ITIL Foundation certificate', self.job('it_support'))
        self.assertEqual(held, ['ITIL Foundation (preferred)'])
        r = score_match(['Windows'], self.job('it_support'), 'ITIL Foundation certificate')
        self.assertEqual(r['missing_certifications'], ['CompTIA A+ (preferred)'])

    def test_boosts_never_lift_a_capped_score(self):
        results = get_results_for_user(AML_FULL, ['finance'], target_title='AML Analyst',
                                        current_title='Compliance Officer')
        aml = next(r for r in results if r['job'].id == 'aml_analyst')
        self.assertEqual(aml['score'], 85)
        self.assertTrue(aml['cert_capped'])

    def test_credential_boost_respects_cap(self):
        skills = ['Financial reporting', 'IFRS', 'Excel', 'Variance analysis', 'Power BI', 'SAP',
                  'Stakeholder communication']
        results = get_results_for_user(skills, ['finance'], highest_credential='ICAN')
        fa = next(r for r in results if r['job'].id == 'financial_analyst')
        self.assertLessEqual(fa['score'], 85)

    def test_cap_lifted_when_member_holds_cert_even_with_boost(self):
        results = get_results_for_user(AML_FULL + ['CAMS'], ['finance'], target_title='AML Analyst')
        aml = next(r for r in results if r['job'].id == 'aml_analyst')
        self.assertEqual(aml['score'], 100)
        self.assertEqual(aml['band'], 'strong')

    def test_card_says_one_cert_is_enough(self):
        from django.template.loader import render_to_string
        r = {'job_title': 'Compliance Officer', 'sector': 'finance', 'band': 'close', 'score': 70, 'cert_capped': True, 'cert_cap': 70,
             'missing_certifications': ['CAMS', 'CRCM'], 'core_matched': [], 'total_core': 4}
        html = render_to_string('components/match_card.html', {'r': r})
        self.assertIn('Employers ask for CAMS or CRCM. Without it, your score can', html)


class PreferredCertWordingTests(TestCase):
    """A preferred certificate isn't described as required (first-user QA, 2026-10-28)."""
    def test_preferred_cap_says_prefer(self):
        from django.template.loader import render_to_string
        r = {'job_title': 'Bookkeeper', 'sector': 'finance', 'band': 'close', 'score': 85, 'cert_capped': True,
             'cert_cap': 85, 'missing_certifications': ['Certified Professional Bookkeeper, CPB (preferred)'],
             'core_matched': [], 'total_core': 5}
        html = render_to_string('components/match_card.html', {'r': r})
        self.assertIn('Employers prefer Certified Professional Bookkeeper, CPB.', html)
        self.assertNotIn('(preferred)', html)
