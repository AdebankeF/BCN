"""Set up the 6-digit admin code for one admin account (core/admin_login.py).

    sudo -u bcn /srv/bcn/venv/bin/python manage.py setup_admin_2fa <username>

Prints a QR code to scan with an authenticator app (Google Authenticator, Microsoft
Authenticator, 1Password...), plus the key to type in by hand. A lost phone is fixed by
running it again with --replace, which stops the old phone's codes working.
"""
import base64
import io

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django_otp.plugins.otp_totp.models import TOTPDevice


class Command(BaseCommand):
    help = 'Set up (or replace) the authenticator-app code an admin types at /admin/.'

    def add_arguments(self, parser):
        parser.add_argument('username')
        parser.add_argument('--replace', action='store_true',
                            help='Remove the existing code first (lost or new phone).')

    def handle(self, username, replace=False, **options):
        user = User.objects.filter(username__iexact=username, is_staff=True).first()
        if not user:
            raise CommandError(f'No admin account called "{username}".')
        existing = TOTPDevice.objects.devices_for_user(user, confirmed=True)
        if existing.exists() and not replace:
            raise CommandError(f'"{user.username}" already has a code set up. '
                               'Run again with --replace to set up a new phone.')
        TOTPDevice.objects.filter(user=user).delete()
        device = TOTPDevice.objects.create(user=user, name='Authenticator app', confirmed=True)
        url = device.config_url
        self.stdout.write(f'Scan this with your authenticator app for "{user.username}":\n')
        try:
            import qrcode
            qr = qrcode.QRCode(border=2)
            qr.add_data(url)
            buf = io.StringIO()
            qr.print_ascii(out=buf, invert=True)
            self.stdout.write(buf.getvalue())
        except Exception:
            self.stdout.write('(QR code unavailable here; type the key below instead)')
        secret = base64.b32encode(device.bin_key).decode().rstrip('=')
        self.stdout.write(f'\nOr type this key in by hand (time-based): {secret}\n')
        self.stdout.write('From now on /admin/ asks for the 6-digit code the app shows.')
