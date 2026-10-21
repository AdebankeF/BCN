from django.core.management import call_command
from django.test import TestCase

from .matching import matching_skill, score_match
from .models import JobTitle


class StrictMatchingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_generic_word_alone_never_matches(self):
        for required in ['CRM software', 'Relationship management', 'Account management',
                         'Vendor management', 'Classroom management']:
            self.assertIsNone(matching_skill(['management'], required), required)
        self.assertIsNone(matching_skill(['Customer service'], 'CRM software'))
        self.assertIsNone(matching_skill(['Customer service'], 'Ticketing systems (ServiceNow or Zendesk)'))
        self.assertIsNone(matching_skill(['Data'], 'Data analysis'))

    def test_words_from_different_skills_are_not_combined(self):
        self.assertIsNone(matching_skill(['Transaction processing', 'Process monitoring'],
                                         'Transaction monitoring'))

    def test_real_matches_still_count(self):
        cases = [
            ('ServiceNow', 'Ticketing systems (ServiceNow or Zendesk)'),
            ('KYC', 'KYC/KYB'),
            ('Excel', 'Excel (advanced)'),
            ('SQL', 'SQL basics'),
            ('Salesforce', 'CRM software (Salesforce or HubSpot)'),
            ('CRM', 'CRM software'),
            ('Workday', 'HRIS (Workday, BambooHR, or similar)'),
            ('Windows 10', 'Windows OS'),
            ('Variance analysis', 'Variance analysis'),
            ('Communication', 'Communication'),
        ]
        for mine, required in cases:
            self.assertEqual(matching_skill([mine], required), mine, required)

    def test_gap_card_says_which_skill_matched(self):
        r = score_match(['ServiceNow', 'Microsoft 365'], JobTitle.objects.get(id='it_support'))
        self.assertEqual(r['matched_from']['Ticketing systems (ServiceNow or Zendesk)'], 'ServiceNow')

    def test_foreign_phrasing_credited_to_members_own_words(self):
        r = score_match(['Deposit mobilisation'], JobTitle.objects.get(id='client_relations'))
        self.assertEqual(r['matched_from']['Account management'], 'Deposit mobilisation')

    def test_one_vague_skill_no_longer_inflates_scores(self):
        top = max(score_match(['management'], j)['score'] for j in JobTitle.objects.all())
        self.assertEqual(top, 0)
