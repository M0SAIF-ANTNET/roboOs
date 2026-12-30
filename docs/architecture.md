# How RoboOS is put together

RoboOS is a light Ubuntu 24.04 LTS image with a thin, opinionated layer on top. Nothing
about the base system is patched; the layer is files dropped on a stock rootfs.

## Configuration — `/etc/roboos`

| File | Holds |
| --- | --- |
| `system.conf` | name, version, base release, codename, mode (`terminal-first`), whether a GUI is present |
| `gui.conf` | desktop, display server, display manager, session command, theme, icon theme, wallpapers |
| `environment` | `ROBOOS_VERSION` and `ROBOOS_NAME`, exported to every shell |
| `version` | the same identity fields, read by tools that only need the version |

`/etc/profile.d/roboos.sh` sources `environment`, so `$ROBOOS_VERSION` is available
in every login shell.

## The `robo` command — `/usr/local/bin/robo`

One entry point for the machine:

| Subcommand | Does |
| --- | --- |
| `robo info` | name, version, base, kernel, architecture |
| `robo doctor` | checks the tooling the rest of the system depends on (NetworkManager, USB, PCI, audio, Bluetooth, display) and reports OK / MISSING / CHECK |
| `robo devices` | hardware inventory: CPU, memory, GPU, USB, serial, CAN, camera, storage, ROS |
| `robo settings` | opens the settings app |
| `robo workspace` | sets up and opens the developer workspace |

`robo-browser` launches the browser inside the RoboOS session.

## The Python layer — `/usr/local/lib/roboos`

Each module wraps one subsystem and degrades gracefully when its tool is absent:

| Module | Backed by | Covers |
| --- | --- | --- |
| `core.py` | — | config reading, system identity, command helper |
| `system.py` | everything below | hardware inventory plus the controls, for `robo devices` |
| `network.py` | NetworkManager (`nmcli`) | status, Wi-Fi on/off, scan, connect, IP info, devices |
| `bluetooth.py` | `bluetoothctl` | power, scan, pair, connect, disconnect, remove |
| `audio.py` | PulseAudio/PipeWire (`pactl`) | default sink, volume, mute, outputs |
| `display.py` | `xrandr` + brightnessctl | outputs, modes, current mode, brightness |
| `power.py` | power-profiles-daemon, sysfs | profiles, battery, power info |

## The desktop

The session is XFCE on Xorg with `startx`; `gui.conf` names it, so a different
desktop can be swapped in without touching code.

`/usr/share/roboos` carries the look and the settings app:

- `settings/main.py` — the GTK settings application, one page per subsystem
- `theme/roboos.css` — the stylesheet
- `branding/` — the logos

`/usr/share/applications/roboos-*.desktop`, the `roboos-root.directory` entry and
`/etc/xdg/menus/roboos-applications.menu` put those apps into their own RoboOS menu.

## Applying the layer

`build/apply-overlay.sh` copies `overlay/` onto a target rootfs. Point it at `/`
inside a cubic chroot, or at a mounted image. `build/build-iso.md` has the full
image recipe.
