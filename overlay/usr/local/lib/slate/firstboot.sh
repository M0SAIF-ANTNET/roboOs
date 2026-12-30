#!/usr/bin/env bash
# slate firstboot - the one question the system asks you the first time it starts.
set -uo pipefail
MARK=/var/lib/slate/.firstboot-done
[ -f "$MARK" ] && exit 0
[ "$(id -u)" -eq 0 ] || exit 0

clear 2>/dev/null || true
cat <<'BANNER'

  Slate

  Terminal first. Everything is one command away.
  Type  slate help  to see what it can do.

BANNER

answer=""
read -r -p "Install the offline command assistant now? It runs on this machine. [Y/n] " answer </dev/tty || true
case "${answer:-y}" in
    y|Y|yes|"")
        echo
        echo "Installing. This is the only step that needs a network."
        /usr/local/bin/slate-ask --setup </dev/tty || echo "Could not install it now. Later: slate ask --setup"
        ;;
    *)
        echo "Skipped. You can install it any time with: slate ask --setup"
        ;;
esac

target_user="${SUDO_USER:-$(logname 2>/dev/null || id -un)}"
if [ -n "$target_user" ] && [ "$target_user" != "root" ]; then
    mkdir -p "/home/$target_user/dev_ws" 2>/dev/null || true
fi
mkdir -p /var/lib/slate
touch "$MARK"
echo
echo "Ready."
sleep 2
