import re

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import MAX_YEARS_EXPERIENCE, Profile, SkillProfile


class YearsOfExperienceTests(TestCase):
    """Years of experience on the quick-questions form: 0 to MAX_YEARS_EXPERIENCE only."""

    def setUp(self):
        self.u = User.objects.create_user('y@x.ca', 'y@x.ca', 'longpass123')
        Profile.objects.create(user=self.u, target_sectors=['finance'], journey_stage='been_here')
        self.client.force_login(self.u)

    def post(self, years):
        return self.client.post('/resume/', {'mode': 'manual', 'top_skills': 'Excel, SQL',
                                             'years_experience': years, 'current_title': 'Analyst'})

    def test_html_input_limits_range(self):
        html = self.client.get('/resume/').content.decode()
        tag = re.search(r'<input type="number" name="years_experience"[^>]*>', html).group(0)
        self.assertIn('min="0"', tag)
        self.assertIn(f'max="{MAX_YEARS_EXPERIENCE}"', tag)

    def test_valid_values_saved(self):
        for years, expected in (('0', 0), ('8', 8), (str(MAX_YEARS_EXPERIENCE), MAX_YEARS_EXPERIENCE), ('', None)):
            r = self.post(years)
            self.assertRedirects(r, '/skills/', fetch_redirect_response=False)
            self.assertEqual(SkillProfile.objects.latest('created_at').years_experience, expected)

    def test_invalid_values_rejected_and_nothing_saved(self):
        for years in ('-1', '-25', str(MAX_YEARS_EXPERIENCE + 1), '999999999999', '2.5', 'abc', '²'):
            r = self.post(years)
            self.assertContains(r, f'from 0 to {MAX_YEARS_EXPERIENCE}', msg_prefix=years)
            self.assertFalse(SkillProfile.objects.exists(), years)

    def test_error_keeps_manual_form_open_with_answers(self):
        r = self.post('-3')
        self.assertContains(r, 'data-start-open')  # static/js/resume.js opens the form
        self.assertContains(r, 'value="Excel, SQL"')
        self.assertContains(r, 'value="Analyst"')

    def test_model_validation_blocks_out_of_range(self):
        for years in (-1, MAX_YEARS_EXPERIENCE + 1):
            sp = SkillProfile(user=self.u, source='manual_entry', years_experience=years)
            with self.assertRaises(ValidationError):
                sp.full_clean()
