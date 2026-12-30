<p align="center">
  <img src="docs/images/logo.svg" alt="Slate" width="110">
</p>

<h1 align="center">Slate</h1>

<p align="center">
  <b>A light, terminal-first Linux that comes with the tools already in place, and runs Windows-only programs as if they were native.</b>
</p>

<p align="center">
  <a href="https://slate-site-mauve.vercel.app/">Live site</a> ·
  <a href="https://slate-site-mauve.vercel.app/docs.html">Documentation</a> ·
  <a href="https://huggingface.co/datasets/shon-AI/slate-iso/resolve/main/slate-2026.12.30-amd64.iso">Download the ISO</a> (4.7 GB) ·
  <a href="https://github.com/M0SAIF-ANTNET/slate/issues">Issues</a>
</p>

<p align="center">
  <img src="docs/images/desktop.jpg" alt="The Slate desktop: XFCE on Xorg, dark theme, the Slate mark on the wallpaper" width="820">
</p>

## What Slate is

Slate is a small system built on **Ubuntu 24.04 LTS** for people who live on a machine all day. It boots to a terminal, everything important is one command away, the desktop is there when you want it, and a program that only exists for Windows opens like any other app.

Nothing about Ubuntu is patched or rebuilt. The Slate layer is files dropped onto a stock rootfs: a CLI, a Python layer over the subsystems, a theme, a menu, and a first boot that asks one question.

## What is inside

- **Terminal first.** You land in a shell on `tty1`. The graphical session is XFCE on Xorg, started with `startx`, and there is no display manager in the way.
- **One command for the system.** `slate` reports what the machine is, checks the tooling it depends on, lists the hardware, installs software, and opens settings.
- **A Python layer, not a rewrite.** `network`, `bluetooth`, `audio`, `display` and `power` each wrap the tool the base system already ships (`nmcli`, `bluetoothctl`, `pactl`, `xrandr`, `power-profiles-daemon`) and degrade quietly when one is missing.
- **An offline assistant.** `slate ask "..."` turns a sentence into one command using a local model. No request leaves the machine once the model is pulled.
- **Windows programs just run.** `slate app install setup.exe` gives that program its own environment, a menu entry and its own icon. No Wine console, no prefix juggling, no second-class application.
- **Hardening on by default.** Firewall, AppArmor, automatic security updates and a conservative sysctl set are applied at boot, not left as a checklist in a wiki.

## The desktop

The graphical session is XFCE on Xorg with a dark theme, a panel built from four entries (browser, files, settings, terminal), and the Slate mark on the wallpaper. It is optional: skip `startx` and you never see it.

<p align="center">
  <img src="docs/images/settings.jpg" alt="Slate settings open over the terminal" width="700">
</p>

## The `slate` command

<p align="center">
  <img src="docs/images/terminal.jpg" alt="slate info and slate doctor in the Slate terminal" width="700">
</p>

| Command | Does |
| --- | --- |
| `slate info` | the machine's identity: name, version, base release, kernel, architecture |
| `slate doctor` | checks the tools the system leans on (NetworkManager, `lsusb`, `lspci`, `python3`, `cmake`, `git`, `gdb`) and answers OK, CHECK or MISSING |
| `slate devices` | USB, PCI and network device inventory |
| `slate settings` | opens the settings manager |
| `slate workspace` | prints the default workspace, `~/dev_ws` |
| `slate app install <name\|file.deb\|file.exe\|flatpak-id>` | one install command over apt, `.deb`, Flatpak, Snap and Windows installers |
| `slate app list` / `remove` / `search` | what is installed, remove it, look for something |
| `slate dev new <name> [python\|node\|c\|cpp]` | starts a project in `~/dev_ws`, git already initialised |
| `slate dev serve [port]` | serves the current folder over HTTP |
| `slate dev ports` / `ip` / `logs [unit]` / `backup` / `size` | what is listening, the addresses on this machine, follow a log, a timestamped tar of the folder, what is using the disk |
| `slate ask "<what you want>"` | turns a sentence into one command and offers to run it (`--dry`, `--yes`, `--setup`) |
| `slate sec` / `slate sec apply` | what protects the machine, and turns it on |
| `slate win ...` | everything in `slatewin` |
| `slate update` / `slate clean` | full upgrade, then autoremove and clean |

