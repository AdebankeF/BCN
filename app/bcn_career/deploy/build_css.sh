#!/usr/bin/env bash
# Builds static/css/app.css from static/css/input.css with Tailwind's standalone CLI (no Node needed).
# Run from anywhere: bash deploy/build_css.sh          (add --watch while editing templates)
# CSS_OUT sets where the CSS goes (update.sh builds into the cache, then copies it in as root).
# The CLI is downloaded once into .tailwind/ (or $TAILWIND_CACHE) and checked against Tailwind's published checksum.
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=v3.4.17
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)  BIN=tailwindcss-linux-x64;   SUM=7d24f7fa191d2193b78cd5f5a42a6093e14409521908529f42d80b11fde1f1d4 ;;
  Linux-aarch64) BIN=tailwindcss-linux-arm64; SUM=69b1378b8133192d7d2feb12a116fa12d035594f58db3eff215879e4ad8cf39b ;;
  Darwin-arm64)  BIN=tailwindcss-macos-arm64; SUM=a1d0c7985759accca0bf12e51ac1dcbf0f6cf2fffb62e6e0f62d091c477a10a3 ;;
  Darwin-x86_64) BIN=tailwindcss-macos-x64;   SUM=6cbdad74be776c087ffa5e9a057512c54898f9fe8828d3362212dfe32fc933a3 ;;
  *) echo "No Tailwind CLI for $(uname -s)-$(uname -m)"; exit 1 ;;
esac
CACHE="${TAILWIND_CACHE:-.tailwind}"
CLI="$CACHE/$BIN-$VERSION"
if [ ! -x "$CLI" ]; then
  mkdir -p "$CACHE"
  curl -fsSL -o "$CLI.part" "https://github.com/tailwindlabs/tailwindcss/releases/download/$VERSION/$BIN"
  if command -v sha256sum >/dev/null; then GOT=$(sha256sum "$CLI.part" | cut -d' ' -f1); else GOT=$(shasum -a 256 "$CLI.part" | cut -d' ' -f1); fi
  [ "$GOT" = "$SUM" ] || { rm -f "$CLI.part"; echo "Tailwind CLI checksum mismatch"; exit 1; }
  chmod +x "$CLI.part" && mv "$CLI.part" "$CLI"
fi
"$CLI" -c tailwind.config.js -i static/css/input.css -o "${CSS_OUT:-static/css/app.css}" --minify "$@"
