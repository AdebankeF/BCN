"""Design rules for every template (UI audit, 2026-10-24): no generic "AI-made" styling.

The list is short on purpose. Each pattern below is decoration with no job on these screens; the
audit in the BCN App project explains each one. If a screen truly needs one, change the rule here
and say why in CLAUDE.md, so the next person knows it was a choice.
"""
import re
from pathlib import Path

from django.test import SimpleTestCase

TEMPLATES = Path(__file__).resolve().parent.parent
BANNED = {
    'linear-gradient': 'gradient fill: use one solid brand colour',
    'bg-gradient-': 'gradient fill: use one solid brand colour',
    'backdrop-blur': 'frosted glass: use a solid surface',
    'group-hover:translate': 'sliding hover arrow: change colour only',
    'hover:shadow': 'glow on hover: change colour only',
    'transition-all': 'animates layout: use transition-colors',
    ' infinite': 'looping animation: nothing on these screens loops',
}


def template_files():
    return [p for p in TEMPLATES.rglob('templates/**/*.html')]


# Tracked caps stay allowed for the footer's column labels, which match the main website's footer
HEADING_CAPS = re.compile(r'<h[1-6][^>]*uppercase tracking')


class DesignRulesTests(SimpleTestCase):
    def test_templates_found(self):
        self.assertGreater(len(template_files()), 20)

    def test_no_banned_patterns(self):
        problems = []
        for path in template_files():
            for n, line in enumerate(path.read_text().splitlines(), 1):
                for pattern, why in BANNED.items():
                    if pattern in line:
                        problems.append(f'{path.relative_to(TEMPLATES)}:{n}: {why}')
                if HEADING_CAPS.search(line):
                    problems.append(f'{path.relative_to(TEMPLATES)}:{n}: all-caps heading: use sentence case')
        self.assertEqual(problems, [])

    def test_entrance_animation_is_a_plain_fade_and_respects_reduced_motion(self):
        base = (TEMPLATES / 'templates' / 'base.html').read_text()
        keyframes = re.search(r'@keyframes fade-in \{(.*?)\}\s*\}', base, re.S).group(1)
        self.assertNotIn('transform', keyframes)
        self.assertIn('prefers-reduced-motion', base)

    def test_landing_headline_is_one_colour(self):
        landing = (TEMPLATES / 'templates' / 'screens' / 'landing.html').read_text()
        h1 = landing[landing.index('<h1'):landing.index('</h1>')]
        self.assertNotIn('<span', h1)
