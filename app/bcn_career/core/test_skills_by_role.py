"""Skills by role (Banks, 2026-12-05: free tools plan, tool 4): one public page per role in the app, built from
the role files the matcher uses, with a way into the app, in the sitemap and llms.txt, and no figures,
salaries, NOC codes or immigration pages."""
import json
import re

from django.core.management import call_command
from django.test import TestCase
from django.utils.html import escape

from .models import JobTitle
from .skills_by_role import NOT_PUBLIC, SECTOR_HEADINGS, public_note, role_name, role_slug


def main(html):
    return html.split('<main')[-1].split('</main>')[0]


class SkillsByRoleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def test_every_public_role_has_a_page_with_its_skills_and_a_way_into_the_app(self):
        jobs = JobTitle.objects.exclude(id__in=NOT_PUBLIC)
        self.assertGreater(jobs.count(), 100)
        for j in jobs:
            r = self.client.get(f'/careers/skills/{role_slug(j.id)}/')
            self.assertContains(r, escape(role_name(j.title)) + ' skills in Canada', msg_prefix=j.id)
            for s in j.core_skills:
                self.assertContains(r, escape(s), msg_prefix=j.id)
            self.assertContains(r, 'href="/signup/"', msg_prefix=j.id)

    def test_no_figures_salaries_or_noc_on_role_pages(self):
        for j in JobTitle.objects.exclude(id__in=NOT_PUBLIC):
            body = main(self.client.get(f'/careers/skills/{role_slug(j.id)}/').content.decode()).split('data-share')[0]
            self.assertNotIn('$', body, j.id)
            self.assertNotRegex(body, r'\d+\s?%|\bNOC\b', j.id)

    def test_seeding_twice_does_not_repeat_notes(self):
        call_command('seed_jobs', verbosity=0)
        gap = JobTitle.objects.get(id='real_estate_agent').terminology_gap
        self.assertEqual(gap.count('paid by commission'), 1)

    def test_immigration_roles_stay_off_the_public_pages(self):
        for job_id in NOT_PUBLIC:
            self.assertEqual(self.client.get(f'/careers/skills/{role_slug(job_id)}/').status_code, 404)
        self.assertNotContains(self.client.get('/careers/skills/'), 'Immigration')

    def test_noc_sentence_is_dropped_and_the_rest_kept(self):
        self.assertEqual(public_note('NOC 21221 (business systems specialists). Banks call it X.'), 'Banks call it X.')
        r = self.client.get('/careers/skills/business-systems-analyst/')
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'NOC')

    def test_index_lists_every_public_role_grouped_with_top_fields_first(self):
        html = self.client.get('/careers/skills/').content.decode()
        for j in JobTitle.objects.exclude(id__in=NOT_PUBLIC):
            self.assertIn(f'href="/careers/skills/{role_slug(j.id)}/"', html, j.id)
        headings = re.findall(r'<h2[^>]*>(.*?)</h2>', html)
        self.assertEqual(headings[:3], [h for _, h in SECTOR_HEADINGS[:3]])
        self.assertEqual({k for k, _ in SECTOR_HEADINGS}, set(JobTitle.objects.values_list('sector', flat=True)))

    def test_search_goes_straight_to_a_single_match(self):
        self.assertRedirects(self.client.get('/careers/skills/', {'q': 'AML analyst'}), '/careers/skills/aml-analyst/')

    def test_search_finds_titles_from_other_countries(self):
        r = self.client.get('/careers/skills/', {'q': 'Medical Officer'})
        self.assertContains(r, 'href="/careers/skills/physician/"')
        r = self.client.get('/careers/skills/', {'q': 'analyst'})
        self.assertContains(r, 'Roles that match')
        self.assertContains(r, 'Data Analyst')

    def test_unknown_search_and_page(self):
        self.assertContains(self.client.get('/careers/skills/', {'q': 'Chief vibes officer'}),
                            'We don\'t have "Chief vibes officer" yet')
        self.assertEqual(self.client.get('/careers/skills/nope/').status_code, 404)
        self.assertEqual(self.client.get('/careers/skills/data_analyst/').status_code, 404)

    def test_internationally_trained_is_left_out_of_the_name(self):
        self.assertContains(self.client.get('/careers/skills/physician/'), 'Physician skills in Canada')

    def test_faq_schema_matches_the_page(self):
        html = self.client.get('/careers/skills/data-analyst/').content.decode()
        blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
        [faq] = [b for b in blocks if b.get('@type') == 'FAQPage']
        self.assertEqual(faq['mainEntity'][0]['name'], 'What skills do employers in Canada ask for in Data Analyst jobs?')
        self.assertIn('SQL (advanced)', faq['mainEntity'][0]['acceptedAnswer']['text'])

    def test_index_says_it_is_free(self):
        html = self.client.get('/careers/skills/').content.decode()
        self.assertIn('"isAccessibleForFree": true', html)

    def test_in_sitemap_footer_and_llms(self):
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('/careers/skills/</loc>', body)
        self.assertIn('/careers/skills/aml-analyst/</loc>', body)
        self.assertNotIn('/careers/skills/immigration-consultant/', body)
        self.assertContains(self.client.get('/'), 'href="/careers/skills/"')
        self.assertIn('/careers/skills/', self.client.get('/llms.txt').content.decode())

    def test_job_title_pages_link_to_role_skills(self):
        r = self.client.get('/careers/job-titles/staff-accountant/')
        self.assertRegex(r.content.decode(), r'href="/careers/skills/[a-z-]+/"')
