#!/usr/bin/env python3

import os
import re
import subprocess


def run(command, timeout=10):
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
    if not os.environ.get("DISPLAY"):
        return False

    result = run(["xrandr", "--query"])
    return result["success"]


def outputs():
    if not os.environ.get("DISPLAY"):
        return {
            "available": False,
            "outputs": [],
            "error": "No active X11 display session.",
        }

    result = run(["xrandr", "--query"])

    if not result["success"]:
        return {
            "available": False,
            "outputs": [],
            "error": result["stderr"] or "xrandr failed.",
        }

    detected = []

    for line in result["stdout"].splitlines():

        # Example:
        # HDMI-1 connected primary 1920x1080+0+0 ...
        # DP-1 disconnected ...
        match = re.match(
            r"^(\S+)\s+(connected|disconnected)(.*)$",
            line.strip(),
        )

        if not match:
            continue

        name = match.group(1)
        status = match.group(2)
        details = match.group(3).strip()

        primary = "primary" in details

        current = None

        # Detect current mode from geometry:
        # 1920x1080+0+0
        geometry = re.search(
            r"(\d+)x(\d+)\+\-?\d+\+\-?\d+",
            details,
        )

        if geometry:
            current = {
                "width": int(geometry.group(1)),
                "height": int(geometry.group(2)),
            }

        detected.append({
            "name": name,
            "connected": status == "connected",
            "primary": primary,
            "current": current,
        })

    return {
        "available": True,
        "outputs": detected,
        "error": "",
    }


def modes(output_name):
    if not os.environ.get("DISPLAY"):
        return {
            "available": False,
            "output": output_name,
            "modes": [],
            "error": "No active X11 display session.",
        }

    result = run(["xrandr", "--query"])

    if not result["success"]:
        return {
            "available": False,
            "output": output_name,
            "modes": [],
            "error": result["stderr"] or "xrandr failed.",
        }

    lines = result["stdout"].splitlines()

    in_output = False
    detected = []

    for line in lines:

        if line and not line.startswith(" "):
            if line.startswith(output_name + " "):
                in_output = True
                continue

            if in_output:
                break

        if not in_output:
            continue

        stripped = line.strip()

        # Typical xrandr mode:
        # 1920x1080    60.00*+  59.94
        match = re.match(
            r"^(\d+)x(\d+)\s+(.*)$",
            stripped,
        )

        if not match:
            continue

        width = int(match.group(1))
        height = int(match.group(2))
        rates_text = match.group(3)

        rates = []

        for token in rates_text.split():
            token = token.replace("*", "").replace("+", "")

            try:
                rate = float(token)
                rates.append(rate)
            except ValueError:
                continue

        detected.append({
            "width": width,
            "height": height,
            "refresh_rates": rates,
        })

    return {
        "available": True,
        "output": output_name,
        "modes": detected,
        "error": "",
    }


def current_mode(output_name):
    result = modes(output_name)

    if not result["available"]:
        return result

    if not os.environ.get("DISPLAY"):
        return {
            "available": False,
            "output": output_name,
            "mode": None,
            "error": "No active X11 display session.",
        }

    query = run(["xrandr", "--query"])

    if not query["success"]:
        return {
            "available": False,
            "output": output_name,
            "mode": None,
            "error": query["stderr"],
        }

    for line in query["stdout"].splitlines():

        if not line.startswith(" "):
            continue

        stripped = line.strip()

        match = re.match(
            r"^(\d+)x(\d+)\s+(.*)$",
            stripped,
        )

        if not match:
            continue

        width = int(match.group(1))
        height = int(match.group(2))
        rates_text = match.group(3)

        if "*" not in rates_text:
            continue

        refresh_rates = []

        for token in rates_text.split():
            is_current = "*" in token

            token = token.replace("*", "").replace("+", "")

            try:
                rate = float(token)

                if is_current:
                    refresh_rates.append(rate)

            except ValueError:
                continue

        return {
            "available": True,
            "output": output_name,
            "mode": {
                "width": width,
                "height": height,
                "refresh_rates": refresh_rates,
            },
            "error": "",
        }

    return {
        "available": True,
        "output": output_name,
        "mode": None,
        "error": "",
    }


