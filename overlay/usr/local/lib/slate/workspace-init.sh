#!/usr/bin/env bash
# slate workspace init - lay out ~/dev_ws and drop a short README in it.
set -e

mkdir -p \
    "$HOME/dev_ws/src" \
    "$HOME/dev_ws/build" \
    "$HOME/dev_ws/install" \
    "$HOME/dev_ws/log"

if [ ! -f "$HOME/dev_ws/README.md" ]; then
cat > "$HOME/dev_ws/README.md" <<'README'
# Slate Workspace

Default workspace for development.

## Directories

* src/      Source code and packages
* build/    Build artifacts
* install/  Installed workspace artifacts
* log/      Build and runtime logs

## Recommended workflow

cd ~/dev_ws

Use the slate command for Slate workspace tools.
README
fi
