import os
import uuid

from django.conf import settings
from django.core.management.base import BaseCommand

from core.launch import (legacy_resume_profiles, legacy_share_tokens, stray_resume_files,
                         unsafe_profile_links)


class Command(BaseCommand):
    help = ('One-time clean-up of data from before PRs #22-#23: turn off old share links, '
            'give stored resumes random names, delete orphaned resume files, clear unsafe '
            'profile links. Shows what it would do unless --apply is given.')

    def add_arguments(self, parser):
        parser.add_argument('--apply', action='store_true', help='Make the changes')

    def handle(self, *args, apply=False, **opts):
        verb = 'Fixed' if apply else 'Would fix'

        tokens = legacy_share_tokens()
        if apply:
            for st in tokens:
                st.is_active = False
                st.save(update_fields=['is_active'])
        self.stdout.write(f'{verb}: {len(tokens)} old share links turned off')

        profiles = unsafe_profile_links()
        if apply:
            for p in profiles:
                p.linkedin_url = ''
                p.save(update_fields=['linkedin_url'])
        self.stdout.write(f'{verb}: {len(profiles)} unsafe profile links cleared')

        renamed = 0
        for sp in legacy_resume_profiles():
            old = sp.resume_file.path
            ext = os.path.splitext(old)[1].lower()
            ext = ext if ext in ('.pdf', '.doc', '.docx') else ''
            new_name = f'resumes/{uuid.uuid4().hex}{ext}'
            if apply:
                if os.path.exists(old):
                    os.rename(old, os.path.join(settings.MEDIA_ROOT, new_name))
                    sp.resume_file.name = new_name
                else:
                    sp.resume_file = None  # file already gone
                sp.save(update_fields=['resume_file'])
            renamed += 1
        self.stdout.write(f'{verb}: {renamed} resumes given random names')

        stray = stray_resume_files()
        if apply:
            for f in stray:
                os.remove(os.path.join(settings.MEDIA_ROOT, 'resumes', f))
        self.stdout.write(f'{verb}: {len(stray)} orphaned resume files deleted')
        if not apply:
            self.stdout.write('\nNothing changed. Run again with --apply to make these changes.')
