#!/usr/bin/env bash
# Run as root (update.sh and setup.sh do). Makes the code read-only to the app (security review, 2026-10-26).
# Root runs update.sh and installs bcn-career.cron on every deploy, so if the app's own user could edit
# them, one bug in the app would become full control of the server at the next deploy.
# The app user (bcn) keeps write access only to what it must change: the database and resumes.
set -euo pipefail
APP=${1:-/srv/bcn/app}
cd "$APP"
# Everything but the resumes and the database (left as they are below)
find "$APP" -path "$APP/media" -prune -o ! -name 'db.sqlite3*' -exec chown root:bcn {} + -exec chmod u=rwX,g=rX,o= {} +
# The folder itself: bcn may add files (SQLite's db.sqlite3-wal and -shm) but the sticky bit
# stops it renaming or deleting files it doesn't own, such as manage.py or deploy/.
chmod 1770 "$APP"
for f in db.sqlite3 db.sqlite3-wal db.sqlite3-shm; do
  [ -e "$f" ] && chown bcn:bcn "$f" && chmod 600 "$f"
done
mkdir -p media
chown bcn:bcn media
chmod 700 media
# Settings: the app reads them, only root changes them
[ -f .env ] && chown root:bcn .env && chmod 640 .env
exit 0
