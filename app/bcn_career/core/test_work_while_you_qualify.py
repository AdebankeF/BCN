"""Work while you qualify (Banks, 2026-12-05: free tools plan, tool 3): one public page per licensed role in
BRIDGES, listing the start-now roles, what the licence takes and what to do meanwhile, with a way into the app,
in the sitemap and llms.txt, and no figures, NOC codes or immigration pages."""
import json
import re

from django.core.management import call_command
from django.test import TestCase
from django.utils.html import escape

from .bridges import BRIDGES
from .models import JobTitle
from .skills_by_role import NOT_PUBLIC, role_name, role_slug
from .work_while_you_qualify import article, licensed_ids


class WorkWhileYouQualifyPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_jobs', verbosity=0)

    def page(self, job_id):
        return self.client.get(f'/careers/work-while-you-qualify/{role_slug(job_id)}/')

    def test_every_licensed_role_has_a_page_with_its_start_now_roles(self):
        self.assertGreater(len(licensed_ids()), 10)
        for job_id in licensed_ids():
            r = self.page(job_id)
            self.assertContains(r, 'Work while you qualify as', msg_prefix=job_id)
            for b in BRIDGES[job_id]:
                self.assertContains(r, escape(JobTitle.objects.get(id=b).title), msg_prefix=job_id)
            self.assertContains(r, 'href="/signup/"', msg_prefix=job_id)
            self.assertContains(r, f'href="/careers/skills/{role_slug(job_id)}/"', msg_prefix=job_id)

    def test_start_now_roles_link_to_their_skills_pages(self):
        r = self.page('pharmacist')
        self.assertContains(r, 'href="/careers/skills/pharmacy-assistant/"')

    def test_no_figures_or_noc(self):
        for job_id in licensed_ids():
            body = self.page(job_id).content.decode().split('<main')[-1].split('data-share')[0]
            self.assertNotIn('$', body, job_id)
            self.assertNotRegex(body, r'\d+\s?%|\bNOC\b', job_id)

    def test_immigration_and_unlicensed_roles_have_no_page(self):
        for job_id in list(NOT_PUBLIC) + ['data_analyst', 'pharmacy_assistant']:
            self.assertEqual(self.page(job_id).status_code, 404, job_id)
        self.assertEqual(self.client.get('/careers/work-while-you-qualify/registered_nurse/').status_code, 404)

    def test_index_lists_every_profession(self):
        html = self.client.get('/careers/work-while-you-qualify/').content.decode()
        for job_id in licensed_ids():
            self.assertIn(f'href="/careers/work-while-you-qualify/{role_slug(job_id)}/"', html)
        self.assertNotIn('Immigration', html)
        self.assertIn('"isAccessibleForFree": true', html)

    def test_names_and_articles(self):
        self.assertContains(self.page('physician'), 'Work while you qualify as a Physician')
        self.assertEqual(article('Insurance Broker'), 'an')
        self.assertEqual(role_name('Pharmacist (internationally trained)'), 'Pharmacist')

    def test_faq_schema_lists_the_start_now_roles(self):
        html = self.page('registered_nurse').content.decode()
        blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
        [faq] = [b for b in blocks if b.get('@type') == 'FAQPage']
        self.assertIn('Personal Support Worker', faq['mainEntity'][0]['acceptedAnswer']['text'])

    def test_skills_page_of_a_licensed_role_links_here(self):
        self.assertContains(self.client.get('/careers/skills/registered-nurse/'),
                            'href="/careers/work-while-you-qualify/registered-nurse/"')
        self.assertNotContains(self.client.get('/careers/skills/data-analyst/'), 'Work you can start while you qualify')

    def test_in_sitemap_footer_and_llms(self):
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('/careers/work-while-you-qualify/</loc>', body)
        self.assertIn('/careers/work-while-you-qualify/registered-nurse/</loc>', body)
        self.assertNotIn('/careers/work-while-you-qualify/immigration-consultant/', body)
        self.assertContains(self.client.get('/'), 'href="/careers/work-while-you-qualify/"')
        self.assertIn('/careers/work-while-you-qualify/', self.client.get('/llms.txt').content.decode())

    def test_immigration_consultant_keeps_all_its_bridges(self):
        self.assertEqual(BRIDGES['immigration_consultant'],
                         ['immigration_case_worker', 'settlement_worker', 'translator_interpreter'])
