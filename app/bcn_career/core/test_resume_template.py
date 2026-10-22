from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from .models import Profile, SkillProfile
from .views import RESUME_DOWNLOADS


class ResumeTemplatePageTests(TestCase):
    """Free ATS resume template (Banks, 2026-10-23): public, no account, linked from the key places."""

    def test_page_is_public_and_lists_every_download(self):
        r = self.client.get('/careers/resume-template/')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('A resume that hiring software can actually read', html)
        self.assertIn('Never put your SIN', html)
        for d in RESUME_DOWNLOADS:
            self.assertIn(d['file'], html)
            self.assertTrue((Path(settings.BASE_DIR) / 'static' / d['file']).is_file(), d['file'])
        self.assertNotIn('PureParse', html)

    def test_linked_from_home_emerging_and_footer_but_not_signup(self):
        call_command('seed_jobs', stdout=open('/dev/null', 'w'))
        for url in ['/', '/careers/emerging/']:
            self.assertGreaterEqual(self.client.get(url).content.decode().count('/careers/resume-template/'), 2, url)
        signup = self.client.get('/signup/').content.decode()
        self.assertEqual(signup.count('/careers/resume-template/'), 1)  # the site-wide footer only

    def test_in_sitemap(self):
        self.assertContains(self.client.get('/sitemap.xml'), '/careers/resume-template/')

    def test_low_read_banner_only_for_thin_resume_reads(self):
        user = User.objects.create_user('ada', 'ada@x.ca', 'Plantain-Harbour-7')
        Profile.objects.create(user=user)
        self.client.force_login(user)
        for skills, shown in [(['Excel', 'Payroll'], True), ([f'Skill {i}' for i in range(12)], False)]:
            sp = SkillProfile.objects.create(user=user, source='resume_upload', extracted_skills=skills)
            session = self.client.session
            session['skill_profile_id'] = str(sp.id)
            session.save()
            html = self.client.get('/skills/').content.decode()
            self.assertEqual('We could only read part of your resume' in html, shown, skills)
        sp = SkillProfile.objects.create(user=user, source='manual_entry', extracted_skills=['Excel'])
        session = self.client.session
        session['skill_profile_id'] = str(sp.id)
        session.save()
        self.assertNotIn('We could only read part', self.client.get('/skills/').content.decode())