def set_mode(output_name, width, height, refresh_rate=None):
    if not os.environ.get("DISPLAY"):
        return {
            "success": False,
            "error": "No active X11 display session.",
        }

    try:
        width = int(width)
        height = int(height)

        if refresh_rate is not None:
            refresh_rate = float(refresh_rate)

    except (TypeError, ValueError):
        return {
            "success": False,
            "error": "Invalid display mode.",
        }

    mode = f"{width}x{height}"

    if refresh_rate is not None:
        mode = f"{mode}_{refresh_rate:g}"

    result = run([
        "xrandr",
        "--output",
        output_name,
        "--mode",
        f"{width}x{height}",
    ])

    if not result["success"]:
        return {
            "success": False,
            "error": result["stderr"] or "Failed to change display mode.",
        }

    if refresh_rate is not None:
        result = run([
            "xrandr",
            "--output",
            output_name,
            "--rate",
            f"{refresh_rate:g}",
        ])

        if not result["success"]:
            return {
                "success": False,
                "error": result["stderr"] or "Failed to change refresh rate.",
            }

    return {
        "success": True,
        "output": output_name,
        "width": width,
        "height": height,
        "refresh_rate": refresh_rate,
        "error": "",
    }


def brightness_info():
    backlight_dir = "/sys/class/backlight"

    if not os.path.isdir(backlight_dir):
        return {
            "available": False,
            "method": None,
            "devices": [],
            "error": "No hardware backlight interface detected.",
        }

    devices = []

    try:
        names = sorted(os.listdir(backlight_dir))
    except OSError as e:
        return {
            "available": False,
            "method": "sysfs",
            "devices": [],
            "error": str(e),
        }

    for name in names:

        base = os.path.join(backlight_dir, name)

        try:
            with open(
                os.path.join(base, "max_brightness"),
                "r",
                encoding="utf-8",
            ) as f:
                maximum = int(f.read().strip())

            with open(
                os.path.join(base, "brightness"),
                "r",
                encoding="utf-8",
            ) as f:
                current = int(f.read().strip())

        except (OSError, ValueError):
            continue

        percentage = 0

        if maximum > 0:
            percentage = round((current / maximum) * 100, 1)

        devices.append({
            "name": name,
            "current": current,
            "maximum": maximum,
            "percentage": percentage,
        })

    return {
        "available": bool(devices),
        "method": "sysfs" if devices else None,
        "devices": devices,
        "error": "" if devices else "No readable backlight devices detected.",
    }


def set_brightness(device_name, percentage):
    info = brightness_info()

    if not info["available"]:
        return {
            "success": False,
            "error": info["error"],
        }

    try:
        percentage = float(percentage)
    except (TypeError, ValueError):
        return {
            "success": False,
            "error": "Invalid brightness value.",
        }

    percentage = max(0, min(100, percentage))

    device = None

    for item in info["devices"]:
        if item["name"] == device_name:
            device = item
            break

    if device is None:
        return {
            "success": False,
            "error": f"Backlight device not found: {device_name}",
        }

    value = round(
        (percentage / 100) * device["maximum"]
    )

    path = os.path.join(
        "/sys/class/backlight",
        device_name,
        "brightness",
    )

    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(str(value))

        return {
            "success": True,
            "device": device_name,
            "percentage": percentage,
            "error": "",
        }

    except PermissionError:
        return {
            "success": False,
            "error": "Permission denied while changing brightness.",
        }

    except OSError as e:
        return {
            "success": False,
            "error": str(e),
        }


def display_info():
    output_info = outputs()
    backlight = brightness_info()

    return {
        "available": output_info["available"],
        "outputs": output_info["outputs"],
        "brightness": backlight,
        "error": output_info["error"],
    }
