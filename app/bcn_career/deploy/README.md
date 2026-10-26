# Putting the app on the live server

Target: a DigitalOcean Droplet in Toronto (Ubuntu 24.04, Basic Regular, 1 GB for the beta or 2 GB at launch, backups on, SSH key login), so member data stays in Canada. The same steps work on AWS Lightsail in Montréal.

How it runs:
- **gunicorn** runs the app as the `bcn` user, on `127.0.0.1:8000` only.
- **Caddy** sits in front. It gets and renews HTTPS certificates on its own, sends HTTP to HTTPS, adds HSTS, and serves CSS and images. Resumes in `media/` are never served.
- **Firewall:** only SSH and web traffic are open.
- **Settings:** `.env` is written once on the server, with DEBUG off and a fresh secret key that never leaves the server. `DJANGO_BEHIND_PROXY=True` makes the login limits count the visitor's real address, not Caddy's.
- **Nightly jobs** (`bcn-career.cron`, times in UTC):
  - `backup.sh`: a copy of the database and resumes, kept 14 days in `/srv/bcn/backups`.
  - `purge_old_resumes`: the 6-month resume retention rule.
  - `talent_reconfirm`: the 90-day check-ins.
  - `send_experience_emails`: the one-time "share your experience" email.
  - Each runs through `run_job.sh`, which emails `ERROR_ALERT_EMAIL` (default: `SECURITY_ALERT_EMAIL`, info@) when a job fails. A job's output is in `journalctl -t bcn-<job name>`.
- **Logs:** access logs and errors go to the system journal. Read them with `journalctl -u bcn-career`.
- **Error emails:** a server error emails `ERROR_ALERT_EMAIL` through ZeptoMail, at most once per kind of error every 15 minutes. The email names the form fields that were sent but never what was typed in them.
- **Database:** SQLite in WAL mode, so pages keep loading while someone saves or the backup runs. WAL keeps two extra files, `db.sqlite3-wal` and `db.sqlite3-shm`, beside the database. Never copy over them or delete them while the app runs, and open the live database as the `bcn` user only (`sudo -u bcn sqlite3 ...`); a file left owned by root stops the site saving.
- **Uptime monitor:** `https://careers.blackcatalystnetwork.ca/healthz/` answers `ok` when the app and its database are working. Point a free monitor at it (for example UptimeRobot, a 5-minute HTTP check with email alerts to info@).

## First setup
1. **DNS.** Where the blackcatalystnetwork.ca domain is managed, add an **A record**: name `careers` (or your chosen name), value the Droplet's IP address.
2. **Copy the app.** Run this from the folder that holds `bcn_career`, using the version from the GitHub repo, not the Mac's working copy:
   ```
   ssh root@IP mkdir -p /srv/bcn
   rsync -a --exclude .env --exclude 'db.sqlite3*' --exclude media --exclude __pycache__ --exclude .tailwind bcn_career/ root@IP:/srv/bcn/app/
   ```
   The server starts with a fresh, empty database. No member data or test accounts are copied from the Mac.
3. **Set up the server:**
   ```
   ssh root@IP bash /srv/bcn/app/deploy/setup.sh careers.blackcatalystnetwork.ca
   ```
4. **Create the admin login.** Use a new password from a password manager. Never paste it in chat.
   ```
   ssh -t root@IP sudo -u bcn /srv/bcn/venv/bin/python /srv/bcn/app/manage.py createsuperuser
   ```
5. **Check:**
   ```
   ssh root@IP sudo -u bcn /srv/bcn/venv/bin/python /srv/bcn/app/manage.py launch_check
   ```
   All checks should pass. Then open `https://careers.blackcatalystnetwork.ca` and run the beta-gate journey by hand.
6. **Email.** DigitalOcean blocks SMTP on every Droplet (support confirmed it won't lift the block), so the site sends through Zoho ZeptoMail's web API instead. Set it up like this:
   - Create a ZeptoMail account in the Canada region and verify blackcatalystnetwork.ca. That means adding the TXT/CNAME records it shows in Namecheap → Advanced DNS. Keep the existing Zoho Mail records.
   - Create a Mail Agent and copy its Send Mail token.
   - Add these lines to `/srv/bcn/app/.env` on the server, then run `systemctl restart bcn-career`:
     ```
     ZEPTOMAIL_TOKEN=<token>
     ZEPTOMAIL_API_URL=https://api.zeptomail.ca/v1.1/email
     ```
   Until then, emails only print to the server log (`journalctl -u bcn-career`).

## Updating later
Copy the new code with the same `rsync` command, then run:
```
ssh root@IP bash /srv/bcn/app/deploy/update.sh
```
That builds the site's CSS (`deploy/build_css.sh`, which stops the update if it fails), installs packages, runs migrations, reloads the role list from `seed_jobs` (this overwrites any admin edits to those roles), re-scores saved reports against it, collects static files, restarts the app and runs the launch check.
