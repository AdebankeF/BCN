from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from .landing_samples import SAMPLE_PAIRS
from .models import JobTitle


class LandingSamplesTests(TestCase):
    def test_every_pair_renders_and_none_is_aml(self):
        for pair in SAMPLE_PAIRS:
            with mock.patch('core.views.random.choice', return_value=pair):
                html = self.client.get('/').content.decode()
            for r in pair:
                self.assertIn(r['title'], html)
            self.assertNotIn('AML', html)
            self.assertIn('Sample results', html)

    def test_samples_are_real_roles_from_different_sectors(self):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))
        titles = dict(JobTitle.objects.values_list('title', 'sector'))
        for pair in SAMPLE_PAIRS:
            sectors = [titles[r['title']] for r in pair]
            self.assertEqual(len(set(sectors)), 2, pair)
