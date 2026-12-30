#!/usr/bin/env python3

import subprocess


def run(command, timeout=10):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout
        )

        return {
            "success": result.returncode == 0,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "returncode": result.returncode,
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": "Command timed out.",
            "returncode": -1,
        }

    except Exception as e:
        return {
            "success": False,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1,
        }


def profile_available():
    result = run([
        "powerprofilesctl",
        "list"
    ])

    return result["success"]


def get_profile():
    result = run([
        "powerprofilesctl",
        "get"
    ])

    if not result["success"]:
        return {
            "available": False,
            "profile": "",
            "error": result["stderr"]
        }

    return {
        "available": True,
        "profile": result["stdout"],
        "error": ""
    }


def set_profile(profile):
    allowed = {
        "performance",
        "balanced",
        "power-saver"
    }

    if profile not in allowed:
        return {
            "success": False,
            "error": "Invalid power profile."
        }

    result = run([
        "powerprofilesctl",
        "set",
        profile
    ])

    return {
        "success": result["success"],
        "profile": profile if result["success"] else "",
        "error": result["stderr"]
    }


def profiles():
    result = run([
        "powerprofilesctl",
        "list"
    ])

    if not result["success"]:
        return {
            "available": False,
            "profiles": [],
            "error": result["stderr"]
        }

    profiles = []

    for line in result["stdout"].splitlines():
        line = line.strip()

        if line.startswith("*"):
            name = line[1:].strip()
            profiles.append({
                "name": name,
                "active": True
            })

        elif line.startswith("Performance"):
            profiles.append({
                "name": "performance",
                "active": False
            })

        elif line.startswith("Balanced"):
            profiles.append({
                "name": "balanced",
                "active": False
            })

        elif line.startswith("Power Saver"):
            profiles.append({
                "name": "power-saver",
                "active": False
            })

    return {
        "available": True,
        "profiles": profiles,
        "error": ""
    }


def battery_info():
    result = run([
        "upower",
        "-e"
    ])

    if not result["success"]:
        return {
            "available": False,
            "batteries": [],
            "error": result["stderr"]
        }

    batteries = []

    for device in result["stdout"].splitlines():
        device = device.strip()

        if "battery" not in device.lower():
            continue

        info = run([
            "upower",
            "-i",
            device
        ])

        if not info["success"]:
            continue

        data = {
            "device": device
        }

        for line in info["stdout"].splitlines():
            line = line.strip()

            if ":" not in line:
                continue

            key, value = line.split(":", 1)

            key = key.strip()
            value = value.strip()

            if key in {
                "state",
                "percentage",
                "time to empty",
                "time to full",
                "energy-full",
                "energy-full-design",
                "energy-rate",
                "voltage"
            }:
                data[key] = value

        batteries.append(data)

    return {
        "available": True,
        "batteries": batteries,
        "error": ""
    }


def system_power_info():
    return {
        "profile": get_profile(),
        "profiles": profiles(),
        "battery": battery_info()
    }
