#!/usr/bin/env python3

import os
import platform
import subprocess


CONFIG = "/etc/slate/system.conf"


def read_config():
    config = {}

    if not os.path.exists(CONFIG):
        return config

    with open(CONFIG, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            config[key.strip()] = value.strip().strip('"')

    return config


def get_system_info():
    config = read_config()

    return {
        "name": config.get("SLATE_NAME", "Slate"),
        "version": config.get("SLATE_VERSION", "unknown"),
        "base": config.get("SLATE_BASE", "unknown"),
        "codename": config.get("SLATE_CODENAME", "unknown"),
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "hostname": platform.node(),
    }


def run_command(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False
        )

        return result.stdout.strip()

    except Exception as e:
        return str(e)