Every subcommand is a short shell script under `overlay/usr/local/bin/`, readable end to end. There is no daemon and no config format to learn.

## Windows programs

Every application gets its own Wine environment, so one bad installer cannot damage the system or another app.

```bash
slatewin install ~/Downloads/setup.exe --name "My App" --recipe corefonts,vcredist2022
slatewin list
slatewin run my-app
slatewin associate my-app application/pdf
slatewin remove my-app
slatewin doctor
```

`install` creates the environment, runs the installer, works out which program it installed, extracts its icon and writes a normal desktop entry with `Terminal=false`. `run` starts it detached with the Wine console silenced. `remove` deletes the entry and the environment together. `docs/compatibility.md` explains the design and where it still shows a seam.

## Security defaults

`slate sec apply` runs at boot from `slate-hardening.service`, and the same thing is one command away:

- `ufw` enabled, incoming denied, outgoing allowed
- AppArmor enabled
- automatic security updates through `unattended-upgrades`
- a conservative sysctl set in `/etc/sysctl.d/90-slate-hardening.conf`: `kptr_restrict=2`, `dmesg_restrict=1`, `yama.ptrace_scope=1`, unprivileged BPF off, reverse-path filtering on, TCP syncookies on, redirects and source routing off, protected hardlinks and symlinks, `suid_dumpable=0`

`slate sec` prints the state of each of those before you change anything.

## Build the image

The current image was made with [cubic](https://github.com/PJ-Singh-001/Cubic) from `ubuntu-24.04.5-live-server-amd64.iso`.

```bash
sudo apt install --no-install-recommends xfce4 xfce4-terminal xorg \
    network-manager bluez pulseaudio-utils brightnessctl \
    power-profiles-daemon usbutils pciutils python3-gi python3-gi-cairo

sudo ./build/apply-overlay.sh /      # onto a mounted image or a cubic chroot
```

`build/build-iso.md` walks the whole image: cubic project, packages, overlay, generate, test in a VM. `build/apply-overlay.sh` copies `overlay/` onto any target rootfs and is safe to re-run.

## Repository layout

```
overlay/                 the Slate layer, copied onto a stock Ubuntu 24.04 rootfs
  etc/slate/             system identity and session configuration
  etc/profile.d/         exports SLATE_NAME and SLATE_VERSION to every shell
  etc/systemd/system/    first boot and the hardening unit
  usr/local/bin/         the slate command, slatewin, slate-ask, slate-dev, slate-sec
  usr/local/lib/slate/   the Python layer: network, bluetooth, audio, display, power, system
  usr/share/slate/       theme and branding
  usr/share/applications/  the menu entries
build/                   apply the overlay, build the ISO
docs/                    how the pieces fit together
```

## Report a bug, suggest something, or build it yourself

- Something broken: [open an issue](https://github.com/M0SAIF-ANTNET/slate/issues/new) with the output of `slate info` and `slate doctor`.
- Something missing: an issue describing the workflow you want, not the package you think solves it.
- A fix: pull requests are welcome. Keep the shell scripts readable, test in a VM, and say which image you tested on.

The website is a separate repository, [M0SAIF-ANTNET/slate-site](https://github.com/M0SAIF-ANTNET/slate-site), deployed at [slate-site-mauve.vercel.app](https://slate-site-mauve.vercel.app/).

## Download

- ISO: [`slate-2026.12.30-amd64.iso`](https://huggingface.co/datasets/shon-AI/slate-iso/resolve/main/slate-2026.12.30-amd64.iso), 4.7 GB
- md5: `d8a34d7e909868b4e6f3a1addd684f6c`

## Status

Early. The layer is in place and the image builds and boots. The compatibility layer is the part under active work: a Wine theme that matches `slate.css`, and a table of default recipes so common installers need no flags.

## License

There is no `LICENSE` file in this repository yet, so the default applies: copyright Mohamed Abdelsamea, all rights reserved. If you want to use Slate in your own project, open an issue and ask.
