"""Pre-launch checks and one-time clean-ups (Banks's Phase 0, 2026-10-21).

`python3 manage.py launch_check` prints evidence for each check and exits 1 if any fails.
`python3 manage.py launch_fixups --apply` fixes the data left over from before PRs #22-#23.
"""
import os
import re

from django.conf import settings
from django.contrib.auth.models import User
from django.urls import Resolver404, resolve

RANDOM_RESUME = re.compile(r'^resumes/[0-9a-f]{32}(\.(pdf|docx?))?$')
# Tokens made before PR #22 were "bcn-" + 12 hex characters
LEGACY_TOKEN_MAX_LEN = 16
KNOWN_PLACEHOLDER_KEYS = {
    'change-me', 'change-me-in-production-use-a-real-secret',
    'django-insecure-change-me-in-production',
}
KNOWN_DEFAULT_PASSWORDS = ['admin123', 'admin', 'password', 'changeme']


def legacy_share_tokens():
    from .models import ShareToken
    return [st for st in ShareToken.objects.filter(is_active=True)
            if len(st.token) <= LEGACY_TOKEN_MAX_LEN]


def unsafe_profile_links():
    from .models import Profile
    from .views import SAFE_URL_RE
    return [p for p in Profile.objects.exclude(linkedin_url='')
            if not SAFE_URL_RE.match(p.linkedin_url)]


def legacy_resume_profiles():
    from .models import SkillProfile
    return [sp for sp in SkillProfile.objects.exclude(resume_file='').exclude(resume_file=None)
            if not RANDOM_RESUME.match(sp.resume_file.name)]


def stray_resume_files():
    """Files in media/resumes/ that no SkillProfile points to (left by deleted accounts)."""
    from .models import SkillProfile
    folder = os.path.join(settings.MEDIA_ROOT, 'resumes')
    if not os.path.isdir(folder):
        return []
    known = set(SkillProfile.objects.exclude(resume_file='').values_list('resume_file', flat=True))
    return [f for f in sorted(os.listdir(folder)) if f'resumes/{f}' not in known]


def admins_without_2fa():
    from django_otp.plugins.otp_totp.models import TOTPDevice
    with_code = set(TOTPDevice.objects.filter(confirmed=True).values_list('user_id', flat=True))
    return [u.username for u in User.objects.filter(is_staff=True, is_active=True) if u.pk not in with_code]


# Root runs these on every deploy, so the app's own user must never be able to change them
LOCKED_CODE = ['manage.py', 'deploy/update.sh', 'deploy/bcn-career.cron', 'deploy/run_job.sh',
               'deploy', 'core', 'bcn_career/settings.py', '.env']


def writable_code_paths():
    base = str(settings.BASE_DIR)
    return [p for p in LOCKED_CODE
            if os.path.exists(os.path.join(base, p)) and os.access(os.path.join(base, p), os.W_OK)]


def shared_email_accounts():
    """Accounts whose email holds more than one address (possible before the 2026-10-26 sign-up fix)."""
    from .signup_guard import email_problem
    return [u.pk for u in User.objects.exclude(email='') if email_problem(u.email.lower())]


def _resolves(path):
    try:
        resolve(path)
        return True
    except Resolver404:
        return False


