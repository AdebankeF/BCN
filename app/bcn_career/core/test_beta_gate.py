"""Banks's beta gate: one member goes signup -> Word resume -> result -> share ->
link off -> delete account, with every step behaving as promised."""
import os
import shutil
import tempfile
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings

from .models import GapReport, ShareToken, SkillProfile
from .test_phase2_data import docx_bytes


class BetaGateJourneyTest(TestCase):
    def setUp(self):
        cache.clear()
        self.media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media)
        o = override_settings(MEDIA_ROOT=self.media)
        o.enable()
        self.addCleanup(o.disable)
        call_command('seed_jobs', verbosity=0)

    def test_full_journey(self):
        c = self.client
        # 1. Sign up
        r = c.post('/signup/', {'name': 'Chiamaka Eze', 'email': 'chi@x.ca', 'city': 'Calgary',
                                'country': 'Canada', 'password': 'Plantain-Harbour-7', 'consent': 'on', 'age_confirm': '1'})
        self.assertEqual(r.status_code, 302)
        c.post('/journey/', {'journey_stage': 'just_arrived'})
        c.post('/sector/', {'sectors': ['finance']})

        # 2. The trust screen comes before the upload, then a Word resume is read
        self.assertContains(c.get('/resume/'), 'What happens to your resume')
        data = docx_bytes(['Compliance Officer, Lagos', 'Transaction monitoring, KYC, risk assessment',
                           'Case management and report writing in Excel'])
        r = c.post('/resume/', {'mode': 'upload', 'current_title': 'Compliance Officer',
                                'resume': SimpleUploadedFile('cv.docx', data, content_type='application/octet-stream')})
        self.assertEqual(r.status_code, 302)
        sp = SkillProfile.objects.get(user__email='chi@x.ca')
        self.assertIn('Transaction monitoring', sp.extracted_skills)
        resume_path = sp.resume_file.path
        self.assertTrue(os.path.exists(resume_path))

        # 3. Review skills and get a result, with what matched shown
        c.post('/skills/', {'skills': sp.extracted_skills})
        with patch('core.views.jb_search', return_value=[]):
            results = c.get('/results/')
        html = results.content.decode()
        self.assertIn('AML Analyst', html)
        self.assertIn('Core skills you have', html)
        self.assertFalse(ShareToken.objects.exists())  # no public link until asked

        # 4. Share: the public page shows titles and scores only
        url = c.post('/results/share-link/', {'action': 'on'}).json()['url']
        path = url.split('testserver')[1]
        anon = self.client_class()
        public = anon.get(path)
        self.assertContains(public, "Chiamaka's career matches")
        for private in ['Core skills not found', 'Update my score', 'chi@x.ca', 'Compliance Officer', 'Transaction monitoring']:
            self.assertNotContains(public, private)

        # 5. Turn the link off
        c.post('/results/share-link/', {'action': 'off'})
        self.assertEqual(anon.get(path).status_code, 404)

        # 6. Delete the account: everything goes, including the file on disk
        r = c.post('/profile/delete/', {'password': 'Plantain-Harbour-7', 'confirm_delete': '1'})
        self.assertContains(r, 'Your account and data are deleted')
        self.assertFalse(User.objects.filter(email='chi@x.ca').exists())
        self.assertFalse(SkillProfile.objects.exists())
        self.assertFalse(GapReport.objects.exists())
        self.assertFalse(os.path.exists(resume_path))
        self.assertEqual(c.get('/profile/').status_code, 302)  # signed out
