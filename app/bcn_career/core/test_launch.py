import os
import shutil
import tempfile
from io import StringIO

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import TestCase, override_settings

from .launch import run_checks
from .models import GapReport, Profile, ShareToken, SkillProfile


class LaunchToolsTests(TestCase):
    def setUp(self):
        self.media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media)
        self.override = override_settings(MEDIA_ROOT=self.media)
        self.override.enable()
        self.addCleanup(self.override.disable)
        self.u = User.objects.create_user('a@x.ca', 'a@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=self.u, linkedin_url='javascript:alert(1)')
        self.sp = SkillProfile.objects.create(user=self.u, source='resume_upload', extracted_skills=['Excel'])
        # A resume stored the old way, under the member's own name
        os.makedirs(os.path.join(self.media, 'resumes'))
        with open(os.path.join(self.media, 'resumes', 'Ada_Okafor_Resume.pdf'), 'wb') as f:
            f.write(b'%PDF-1.4 old')
        self.sp.resume_file.name = 'resumes/Ada_Okafor_Resume.pdf'
        self.sp.save()
        with open(os.path.join(self.media, 'resumes', 'orphan.pdf'), 'wb') as f:
            f.write(b'%PDF-1.4 orphan')
        gr = GapReport.objects.create(user=self.u, skill_profile=self.sp, results=[])
        self.old = ShareToken.objects.create(user=self.u, gap_report=gr, token='bcn-0123456789ab')
        self.new = ShareToken.objects.create(user=self.u, gap_report=gr, token='bcn-' + 'x' * 22)

    def failing(self):
        return {name for ok, name, _ in run_checks() if not ok}

    def test_check_flags_leftovers_then_fixups_clear_them(self):
        before = self.failing()
        self.assertIn('No share links from before the fix are active', before)
        self.assertIn('No unsafe profile links stored', before)
        self.assertIn('Every stored resume has a random name and an owner', before)

        out = StringIO()
        call_command('launch_fixups', stdout=out)  # dry run changes nothing
        self.assertIn('Would fix: 1 old share links', out.getvalue())
        self.old.refresh_from_db()
        self.assertTrue(self.old.is_active)

        call_command('launch_fixups', '--apply', stdout=StringIO())
        after = self.failing()
        self.assertNotIn('No share links from before the fix are active', after)
        self.assertNotIn('No unsafe profile links stored', after)
        self.assertNotIn('Every stored resume has a random name and an owner', after)
        self.old.refresh_from_db(); self.new.refresh_from_db()
        self.assertFalse(self.old.is_active)
        self.assertTrue(self.new.is_active)  # links made after the fix stay on
        self.sp.refresh_from_db()
        self.assertNotIn('Okafor', self.sp.resume_file.name)
        self.assertEqual(os.listdir(os.path.join(self.media, 'resumes')),
                         [os.path.basename(self.sp.resume_file.name)])

    def test_settings_checks_fail_on_placeholder_config(self):
        with override_settings(DEBUG=True, SECRET_KEY='django-insecure-change-me-in-production',
                               ALLOWED_HOSTS=['*']):
            failing = self.failing()
        for name in ['DEBUG is off', 'Secret key is a real, rotated key', 'Allowed hosts are restricted']:
            self.assertIn(name, failing)

    def test_default_admin_password_flagged(self):
        User.objects.create_superuser('admin', 'admin@x.ca', 'admin123')
        self.assertIn('No admin uses a default password', self.failing())

    def test_only_owner_downloads_resume(self):
        self.sp.resume_file.save('r.pdf', ContentFile(b'%PDF-1.4 mine'))
        self.client.force_login(self.u)
        r = self.client.get('/profile/resume/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(b''.join(r.streaming_content), b'%PDF-1.4 mine')
        other = User.objects.create_user('b@x.ca', 'b@x.ca', 'longpass123')
        Profile.objects.create(user=other)
        self.client.force_login(other)
        self.assertEqual(self.client.get('/profile/resume/').status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get('/profile/resume/').status_code, 302)


class SiteCssCheckTests(TestCase):
    def check(self):
        return {name: (ok, ev) for ok, name, ev in run_checks()}['Site CSS is built and collected (deploy/build_css.sh)']

    def test_fails_without_built_css_then_passes(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        with override_settings(STATIC_ROOT=root):
            ok, evidence = self.check()
            self.assertFalse(ok)
            self.assertIn('missing', evidence)
            os.makedirs(os.path.join(root, 'css'))
            with open(os.path.join(root, 'css', 'app.css'), 'w') as f:
                f.write('.bg-bcn-green{background-color:#1f7b44}')
            self.assertTrue(self.check()[0])
