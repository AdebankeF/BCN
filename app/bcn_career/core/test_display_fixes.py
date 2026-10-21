from django.template import Context, Template
from django.test import SimpleTestCase, TestCase


class DisplayFixTests(SimpleTestCase):
    def test_sector_label(self):
        out = Template('{% load bcn %}{{ c|sector_label }}').render(Context({'c': 'insurance_accounting'}))
        self.assertEqual(out, 'Insurance &amp; Accounting')

    def test_unknown_sector_falls_back_to_code(self):
        self.assertEqual(Template('{% load bcn %}{{ c|sector_label }}').render(Context({'c': 'x'})), 'x')

    def test_skill_chips_strike_only_unchecked(self):
        html = open('templates/screens/skills.html').read()
        self.assertNotIn('has-[:checked]:line-through', html)
        self.assertIn('has-[:checked]:no-underline', html)

    def test_matches_plural(self):
        out = Template('{{ n }} close match{{ n|pluralize:"es" }}').render(Context({'n': 3}))
        self.assertEqual(out, '3 close matches')
        self.assertIn('pluralize:"es"', open('templates/screens/cta.html').read())


class LandingTests(TestCase):
    def test_no_unconfirmed_profile_count(self):
        self.assertNotContains(self.client.get('/'), 'real newcomer profiles')
