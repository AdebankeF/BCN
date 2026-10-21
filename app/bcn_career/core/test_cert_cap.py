from django.core.management import call_command
from django.test import TestCase

from .matching import get_results_for_user, held_certifications, score_match
from .models import JobTitle

AML_FULL = ['Transaction monitoring', 'KYC', 'Risk assessment', 'FINTRAC knowledge',
            'Case management', 'Excel', 'Report writing', 'Stakeholder communication']


class CertCapTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def job(self, job_id):
        return JobTitle.objects.get(id=job_id)

    def test_member_without_cert_is_capped(self):
        r = score_match(AML_FULL, self.job('aml_analyst'))
        self.assertEqual(r['score'], 70)
        self.assertTrue(r['cert_capped'])
        self.assertEqual(r['missing_certifications'], ['CAMS'])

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
        dev = score_match(['Python', 'AWS', 'Git', 'Agile'], self.job('software_developer'))
        self.assertTrue(dev['cert_missing'])
        fa = score_match(['CPA'], self.job('financial_analyst'))
        self.assertTrue(fa['cert_missing'])
        dev = score_match(['Python', 'AWS Certified Developer'], self.job('software_developer'))
        self.assertFalse(dev['cert_missing'])

    def test_either_alternative_counts(self):
        self.assertEqual(held_certifications(['CRCM'], '', self.job('compliance_officer')),
                         ['CAMS or CRCM'])
        held = held_certifications([], 'ITIL Foundation certificate', self.job('it_support'))
        self.assertEqual(held, ['ITIL Foundation'])
        r = score_match(['Windows'], self.job('it_support'), 'ITIL Foundation certificate')
        self.assertEqual(r['missing_certifications'], ['CompTIA A+'])

    def test_boosts_never_lift_a_capped_score(self):
        results = get_results_for_user(AML_FULL, ['finance'], target_title='AML Analyst',
                                        current_title='Compliance Officer')
        aml = next(r for r in results if r['job'].id == 'aml_analyst')
        self.assertEqual(aml['score'], 70)
        self.assertTrue(aml['cert_capped'])
        self.assertEqual(aml['band'], 'close')

    def test_credential_boost_respects_cap(self):
        skills = ['Financial reporting', 'IFRS', 'Excel', 'Variance analysis', 'Power BI', 'SAP',
                  'Stakeholder communication']
        results = get_results_for_user(skills, ['finance'], highest_credential='ICAN')
        fa = next(r for r in results if r['job'].id == 'financial_analyst')
        self.assertLessEqual(fa['score'], 70)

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
        self.assertIn('CAMS or CRCM', html)
        self.assertIn('You only need one of these', html)
        r['missing_certifications'] = ['CAMS']
        self.assertNotIn('You only need one of these', render_to_string('components/match_card.html', {'r': r}))
