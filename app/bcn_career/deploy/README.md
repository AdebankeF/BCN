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
- **Logs:** access logs go to the system journal. Read them with `journalctl -u bcn-career`.

## First setup
1. **DNS.** Where the blackcatalystnetwork.ca domain is managed, add an **A record**: name `careers` (or your chosen name), value the Droplet's IP address.
2. **Copy the app.** Run this from the folder that holds `bcn_career`, using the version from the GitHub repo, not the Mac's working copy:
   ```
   ssh root@IP mkdir -p /srv/bcn
   rsync -a --exclude .env --exclude db.sqlite3 --exclude media --exclude __pycache__ bcn_career/ root@IP:/srv/bcn/app/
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
6. **Email (optional for the first test).** To send real introduction emails, edit `/srv/bcn/app/.env` on the server. Turn on the `EMAIL_*` lines with a Zoho app-specific password, then run `systemctl restart bcn-career`.

## Updating later
Copy the new code with the same `rsync` command, then run:
```
ssh root@IP bash /srv/bcn/app/deploy/update.sh
```
That installs packages, runs migrations, collects static files, restarts the app and runs the launch check.
