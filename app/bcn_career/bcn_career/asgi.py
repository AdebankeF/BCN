"""
ASGI config for bcn_career project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bcn_career.settings')

application = get_asgi_application()
