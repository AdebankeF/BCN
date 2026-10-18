"""
WSGI config for bcn_career project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bcn_career.settings')

application = get_wsgi_application()
