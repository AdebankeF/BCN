from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from .landing_samples import SAMPLES
from .models import JobTitle


class LandingSamplesTests(TestCase):
    def test_every_sample_renders_as_one_labelled_card(self):
        for sample in SAMPLES:
            with mock.patch('core.views.random.choice', return_value=sample):
                html = self.client.get('/').content.decode()
            self.assertIn(sample['title'], html)
            self.assertIn(f"{sample['score']}%", html)
            self.assertIn(sample['note'], html)
            self.assertEqual(html.count('data-sample-card'), 1)
            self.assertIn('Sample result', html)
            self.assertNotIn('AML', html)

    def test_samples_are_real_roles_from_several_fields(self):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))
        sectors = dict(JobTitle.objects.values_list('title', 'sector'))
        for sample in SAMPLES:
            self.assertEqual(sectors[sample['title']], sample['sector'], sample['title'])
        self.assertGreaterEqual(len({s['sector'] for s in SAMPLES}), 4)
