#!/usr/bin/env bash
# Runs one nightly job from bcn-career.cron. If it fails, the last lines of its
# output are emailed to ERROR_ALERT_EMAIL (manage.py job_failed), so a broken
# backup or purge doesn't go unnoticed. Usage: run_job.sh NAME COMMAND [ARGS...]
set -uo pipefail
NAME=$1; shift
APP=${BCN_APP:-/srv/bcn/app}
PYTHON=${BCN_PYTHON:-/srv/bcn/venv/bin/python}
OUT=$(mktemp)
trap 'rm -f "$OUT"' EXIT
cd "$APP"
"$@" >"$OUT" 2>&1
STATUS=$?
# Cron has no mail server here, so the output goes to the journal: journalctl -t bcn-NAME
logger -t "bcn-$NAME" <"$OUT" || true
if [ "$STATUS" -ne 0 ]; then
  tail -n 40 "$OUT" | "$PYTHON" manage.py job_failed "$NAME" "$STATUS"
fi
exit "$STATUS"
