#!/usr/bin/env bash
# Run as root after copying new code into /srv/bcn/app.
set -euo pipefail
cd /srv/bcn/app
chown -R bcn:bcn /srv/bcn/app
chmod +x deploy/*.sh
sudo -u bcn /srv/bcn/venv/bin/pip install -q -r requirements.txt
sudo -u bcn /srv/bcn/venv/bin/python manage.py migrate --noinput
sudo -u bcn /srv/bcn/venv/bin/python manage.py collectstatic --noinput
systemctl restart bcn-career
sudo -u bcn /srv/bcn/venv/bin/python manage.py launch_check || true
