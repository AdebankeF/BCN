#!/usr/bin/env bash
# Nightly copy of the database and resumes, kept 14 days in /srv/bcn/backups.
# DigitalOcean's weekly Droplet backups sit on top of this.
set -euo pipefail
umask 077
APP=/srv/bcn/app
DEST=/srv/bcn/backups
STAMP=$(date +%Y%m%d)
mkdir -p "$DEST"
sqlite3 "$APP/db.sqlite3" ".backup '$DEST/db-$STAMP.sqlite3'"
tar -czf "$DEST/media-$STAMP.tar.gz" -C "$APP" media
# Old copies go, so deleted resumes don't live on in backups past 14 days
find "$DEST" -type f -mtime +14 -delete
