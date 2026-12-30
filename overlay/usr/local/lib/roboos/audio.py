#!/usr/bin/env python3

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
    result = run(["wpctl", "status"])
    return result["success"]


def parse_volume(value):
    value = value.strip()

    if not value:
        return None

    if " " in value:
        value = value.split()[0]

    if "%" in value:
        value = value.replace("%", "")

    try:
        return float(value)
    except ValueError:
        return None


def get_default_sink():
    result = run(["wpctl", "get-default-sink"])

    if not result["success"]:
        return {
            "available": False,
            "id": None,
            "name": "",
            "error": result["stderr"],
        }

    value = result["stdout"].strip()

    return {
        "available": True,
        "id": value,
        "name": value,
        "error": "",
    }


def get_volume():
    default = get_default_sink()

    if not default["available"]:
        return {
            "available": False,
            "volume": None,
            "muted": False,
            "error": default["error"],
        }

    sink_id = default["id"]

    result = run(["wpctl", "get-volume", sink_id])

    if not result["success"]:
        return {
            "available": False,
            "volume": None,
            "muted": False,
            "error": result["stderr"],
        }

    output = result["stdout"]

    muted = "[MUTED]" in output

    volume = None

    for token in output.replace("[MUTED]", "").split():
        try:
            value = float(token)
            if 0 <= value <= 2:
                volume = round(value * 100, 1)
                break
        except ValueError:
            continue

    return {
        "available": True,
        "volume": volume,
        "muted": muted,
        "error": "",
    }


def set_volume(volume):
    try:
        volume = float(volume)
    except (TypeError, ValueError):
        return {
            "success": False,
            "error": "Invalid volume value.",
        }

    volume = max(0, min(100, volume))

    default = get_default_sink()

    if not default["available"]:
        return {
            "success": False,
            "error": default["error"],
        }

    sink_id = default["id"]
    value = f"{volume / 100:.2f}"

    result = run(
        ["wpctl", "set-volume", sink_id, value]
    )

    return {
        "success": result["success"],
        "volume": volume if result["success"] else None,
        "error": result["stderr"],
    }


def set_mute(muted):
    default = get_default_sink()

    if not default["available"]:
        return {
            "success": False,
            "error": default["error"],
        }

    sink_id = default["id"]

    result = run(
        [
            "wpctl",
            "set-mute",
            sink_id,
            "1" if muted else "0",
        ]
    )

    return {
        "success": result["success"],
        "muted": muted if result["success"] else None,
        "error": result["stderr"],
    }


def toggle_mute():
    default = get_default_sink()

    if not default["available"]:
        return {
            "success": False,
            "error": default["error"],
        }

    sink_id = default["id"]

    result = run(
        ["wpctl", "set-mute", sink_id, "toggle"]
    )

    return {
        "success": result["success"],
        "error": result["stderr"],
    }


def outputs():
    result = run(["wpctl", "status"])

    if not result["success"]:
        return {
            "available": False,
            "outputs": [],
            "error": result["stderr"],
        }

    outputs = []
    in_audio_section = False
    in_sinks = False

    for line in result["stdout"].splitlines():
        stripped = line.strip()

        if stripped == "Audio":
            in_audio_section = True
            continue

        if not in_audio_section:
            continue

        if stripped == "Sinks:":
            in_sinks = True
            continue

        if in_sinks:
            if stripped.startswith("Sources:"):
                break

            if not stripped:
                continue

            clean = stripped.replace("*", "", 1).strip()

            if "." not in clean:
                continue

            parts = clean.split(".", 1)

            try:
                sink_id = int(parts[0].strip())
            except ValueError:
                continue

            name = parts[1].strip()

            outputs.append(
                {
                    "id": sink_id,
                    "name": name,
                }
            )

    return {
        "available": True,
        "outputs": outputs,
        "error": "",
    }


def audio_info():
    default = get_default_sink()
    volume = get_volume()
    output_devices = outputs()

    return {
        "available": (
            default["available"]
            or volume["available"]
            or output_devices["available"]
        ),
        "default": default,
        "volume": volume,
        "outputs": output_devices,
    }
