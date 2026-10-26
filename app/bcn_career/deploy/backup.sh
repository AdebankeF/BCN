#!/usr/bin/env bash
# Nightly copy of the database and resumes, kept 14 days in /srv/bcn/backups.
# DigitalOcean's weekly Droplet backups sit on top of this.
# Each night's copy is also test-restored (opened and checked), and, once BACKUP_REMOTE is set
# in .env, sent off the server too (deploy/README.md, "Backups off the server").
set -euo pipefail
umask 077
APP=${BCN_APP:-/srv/bcn/app}
DEST=${BCN_BACKUPS:-/srv/bcn/backups}
STAMP=$(date +%Y%m%d)
mkdir -p "$DEST"
DB="$DEST/db-$STAMP.sqlite3"
MEDIA="$DEST/media-$STAMP.tar.gz"
sqlite3 "$APP/db.sqlite3" ".backup '$DB'"
tar -czf "$MEDIA" -C "$APP" media

# Restore test: the copy must open, pass SQLite's own check, and hold the members and their resumes.
# A failure stops here, and run_job.sh emails info@.
CHECK=$(sqlite3 "$DB" 'PRAGMA integrity_check;')
[ "$CHECK" = "ok" ] || { echo "Backup $DB failed its integrity check: $CHECK"; exit 1; }
MEMBERS=$(sqlite3 "$DB" 'SELECT COUNT(*) FROM auth_user;')
RESUMES=$(tar -tzf "$MEDIA" | grep -c '^media/resumes/.' || true)
echo "$(date -u +%FT%TZ) restore test passed: $DB opens, integrity ok, $MEMBERS accounts; $MEDIA lists $RESUMES resume files" \
  | tee -a "$DEST/restore-tests.log"

# Off the server: an rclone remote such as "b2bcn:bcn-backups" (set up once; see deploy/README.md)
REMOTE=$(grep -E '^BACKUP_REMOTE=' "$APP/.env" 2>/dev/null | cut -d= -f2- || true)
if [ -n "$REMOTE" ]; then
  rclone copy "$DB" "$REMOTE/$STAMP/" && rclone copy "$MEDIA" "$REMOTE/$STAMP/"
  echo "$(date -u +%FT%TZ) copied to $REMOTE/$STAMP/" | tee -a "$DEST/restore-tests.log"
fi

# Old copies go, so deleted resumes don't live on in backups past 14 days
find "$DEST" -type f -mtime +14 -delete
