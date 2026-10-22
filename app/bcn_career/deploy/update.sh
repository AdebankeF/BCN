#!/usr/bin/env bash
# Run as root after copying new code into /srv/bcn/app.
set -euo pipefail
cd /srv/bcn/app
chown -R bcn:bcn /srv/bcn/app
chmod +x deploy/*.sh
sudo -u bcn /srv/bcn/venv/bin/pip install -q -r requirements.txt
sudo -u bcn /srv/bcn/venv/bin/python manage.py migrate --noinput
# Reload the role list (seed_jobs is the source of truth; it overwrites admin edits to seeded roles),
# then re-score saved reports so members see roles added since their last run.
sudo -u bcn /srv/bcn/venv/bin/python manage.py seed_jobs
sudo -u bcn /srv/bcn/venv/bin/python manage.py rescore_reports
sudo -u bcn /srv/bcn/venv/bin/python manage.py collectstatic --noinput
systemctl restart bcn-career
sudo -u bcn /srv/bcn/venv/bin/python manage.py launch_check || true
# Lists careers and source links that have died or moved since the last deploy (never blocks the deploy)
sudo -u bcn /srv/bcn/venv/bin/python manage.py check_links || true
