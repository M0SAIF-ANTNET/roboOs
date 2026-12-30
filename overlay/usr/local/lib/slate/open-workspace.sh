#!/usr/bin/env bash

set -e

mkdir -p \
    "$HOME/dev_ws/src" \
    "$HOME/dev_ws/build" \
    "$HOME/dev_ws/install" \
    "$HOME/dev_ws/log"

exec thunar "$HOME/dev_ws"
