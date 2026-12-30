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


def parse_fields(line, count):
    parts = []
    current = []
    escaped = False

    for char in line:
        if escaped:
            current.append(char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == ":" and len(parts) < count - 1:
            parts.append("".join(current))
            current = []
        else:
            current.append(char)

    parts.append("".join(current))
    return parts


def network_status():
    result = run([
        "nmcli", "-t",
        "-f", "STATE,CONNECTIVITY",
        "general"
    ])

    if not result["success"]:
        return {
            "available": False,
            "state": "unavailable",
            "connectivity": "unknown",
            "error": result["stderr"],
        }

    parts = parse_fields(result["stdout"], 2)

    return {
        "available": True,
        "state": parts[0] if parts else "unknown",
        "connectivity": parts[1] if len(parts) > 1 else "unknown",
        "error": "",
    }


def wifi_status():
    result = run([
        "nmcli",
        "radio",
        "wifi"
    ])

    if not result["success"]:
        return {
            "available": False,
            "enabled": False,
            "state": "unavailable",
            "error": result["stderr"],
        }

    state = result["stdout"].strip()

    return {
        "available": True,
        "enabled": state == "enabled",
        "state": state,
        "error": "",
    }


def wifi_enabled():
    return wifi_status()["enabled"]


def wifi_set(enabled):
    result = run([
        "nmcli",
        "radio",
        "wifi",
        "on" if enabled else "off"
    ])

    return {
        "success": result["success"],
        "enabled": enabled if result["success"] else None,
        "error": result["stderr"],
    }


def wifi_current():
    result = run([
        "nmcli",
        "-t",
        "-f",
        "IN-USE,SSID,SIGNAL,SECURITY,DEVICE",
        "device",
        "wifi",
        "list"
    ])

    if not result["success"]:
        return {
            "available": False,
            "connected": False,
            "ssid": "",
            "signal": None,
            "security": "",
            "device": "",
            "error": result["stderr"],
        }

    for line in result["stdout"].splitlines():
        parts = parse_fields(line, 5)

        if len(parts) != 5:
            continue

        active, ssid, signal, security, device = parts

        if active == "*":
            return {
                "available": True,
                "connected": True,
                "ssid": ssid,
                "signal": int(signal) if signal.isdigit() else None,
                "security": security or "Open",
                "device": device,
                "error": "",
            }

    return {
        "available": True,
        "connected": False,
        "ssid": "",
        "signal": None,
        "security": "",
        "device": "",
        "error": "",
    }


def wifi_ip_info(device):
    if not device:
        return {
            "ip": "",
            "gateway": "",
        }

    address = run([
        "nmcli",
        "-g",
        "IP4.ADDRESS",
        "device",
        "show",
        device
    ])

    gateway = run([
        "nmcli",
        "-g",
        "IP4.GATEWAY",
        "device",
        "show",
        device
    ])

    ip = ""

    if address["success"]:
        for line in address["stdout"].splitlines():
            if line.strip():
                ip = line.strip().split("/", 1)[0]
                break

    gw = ""

    if gateway["success"]:
        gw = next(
            (
                line.strip()
                for line in gateway["stdout"].splitlines()
                if line.strip()
            ),
            ""
        )

    return {
        "ip": ip,
        "gateway": gw,
    }


def wifi_networks():
    result = run([
        "nmcli",
        "-t",
        "-f",
        "IN-USE,SSID,SIGNAL,SECURITY,CHAN,RATE",
        "device",
        "wifi",
        "list"
    ])

    if not result["success"]:
        return {
            "available": False,
            "networks": [],
            "error": result["stderr"],
        }

    networks = []

    for line in result["stdout"].splitlines():
        parts = parse_fields(line, 6)

        if len(parts) != 6:
            continue

        active, ssid, signal, security, channel, rate = parts

        if not ssid:
            continue

        networks.append({
            "active": active == "*",
            "ssid": ssid,
            "signal": int(signal) if signal.isdigit() else None,
            "security": security or "Open",
            "channel": channel,
            "rate": rate,
        })

    networks.sort(
        key=lambda item: (
            not item["active"],
            -(item["signal"] or 0),
            item["ssid"].lower(),
        )
    )

    return {
        "available": True,
        "networks": networks,
        "error": "",
    }


def wifi_connect(ssid, password=None):
    command = [
        "nmcli",
        "device",
        "wifi",
        "connect",
        ssid
    ]

    if password:
        command += [
            "password",
            password
        ]

    result = run(command, timeout=30)

    return {
        "success": result["success"],
        "output": result["stdout"],
        "error": result["stderr"],
    }


def disconnect(device):
    result = run([
        "nmcli",
        "device",
        "disconnect",
        device
    ], timeout=20)

    return {
        "success": result["success"],
        "output": result["stdout"],
        "error": result["stderr"],
    }


def devices():
    result = run([
        "nmcli",
        "-t",
        "-f",
        "DEVICE,TYPE,STATE,CONNECTION",
        "device"
    ])

    if not result["success"]:
        return {
            "available": False,
            "devices": [],
            "error": result["stderr"],
        }

    devices = []

    for line in result["stdout"].splitlines():
        parts = parse_fields(line, 4)

        if len(parts) != 4:
            continue

        device, device_type, state, connection = parts

        devices.append({
            "device": device,
            "type": device_type,
            "state": state,
            "connection": connection,
        })

    return {
        "available": True,
        "devices": devices,
        "error": "",
    }
