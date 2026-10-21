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


class TypoSweepTests(SimpleTestCase):
    """Whole-app typo sweep (Banks, 2026-10-21)."""

    def test_skill_counts_pluralize(self):
        skills = open('templates/screens/skills.html').read()
        self.assertIn('skill{{ skills|length|pluralize }}', skills)
        self.assertIn('Tap any skill to remove it', skills)
        self.assertNotIn('Untap', skills)
        self.assertIn('skill{{ total_skills|pluralize }}', open('templates/screens/results.html').read())
        self.assertIn('year{{ summary.years|pluralize }}', open('talent/templates/talent/opt_in.html').read())

    def test_canadian_licence_spelling_in_role_data(self):
        for path in ('core/management/commands/seed_jobs.py', 'core/views.py'):
            src = open(path).read()
            self.assertNotIn(' license', src.replace('licensed', ''), path)
            self.assertNotIn("' provincial", src, path)
        # "O11" is not a real course or designation; C11 is a CIP course (insuranceinstitute.ca)
        self.assertNotIn('O11', open('core/management/commands/seed_jobs.py').read())

    def test_no_known_typos(self):
        import pathlib
        for p in list(pathlib.Path('templates').rglob('*.*')) + list(pathlib.Path('talent/templates').rglob('*.*')) \
                + [pathlib.Path('core/resume_parser.py'), pathlib.Path('talent/emails.py')]:
            text = p.read_text()
            for typo in ('matchs', 'recognise', 'short path to closure'):
                self.assertNotIn(typo, text, f'{typo} in {p}')

    def test_intro_email_article(self):
        from talent.emails import _a_or_an
        self.assertEqual(_a_or_an('Office Administrator'), 'an')
        self.assertEqual(_a_or_an('AML Analyst'), 'an')
        self.assertEqual(_a_or_an('HR Coordinator'), 'an')
        self.assertEqual(_a_or_an('Bookkeeper'), 'a')
        self.assertEqual(_a_or_an('Project Coordinator'), 'a')


class SectorWaitlistNoteTests(TestCase):
    """The "Coming soon" note shows only when a sector really is coming soon (tester feedback, 2026-10-21)."""
    NOTE = 'will have a waitlist'

    def setUp(self):
        from django.contrib.auth.models import User
        self.client.force_login(User.objects.create_user('ada@x.ca', 'ada@x.ca', 'Longpass123!'))

    def test_hidden_when_every_sector_is_available(self):
        from unittest import mock
        from .models import SECTOR_CHOICES
        with mock.patch.dict('core.views.SECTOR_STATUS', {k: 'available' for k, _ in SECTOR_CHOICES}, clear=True):
            r = self.client.get('/sector/')
        self.assertNotContains(r, self.NOTE)
        self.assertNotContains(r, 'Coming soon')

    def test_shown_when_a_sector_is_coming_soon(self):
        from unittest import mock
        from .models import SECTOR_CHOICES
        status = {k: 'available' for k, _ in SECTOR_CHOICES}
        status[SECTOR_CHOICES[0][0]] = 'coming_soon'
        with mock.patch.dict('core.views.SECTOR_STATUS', status, clear=True):
            r = self.client.get('/sector/')
        self.assertContains(r, self.NOTE)
