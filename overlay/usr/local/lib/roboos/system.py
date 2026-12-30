#!/usr/bin/env python3

import os
import subprocess
import shutil
import re


def run(cmd):
    try:
        p = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=5
        )
        return p.stdout.strip()
    except Exception:
        return ""


def exists(command):
    return shutil.which(command) is not None


def cpu_info():
    model = ""
    cores = 0

    try:
        with open("/proc/cpuinfo", "r", encoding="utf-8") as f:
            text = f.read()

        match = re.search(r"model name\s*:\s*(.+)", text)
        if match:
            model = match.group(1).strip()

        cores = os.cpu_count() or 0

    except Exception:
        pass

    return {
        "model": model or "Unknown CPU",
        "cores": cores,
    }


def memory_info():
    total = 0
    available = 0

    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as f:
            data = f.read()

        m = re.search(r"MemTotal:\s+(\d+)", data)
        a = re.search(r"MemAvailable:\s+(\d+)", data)

        if m:
            total = int(m.group(1)) * 1024

        if a:
            available = int(a.group(1)) * 1024

    except Exception:
        pass

    return {
        "total": total,
        "available": available,
        "used": max(0, total - available),
    }


def gpu_info():
    if not exists("lspci"):
        return []

    output = run(["lspci"])
    return [
        line for line in output.splitlines()
        if re.search(r"VGA compatible controller|3D controller|Display controller",
                     line, re.IGNORECASE)
    ]


def usb_info():
    if not exists("lsusb"):
        return []

    output = run(["lsusb"])
    return output.splitlines() if output else []


def network_info():
    if not exists("nmcli"):
        return []

    output = run([
        "nmcli",
        "-t",
        "-f",
        "DEVICE,TYPE,STATE,CONNECTION",
        "device"
    ])

    return output.splitlines() if output else []


def bluetooth_status():
    if not exists("bluetoothctl"):
        return "Unavailable"

    output = run(["bluetoothctl", "show"])

    if "Powered: yes" in output:
        return "Enabled"

    if "Powered: no" in output:
        return "Disabled"

    return "Unavailable"


def camera_info():
    devices = []

    for path in ["/dev"]:
        try:
            for name in os.listdir(path):
                if name.startswith("video"):
                    devices.append("/dev/" + name)
        except Exception:
            pass

    return devices


def serial_info():
    devices = []

    try:
        for name in os.listdir("/dev"):
            if (
                name.startswith("ttyUSB")
                or name.startswith("ttyACM")
            ):
                devices.append("/dev/" + name)
    except Exception:
        pass

    return devices


def can_info():
    if not exists("ip"):
        return []

    output = run(["ip", "-details", "link", "show", "type", "can"])

    interfaces = []

    for line in output.splitlines():
        if ": " in line and "can" in line:
            match = re.match(r"\d+:\s+([^:]+):", line)
            if match:
                interfaces.append(match.group(1))

    return interfaces


def ros_info():
    if exists("ros2"):
        distro = os.environ.get("ROS_DISTRO", "")
        return {
            "installed": True,
            "distro": distro or "Detected",
        }

    return {
        "installed": False,
        "distro": "",
    }


def developer_info():
    tools = {}

    commands = {
        "Python": ["python3", "--version"],
        "Git": ["git", "--version"],
        "CMake": ["cmake", "--version"],
        "GDB": ["gdb", "--version"],
        "GCC": ["gcc", "--version"],
        "G++": ["g++", "--version"],
    }

    for name, command in commands.items():
        if exists(command[0]):
            output = run(command)
            tools[name] = output.splitlines()[0] if output else "Installed"
        else:
            tools[name] = "Not installed"

    return tools


def workspace_info():
    home = os.path.expanduser("~")
    workspace = os.path.join(home, "robot_ws")

    return {
        "path": workspace,
        "exists": os.path.isdir(workspace),
        "src": os.path.isdir(os.path.join(workspace, "src")),
    }


def storage_info():
    output = run(["df", "-h", "/"])

    if not output:
        return ""

    lines = output.splitlines()

    if len(lines) >= 2:
        return lines[1]

    return ""


