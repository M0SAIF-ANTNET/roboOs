# How Slate is put together

Slate is a light Ubuntu 24.04 LTS image with a thin, opinionated layer on top. Nothing
about the base system is patched; the layer is files dropped on a stock rootfs.

## Configuration, `/etc/slate`

| File | Holds |
| --- | --- |
| `system.conf` | name, version, base release, codename, mode (`terminal-first`), whether a GUI is present |
| `gui.conf` | desktop, display server, display manager, session command, theme, icon theme, wallpapers |
| `environment` | `SLATE_VERSION` and `SLATE_NAME`, exported to every shell |
| `version` | the same identity fields, read by tools that only need the version |

`/etc/profile.d/slate.sh` sources the environment, so `$SLATE_VERSION` is available
in every login shell.

## The `slate` command, `/usr/local/bin/slate`

One entry point for the machine:

| Subcommand | Does |
| --- | --- |
| `slate info` | name, version, base, kernel, architecture |
| `slate doctor` | checks the tooling the rest of the system depends on (NetworkManager, `lsusb`, `lspci`, `python3`, `cmake`, `git`, `gdb`) and reports OK / CHECK / MISSING |
| `slate devices` | hardware inventory through `lsusb`, `lspci` and `nmcli device status` |
| `slate settings` | opens the settings manager |
| `slate workspace` | prints the default workspace, `~/dev_ws` |
| `slate app ...` | install, remove, list and search across apt, `.deb`, Flatpak, Snap and Windows installers |
| `slate dev ...` | start a project, serve a folder, list ports, show addresses, follow logs, back up a folder, show disk use |
| `slate ask ...` | turns a sentence into one command with a local model, then offers to run it |
| `slate sec [status\|apply]` | reports the security posture, and applies it |
| `slate win ...` | hands over to `slatewin` |
| `slate update`, `slate clean` | full upgrade, then autoremove and clean |
| `slate firstboot` | runs the first-boot setup again |

`slate-browser` launches Falkon inside the Slate session.

## The Python layer, `/usr/local/lib/slate`

Each module wraps one subsystem and degrades gracefully when its tool is absent:

| Module | Backed by | Covers |
| --- | --- | --- |
| `core.py` | none | config reading, system identity, command helper |
| `system.py` | everything below | the full inventory: CPU, memory, GPU, USB, serial, CAN, camera, storage, developer toolchain, workspace |
| `network.py` | NetworkManager (`nmcli`) | status, Wi-Fi on/off, scan, connect, IP info, devices |
| `bluetooth.py` | `bluetoothctl` | power, scan, pair, connect, disconnect, remove |
| `audio.py` | PulseAudio/PipeWire (`pactl`) | default sink, volume, mute, outputs |
| `display.py` | `xrandr` + brightnessctl | outputs, modes, current mode, brightness |
| `power.py` | power-profiles-daemon, sysfs | profiles, battery, power info |

`system.py` is the inventory library; nothing in the shell layer calls it yet, so a
script or a future UI is free to use it without changing what `slate devices` prints.

## The desktop

The session is XFCE on Xorg with `startx`; `gui.conf` names it, so a different
desktop can be swapped in without touching code.

`/usr/share/slate` carries the look:

- `theme/slate.css`, the stylesheet
- `branding/`, the logos

`/usr/share/applications/slate-*.desktop`, the `slate-root.directory` entry and
`/etc/xdg/menus/slate-applications.menu` put those apps into their own Slate menu.

## First boot and hardening

`slate-firstboot.service` runs `/usr/local/lib/slate/firstboot.sh` once on `tty1`
before a getty takes over, asks one question (install the offline assistant now?),
creates `~/dev_ws`, and marks `/var/lib/slate/.firstboot-done`.

`slate-hardening.service` runs `slate-sec apply` at boot: `ufw`, AppArmor,
`unattended-upgrades` and the sysctls in `/etc/sysctl.d/90-slate-hardening.conf`.

## Applying the layer

`build/apply-overlay.sh` copies `overlay/` onto a target rootfs. Point it at `/`
inside a cubic chroot, or at a mounted image. `build/build-iso.md` has the full
image recipe.
