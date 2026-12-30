#!/usr/bin/env python3

import subprocess
import time


def run(command, timeout=15):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout,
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


def available():
    result = run(["bluetoothctl", "show"])

    return (
        result["success"]
        and "Controller" in result["stdout"]
    )


def status():
    result = run(["bluetoothctl", "show"])

    if not result["success"]:
        return {
            "available": False,
            "powered": False,
            "controller": "",
            "error": result["stderr"],
        }

    powered = False
    controller = ""

    for line in result["stdout"].splitlines():
        line = line.strip()

        if line.startswith("Controller "):
            controller = line.split(" ", 2)[1]

        elif line.startswith("Powered:"):
            powered = (
                line.split(":", 1)[1].strip()
                == "yes"
            )

    return {
        "available": bool(controller),
        "powered": powered,
        "controller": controller,
        "error": "",
    }


def power_status():
    return status()["powered"]


def set_power(enabled):
    result = run([
        "bluetoothctl",
        "power",
        "on" if enabled else "off"
    ])

    return {
        "success": result["success"],
        "powered": enabled if result["success"] else None,
        "output": result["stdout"],
        "error": result["stderr"],
    }


def parse_devices(output):
    devices = []

    for line in output.splitlines():
        line = line.strip()

        if not line.startswith("Device "):
            continue

        parts = line.split(" ", 2)

        if len(parts) < 3:
            continue

        devices.append({
            "address": parts[1],
            "name": parts[2],
        })

    return devices


def devices():
    result = run([
        "bluetoothctl",
        "devices"
    ])

    if not result["success"]:
        return {
            "available": False,
            "devices": [],
            "error": result["stderr"],
        }

    return {
        "available": True,
        "devices": parse_devices(result["stdout"]),
        "error": "",
    }


def paired_devices():
    result = run([
        "bluetoothctl",
        "devices",
        "Paired"
    ])

    if not result["success"]:
        return {
            "available": False,
            "devices": [],
            "error": result["stderr"],
        }

    return {
        "available": True,
        "devices": parse_devices(result["stdout"]),
        "error": "",
    }


def connected_devices():
    result = run([
        "bluetoothctl",
        "devices",
        "Connected"
    ])

    if not result["success"]:
        return {
            "available": False,
            "devices": [],
            "error": result["stderr"],
        }

    return {
        "available": True,
        "devices": parse_devices(result["stdout"]),
        "error": "",
    }


def scan(duration=6):
    start = run([
        "bluetoothctl",
        "scan",
        "on"
    ])

    if not start["success"]:
        return {
            "available": False,
            "devices": [],
            "error": start["stderr"],
        }

    try:
        time.sleep(duration)
        return devices()

    finally:
        run([
            "bluetoothctl",
            "scan",
            "off"
        ])


def pair(address):
    result = run(
        ["bluetoothctl", "pair", address],
        timeout=30
    )

    return {
        "success": result["success"],
        "output": result["stdout"],
        "error": result["stderr"],
    }


def connect(address):
    result = run(
        ["bluetoothctl", "connect", address],
        timeout=30
    )

    return {
        "success": result["success"],
        "output": result["stdout"],
        "error": result["stderr"],
    }


def disconnect(address):
    result = run(
        ["bluetoothctl", "disconnect", address],
        timeout=30
    )

    return {
        "success": result["success"],
        "output": result["stdout"],
        "error": result["stderr"],
    }


def remove(address):
    result = run(
        ["bluetoothctl", "remove", address],
        timeout=15
    )

    return {
        "success": result["success"],
        "output": result["stdout"],
        "error": result["stderr"],
    }


def info():
    result = run([
        "bluetoothctl",
        "show"
    ])

    return result["stdout"]
