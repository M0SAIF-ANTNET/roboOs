# Running Windows programs as if they were native

The goal: a robotics or AI engineer opens a Windows-only tool and it just works.
No Wine prefix to configure, no terminal window, no "Windows program" second class
citizen. It appears in the menu, opens its files, and behaves like any other app.

## What the reference implementation does

The Proteus 8 install on this machine is the model. It is plain Wine, arranged well:

- one dedicated prefix, `~/.wine-proteus`, so nothing else can break it;
- `winetricks` corefonts (arial, times, courier, georgia, verdana, ...), because
  Windows tools draw their UI with those fonts and fall apart without them;
- Wine's own desktop-entry generation, pointing at the Start Menu `.lnk` rather
  than the raw `.exe`, with `StartupWMClass=pds.exe` so the window groups under
  its own icon;
- an icon extracted from the executable;
- `WINEDEBUG=-all` so the console stays quiet.

That is the whole trick. Nothing about it is Proteus-specific: it is a repeatable
recipe per application.

## What RoboOS does with it

`robowin` turns that recipe into one command, and isolates every application the
way the Proteus install isolates itself:

| Step | What happens |
| --- | --- |
| `robowin install setup.exe` | creates `~/.local/share/robowin/prefixes/<app>`, runs the installer there, finds the program it installed |
| recipe | `--recipe corefonts,vcredist2022` applies winetricks inside that prefix only |
| menu entry | writes `robowin-<app>.desktop` with the extracted icon, `Terminal=false` |
| launch | `robowin run <app>` starts it detached with `WINEDEBUG=-all`, output to a log, no console |
| files | `robowin associate <app> application/pdf` makes it the default handler for that type |
| removal | `robowin remove <app>` deletes the entry and the prefix together |

Because each application owns its prefix, a bad installer damages one app, not the
system. Because the entry is a normal desktop file, the application is
indistinguishable from a native one in the menu, in the dock, and in file dialogs.

## Where the seam is still visible

- A Windows application draws its own windows; on a dark GTK theme it may look
  slightly foreign. The theme's window decorations still apply.
- File dialogs inside the application are Windows dialogs.
- Some installers need a specific .NET or Visual C++ runtime; that is what
  `--recipe` is for.

These are the next things to smooth over: a RoboOS Wine theme that matches
`roboos.css`, and a per-app default recipe table so the common installers need no
flags at all.

## Doctor

`robowin doctor` reports the pieces: wine, winetricks, icoutils, xdg-mime, and how
many applications and prefixes exist. `robo doctor` includes the same check.
