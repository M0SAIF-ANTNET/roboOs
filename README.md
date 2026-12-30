# RoboOS
<p align="center">
  <img src="https://github.com/user-attachments/assets/00ee3db5-e2a3-4a11-868f-9f71f39c7630" alt="logo_roboos_main_no_bg" width="300" />
</p>

> **A light, terminal-first Linux that comes with the tools already in place, and runs Windows-only programs as if they were native.**

RoboOS is a small system built on **Ubuntu 24.04 LTS** for people who live on a machine all day. It boots to a terminal, everything important is one command away, the desktop is there when you want it, and a program that only exists for Windows opens like any other app.

## What it is

- **Terminal first.** You land in a shell. The graphical session is XFCE on Xorg, started with `startx`, and it is optional.
- **One command for the system.** `robo` reports what the machine is, checks the tooling it depends on, lists the hardware, and opens settings.
- **Windows programs just run.** `robowin install setup.exe` gives that program its own environment, a menu entry and its own icon. No Wine console, no prefix juggling, no second-class application.

## The robo command

| Command | Does |
| --- | --- |
| `robo info` | name, version, base, kernel, architecture |
| `robo doctor` | checks the tooling the system depends on |
| `robo devices` | CPU, memory, GPU, USB, serial, CAN, camera, storage |
| `robo settings` | opens the settings app |
| `robo workspace` | sets up and opens the developer workspace |
| `robo win ...` | everything in `robowin` |

## Windows programs

Every application gets its own Wine environment, so one bad installer cannot damage the system or another app.

```bash
robowin install ~/Downloads/setup.exe --name "My App" --recipe corefonts,vcredist2022
robowin list
robowin run my-app
robowin associate my-app application/pdf
robowin remove my-app
robowin doctor
```

`install` creates the environment, runs the installer, works out which program it installed, extracts its icon and writes a normal desktop entry with `Terminal=false`. `run` starts it detached with the Wine console silenced. `remove` deletes the entry and the environment together. `docs/compatibility.md` explains the design and where it still shows a seam.

## Repository layout

```
overlay/            the RoboOS layer, copied onto a stock Ubuntu 24.04 rootfs
  etc/roboos/       system identity and session configuration
  etc/profile.d/    exports ROBOOS_VERSION to every shell
  usr/local/bin/    the robo command, robowin, robo-browser
  usr/local/lib/    the Python layer: network, bluetooth, audio, display, power, system
  usr/share/roboos/ the settings app, theme and branding
  usr/share/applications/  the menu entries
build/              apply the overlay, build the ISO
docs/               how the pieces fit together
```

## Build it

```bash
sudo ./build/apply-overlay.sh /      # onto a mounted image or a cubic chroot
```

`build/build-iso.md` walks the whole image: cubic project, packages, overlay, generate, test in a VM. `docs/architecture.md` explains what each module wraps.

## Status

Early. The layer is in place and the image builds. The compatibility layer is the part under active work: the remaining seam is a Wine theme that matches `roboos.css`, and a table of default recipes so common installers need no flags.