def run_checks():
    """Return a list of (ok, name, evidence)."""
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor
    from . import matching

    checks = []
    add = lambda ok, name, evidence: checks.append((bool(ok), name, evidence))

    add(not settings.DEBUG, 'DEBUG is off', f'DEBUG={settings.DEBUG}')
    key = settings.SECRET_KEY or ''
    key_ok = (len(key) >= 40 and key not in KNOWN_PLACEHOLDER_KEYS
              and not key.startswith('django-insecure'))
    add(key_ok, 'Secret key is a real, rotated key',
        f'length {len(key)}; placeholder: {"yes" if not key_ok else "no"}')
    add(settings.ALLOWED_HOSTS and '*' not in settings.ALLOWED_HOSTS,
        'Allowed hosts are restricted', f'ALLOWED_HOSTS={settings.ALLOWED_HOSTS}')
    add(getattr(settings, 'SESSION_COOKIE_SECURE', False) and getattr(settings, 'CSRF_COOKIE_SECURE', False),
        'Cookies are HTTPS-only', f'SESSION_COOKIE_SECURE={getattr(settings, "SESSION_COOKIE_SECURE", False)}')
    hsts = getattr(settings, 'SECURE_HSTS_SECONDS', 0)
    redirect = getattr(settings, 'SECURE_SSL_REDIRECT', False)
    add(hsts >= 31536000 and redirect, 'HTTPS is enforced (HSTS + redirect)',
        f'SECURE_HSTS_SECONDS={hsts}; SECURE_SSL_REDIRECT={redirect}')

    add(getattr(settings, 'EMAIL_CONFIRMATION_REQUIRED', False), 'Members must confirm their email',
        f'EMAIL_CONFIRMATION_REQUIRED={getattr(settings, "EMAIL_CONFIRMATION_REQUIRED", False)}')

    weak = [u.username for u in User.objects.filter(is_staff=True)
            if any(u.check_password(pw) for pw in KNOWN_DEFAULT_PASSWORDS)]
    add(not weak, 'No admin uses a default password',
        f'admins with a default password: {weak or "none"}')

    add(getattr(settings, 'ADMIN_2FA_REQUIRED', False), 'Admins must type a 6-digit code (2FA)',
        f'ADMIN_2FA_REQUIRED={getattr(settings, "ADMIN_2FA_REQUIRED", False)}')
    no_code = admins_without_2fa()
    add(not no_code, 'Every admin has an authenticator app set up (manage.py setup_admin_2fa)',
        f'admins without one: {no_code or "none"}')
    writable = writable_code_paths()
    add(not writable, 'The app cannot change its own code or deploy scripts (deploy/lock_code.sh)',
        f'writable by the app: {writable or "none"}')
    shared = shared_email_accounts()
    add(not shared, 'Every member email is one valid address', f'{len(shared)} accounts do not (user ids {shared[:10]})')

    executor = MigrationExecutor(connection)
    pending = executor.migration_plan(executor.loader.graph.leaf_nodes())
    add(not pending, 'All migrations applied',
        f'unapplied: {[f"{m.app_label}.{m.name}" for m, _ in pending] or "none"}')

    add(hasattr(matching, 'held_certifications') and hasattr(matching, 'GENERIC_WORDS'),
        'Fixed matcher is deployed (PRs #22, #24)', 'held_certifications + GENERIC_WORDS present')
    add(_resolves('/results/share-link/') and not _resolves('/media/resumes/x.pdf'),
        'Share links on request only; resumes not served (PRs #22, #23)',
        f'/results/share-link/ exists: {_resolves("/results/share-link/")}; '
        f'/media/ served: {_resolves("/media/resumes/x.pdf")}')

    css = os.path.join(settings.STATIC_ROOT, 'css', 'app.css')
    css_text = open(css, encoding='utf-8').read() if os.path.isfile(css) else ''
    add('.bg-bcn-green' in css_text, 'Site CSS is built and collected (deploy/build_css.sh)',
        f'{css}: {len(css_text):,} characters' if css_text else f'{css}: missing')

    sender = getattr(settings, 'SERVER_EMAIL', '')
    add(settings.ADMINS and not sender.endswith('@localhost'),
        'Server errors and failed nightly jobs are emailed (core/ops.py)',
        f'to: {[a for _, a in settings.ADMINS] or "nobody"}; from: {sender}')
    with connection.cursor() as cursor:
        cursor.execute('PRAGMA journal_mode')
        journal = cursor.fetchone()[0]
    add(journal == 'wal', 'Database is in WAL mode (no "database is locked")', f'journal_mode={journal}')

    tokens = legacy_share_tokens()
    add(not tokens, 'No share links from before the fix are active', f'{len(tokens)} active')
    links = unsafe_profile_links()
    add(not links, 'No unsafe profile links stored', f'{len(links)} found')
    named = legacy_resume_profiles()
    stray = stray_resume_files()
    add(not named and not stray, 'Every stored resume has a random name and an owner',
        f'{len(named)} with guessable names, {len(stray)} orphaned files on disk')
    return checks
