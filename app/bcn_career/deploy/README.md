# Putting the app on the live server

Target: a DigitalOcean Droplet in Toronto (Ubuntu 24.04, Basic Regular, 1 GB for the beta or 2 GB at launch, backups on, SSH key login), so member data stays in Canada. The same steps work on AWS Lightsail in Montréal.

How it runs:
- **gunicorn** runs the app as the `bcn` user, on `127.0.0.1:8000` only.
- **Caddy** sits in front. It gets and renews HTTPS certificates on its own, sends HTTP to HTTPS, adds HSTS, and serves CSS and images. Resumes in `media/` are never served.
- **Firewall:** only SSH and web traffic are open.
- **Code is read-only to the app** (`lock_code.sh`, run by `setup.sh` and `update.sh`): root owns the code, the deploy scripts and `.env`; the `bcn` user can change only the database and `media/`. Root runs `update.sh` and installs `bcn-career.cron` on every deploy, so an app that could edit them could take over the server.
- **Settings:** `.env` is written once on the server, with DEBUG off and a fresh secret key that never leaves the server. `DJANGO_BEHIND_PROXY=True` makes the login limits count the visitor's real address, not Caddy's.
- **Nightly jobs** (`bcn-career.cron`, times in UTC):
  - `backup.sh`: a copy of the database and resumes, kept 14 days in `/srv/bcn/backups`. Each copy is test-restored (opened, checked with SQLite's integrity check, members and resumes counted) and the result added to `/srv/bcn/backups/restore-tests.log`; a failed check emails info@. With `BACKUP_REMOTE` set it is also copied off the server (below).
  - `purge_old_resumes`: the 6-month resume retention rule.
  - `talent_reconfirm`: the 90-day check-ins.
  - `send_experience_emails`: the one-time "share your experience" email.
  - Each runs through `run_job.sh`, which emails `ERROR_ALERT_EMAIL` (default: `SECURITY_ALERT_EMAIL`, info@) when a job fails. A job's output is in `journalctl -t bcn-<job name>`.
- **Logs:** access logs and errors go to the system journal. Read them with `journalctl -u bcn-career`.
- **Error emails:** a server error emails `ERROR_ALERT_EMAIL` through ZeptoMail, at most once per page and kind of error every 15 minutes and 20 an hour in all. The email names the form fields that were sent but never what was typed in them, and private links (password resets, share links) show as `[hidden]`.
- **Admin login:** `/admin/` asks for the password and a 6-digit code from an authenticator app (django-otp). An admin sign-in lasts 8 hours.
- **Browser protection:** every page sends a Content-Security-Policy that lets the browser run only this site's own scripts, styles and fonts (`core/middleware.py`). Fonts are in `static/fonts/`, so nothing loads from Google or a CDN.
- **Evidence:** each `update.sh` saves the launch check's output to `/srv/bcn/evidence/launch_check-<date>.txt`.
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
5. **Set up the admin's 6-digit code.** Have your phone's authenticator app ready (Google Authenticator, Microsoft Authenticator or 1Password), then scan the QR code this prints:
   ```
   ssh -t root@IP sudo -u bcn /srv/bcn/venv/bin/python /srv/bcn/app/manage.py setup_admin_2fa <admin username>
   ```
   Lost or new phone: run it again with `--replace`.
6. **Check:**
   ```
   ssh root@IP sudo -u bcn /srv/bcn/venv/bin/python /srv/bcn/app/manage.py launch_check
   ```
   All checks should pass. Then open `https://careers.blackcatalystnetwork.ca` and run the beta-gate journey by hand.
7. **Email.** DigitalOcean blocks SMTP on every Droplet (support confirmed it won't lift the block), so the site sends through Zoho ZeptoMail's web API instead. Set it up like this:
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

**First update after the 2026-10-26 security review:** the admin page starts asking for a 6-digit code as soon as the update finishes, so run step 5 (`setup_admin_2fa`) straight after `update.sh`. Until then the admin page can't be opened; the app itself keeps working.

## Backups off the server
The nightly backups sit on the same Droplet as the data, so someone who got onto the server could delete both. To keep a copy elsewhere:
1. Make a storage bucket outside DigitalOcean (for example Backblaze B2, free up to 10 GB, region Canada if offered) with a **lifecycle rule that deletes files after 14 days**, so deleted resumes don't outlive the 14-day promise.
2. Make an application key that can **write but not delete** files in that bucket only.
3. On the server: `apt-get install -y rclone`, then `sudo -u bcn rclone config` to add the bucket as a remote, encrypted with an rclone "crypt" remote on top (so the provider never sees resumes).
4. Add `BACKUP_REMOTE=<crypt remote name>:` to `/srv/bcn/app/.env`. The next nightly backup copies there and notes it in `restore-tests.log`.