def system_overview():
    return {
        "cpu": cpu_info(),
        "memory": memory_info(),
        "gpu": gpu_info(),
        "usb": usb_info(),
        "network": network_info(),
        "bluetooth": bluetooth_status(),
        "camera": camera_info(),
        "serial": serial_info(),
        "can": can_info(),
        "ros": ros_info(),
        "developer": developer_info(),
        "workspace": workspace_info(),
        "storage": storage_info(),
    }




def network_control_info():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from network import (
            network_status,
            wifi_status,
            wifi_networks,
            devices,
        )

        return {
            "status": network_status(),
            "wifi": wifi_status(),
            "networks": wifi_networks(),
            "devices": devices(),
        }

    except Exception as e:
        return {
            "available": False,
            "error": str(e),
        }


def bluetooth_control_info():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import (
            status,
            paired_devices,
        )

        return {
            "status": status(),
            "paired": paired_devices(),
        }

    except Exception as e:
        return {
            "available": False,
            "error": str(e),
        }


def bluetooth_power_set(enabled):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import set_power

        return set_power(enabled)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_scan():

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import scan

        return scan()

    except Exception as e:

        return {
            "available": False,
            "devices": [],
            "error": str(e)
        }


def bluetooth_pair(address):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import pair

        return pair(address)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_connect(address):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import connect

        return connect(address)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_disconnect(address):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import disconnect

        return disconnect(address)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_remove(address):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import remove

        return remove(address)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_power_set(enabled):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import set_power

        return set_power(enabled)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_scan():

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import scan

        return scan()

    except Exception as e:

        return {
            "available": False,
            "devices": [],
            "error": str(e)
        }


def bluetooth_pair(address):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import pair

        return pair(address)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_connect(address):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import connect

        return connect(address)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_disconnect(address):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import disconnect

        return disconnect(address)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


def bluetooth_remove(address):

    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")

        from bluetooth import remove

        return remove(address)

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }

def wifi_set(enabled):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from network import wifi_set
        return wifi_set(enabled)
    except Exception as e:
        return {"success": False, "error": str(e)}


def wifi_connect(ssid, password=None):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from network import wifi_connect
        return wifi_connect(ssid, password)
    except Exception as e:
        return {"success": False, "error": str(e)}


def network_disconnect(device):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from network import disconnect
        return disconnect(device)
    except Exception as e:
        return {"success": False, "error": str(e)}

def power_info():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from power import system_power_info
        return system_power_info()
    except Exception as e:
        return {
            "available": False,
            "error": str(e)
        }


def power_get_profile():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from power import get_profile
        return get_profile()
    except Exception as e:
        return {
            "available": False,
            "profile": "",
            "error": str(e)
        }


def power_set_profile(profile):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from power import set_profile
        return set_profile(profile)
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def audio_info():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from audio import audio_info as get_audio_info
        return get_audio_info()
    except Exception as e:
        return {
            "available": False,
            "error": str(e),
        }


def audio_set_volume(volume):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from audio import set_volume
        return set_volume(volume)
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


def audio_set_mute(muted):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from audio import set_mute
        return set_mute(muted)
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


def audio_toggle_mute():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from audio import toggle_mute
        return toggle_mute()
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }

def display_info():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from display import display_info as get_display_info
        return get_display_info()
    except Exception as e:
        return {
            "available": False,
            "outputs": [],
            "brightness": {
                "available": False,
                "devices": [],
            },
            "error": str(e),
        }


def display_outputs():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from display import outputs
        return outputs()
    except Exception as e:
        return {
            "available": False,
            "outputs": [],
            "error": str(e),
        }


def display_modes(output_name):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from display import modes
        return modes(output_name)
    except Exception as e:
        return {
            "available": False,
            "output": output_name,
            "modes": [],
            "error": str(e),
        }


def display_set_mode(output_name, width, height, refresh_rate=None):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from display import set_mode
        return set_mode(
            output_name,
            width,
            height,
            refresh_rate,
        )
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


def display_brightness_info():
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from display import brightness_info
        return brightness_info()
    except Exception as e:
        return {
            "available": False,
            "devices": [],
            "error": str(e),
        }


def display_set_brightness(device_name, percentage):
    try:
        import sys
        sys.path.insert(0, "/usr/local/lib/roboos")
        from display import set_brightness
        return set_brightness(
            device_name,
            percentage,
        )
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }
