#!/usr/bin/env bash

set -e

mkdir -p 
"$HOME/robot_ws/src" 
"$HOME/robot_ws/build" 
"$HOME/robot_ws/install" 
"$HOME/robot_ws/log"

if [ ! -f "$HOME/robot_ws/README.md" ]; then
cat > "$HOME/robot_ws/README.md" <<'README'

# RoboOS Robotics Workspace

Default workspace for robotics development.

## Directories

* src/      Source code and robotics packages
* build/    Build artifacts
* install/  Installed workspace artifacts
* log/      Build and runtime logs

## Recommended workflow

cd ~/robot_ws

Use the robo command for RoboOS workspace tools.
README
fi
