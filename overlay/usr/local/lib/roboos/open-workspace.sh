#!/usr/bin/env bash

set -e

mkdir -p \
    "$HOME/robot_ws/src" \
    "$HOME/robot_ws/build" \
    "$HOME/robot_ws/install" \
    "$HOME/robot_ws/log"

exec thunar "$HOME/robot_ws"
