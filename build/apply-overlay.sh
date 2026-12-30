#!/usr/bin/env bash
# Apply the RoboOS overlay onto an Ubuntu 24.04 root filesystem.
#
#   sudo ./build/apply-overlay.sh [target-root]
#
# target-root defaults to /. Point it at a mounted image or a cubic chroot
# to prepare one without touching the running system.
set -euo pipefail

root="${1:-/}"
here="$(cd "$(dirname "$0")/.." && pwd)"

[ "$(id -u)" -eq 0 ] || { echo "run as root" >&2; exit 1; }
[ -d "$root/etc" ] || { echo "not a root filesystem: $root" >&2; exit 1; }

cd "$here/overlay"
find . -type f -print0 | while IFS= read -r -d '' f; do
    dest="$root/${f#./}"
    install -D -m "$(stat -c %a "$f")" "$f" "$dest"
done

chmod +x "$root/usr/local/bin/robo" "$root/usr/local/bin/robo-browser" 2>/dev/null || true
chmod +x "$root/usr/local/lib/roboos"/*.sh 2>/dev/null || true

command -v update-desktop-database >/dev/null && update-desktop-database "$root/usr/share/applications" 2>/dev/null || true
command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -f -t "$root/usr/share/icons/hicolor" 2>/dev/null || true

echo "RoboOS overlay applied to $root"
