#!/usr/bin/env bash
# One-time server setup on a fresh Ubuntu 24.04 Droplet. Run as root:
#   bash /srv/bcn/app/deploy/setup.sh careers.blackcatalystnetwork.ca
set -euo pipefail
DOMAIN="${1:?Give the web address, e.g. bash setup.sh careers.blackcatalystnetwork.ca}"
APP=/srv/bcn/app
[ -f "$APP/manage.py" ] || { echo "Copy the app to $APP first (see deploy/README.md)"; exit 1; }

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get -y upgrade
DEBIAN_FRONTEND=noninteractive apt-get install -y python3-venv sqlite3 caddy ufw unattended-upgrades

# 1 GB of swap so a small server doesn't run out of memory while reading a PDF
if ! swapon --show | grep -q .; then
  fallocate -l 1G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

# Firewall: SSH and web only
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

id bcn >/dev/null 2>&1 || useradd --system --home-dir /srv/bcn --shell /usr/sbin/nologin bcn
mkdir -p /srv/bcn/backups /srv/bcn/cache /var/www/bcn-static "$APP/media"
chown -R bcn:bcn /srv/bcn /var/www/bcn-static
chmod 750 /srv/bcn
chmod 700 /srv/bcn/backups "$APP/media"
chmod +x "$APP"/deploy/*.sh

[ -d /srv/bcn/venv ] || sudo -u bcn python3 -m venv /srv/bcn/venv
sudo -u bcn /srv/bcn/venv/bin/pip install -q --upgrade pip
sudo -u bcn /srv/bcn/venv/bin/pip install -q -r "$APP/requirements.txt"

# Production settings, written once. The secret key is made here and never leaves the server.
if [ ! -f "$APP/.env" ]; then
  KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")
  sed -e "s|BCN_DOMAIN|$DOMAIN|g" -e "s|BCN_SECRET_KEY|$KEY|" "$APP/deploy/env.production.example" > "$APP/.env"
fi

# The code becomes root's and read-only to the app; .env becomes readable, not writable, by it
bash "$APP/deploy/lock_code.sh" "$APP"
cd "$APP"
sudo -u bcn /srv/bcn/venv/bin/python manage.py migrate --noinput
sudo -u bcn /srv/bcn/venv/bin/python manage.py seed_jobs
sudo -u bcn TAILWIND_CACHE=/srv/bcn/cache/tailwind CSS_OUT=/srv/bcn/cache/app.css bash deploy/build_css.sh
install -o root -g bcn -m 640 /srv/bcn/cache/app.css static/css/app.css
sudo -u bcn /srv/bcn/venv/bin/python manage.py collectstatic --noinput

cp deploy/bcn-career.service /etc/systemd/system/bcn-career.service
systemctl daemon-reload
systemctl enable --now bcn-career
systemctl restart bcn-career

sed "s|BCN_DOMAIN|$DOMAIN|g" deploy/Caddyfile > /etc/caddy/Caddyfile
systemctl reload caddy || systemctl restart caddy

cp deploy/bcn-career.cron /etc/cron.d/bcn-career
chmod 644 /etc/cron.d/bcn-career

echo
echo "Done. Next: create the admin login with"
echo "  sudo -u bcn /srv/bcn/venv/bin/python $APP/manage.py createsuperuser"
echo "then check: sudo -u bcn /srv/bcn/venv/bin/python $APP/manage.py launch_check"
