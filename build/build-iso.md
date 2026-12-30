# Building the Slate ISO

The current image was produced with [cubic](https://github.com/PJ-Singh-001/Cubic) from
`ubuntu-24.04.5-live-server-amd64.iso` (Noble). The steps below reproduce it.

## 1. Start a cubic project

```bash
sudo add-apt-repository ppa:cubic-workshop/ppa
sudo apt update && sudo apt install cubic
cubic            # New Project -> pick the Ubuntu 24.04.5 live-server ISO
```

cubic unpacks the ISO into a chroot and drops you into a terminal inside it.

## 2. Install the desktop and hardware stack

Slate boots to a terminal. The graphical session is XFCE on Xorg, started with
`startx`; there is no display manager. Inside the chroot:

```bash
apt update
apt install --no-install-recommends xfce4 xfce4-terminal xorg \
    network-manager bluez pulseaudio-utils brightnessctl \
    power-profiles-daemon usbutils pciutils python3-gi python3-gi-cairo
```

## 3. Apply the overlay

Copy this repository into the chroot and run the installer against `/`:

```bash
sudo ./build/apply-overlay.sh /
```

That writes the `slate` CLI, the Python modules under `/usr/local/lib/slate`,
the configs in `/etc/slate`, the settings app, theme, branding, and the
desktop entries and menu category.

## 4. Finish the image

Back in cubic: set the volume label, compression (zstd), then **Generate**.
cubic writes the ISO next to the original and prints its MD5.

## 5. Test before shipping

Boot the ISO in a VM (the build VM used `qemu-system-x86_64` with an OVMF
firmware vars file), check `slate info`, `slate doctor`, `slate devices`, then
`slate settings` and `slate workspace` under X.
