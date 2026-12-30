#!/usr/bin/env python3

import sys
import os

sys.path.insert(0, "/usr/local/lib/slate")

import gi
gi.require_version("Gtk", "4.0")

from gi.repository import Gtk, Gdk

import system


CSS_PATH = "/usr/share/slate/theme/slate.css"


def load_css():
    provider = Gtk.CssProvider()

    try:
        provider.load_from_path(CSS_PATH)
    except Exception:
        return

    display = Gdk.Display.get_default()

    if display:
        Gtk.StyleContext.add_provider_for_display(
            display,
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )


class SlateSettings(Gtk.Application):

    def __init__(self):
        super().__init__(
            application_id="org.slate.Settings"
        )

    def do_activate(self):

        load_css()

        window = Gtk.ApplicationWindow(application=self)
        window.set_title("Slate Settings")
        window.set_default_size(1050, 680)
        window.maximize()

        root = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL
        )

        sidebar = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL
        )

        sidebar.set_size_request(245, -1)
        sidebar.add_css_class("sidebar")

        logo = Gtk.Image.new_from_file(
            "/usr/share/slate/branding/logo_slate_main_no_bg.png"
        )

        logo.set_pixel_size(115)
        logo.set_halign(Gtk.Align.CENTER)
        logo.set_margin_top(22)
        logo.set_margin_bottom(12)

        sidebar.append(logo)

        title = Gtk.Label()

        title.set_markup(
            "<span size='x-large' weight='bold'>Slate</span>"
        )

        title.set_margin_bottom(6)
        title.set_halign(Gtk.Align.CENTER)
        title.add_css_class("sidebar-title")

        subtitle = Gtk.Label(
            label="System Control Center"
        )

        subtitle.set_halign(Gtk.Align.CENTER)
        subtitle.set_margin_bottom(25)

        sidebar.append(title)
        sidebar.append(subtitle)

        content = Gtk.Stack()

        content.set_transition_type(
            Gtk.StackTransitionType.CROSSFADE
        )

        sections = {
            "Overview": self.overview_page(),

            "Display": self.display_page(),

            "Network": self.network_page(),

            "Power": self.power_page(),

            "Storage": self.storage_page(),

            "CPU & Memory": self.hardware_page(),

            "GPU": self.gpu_page(),

            "USB": self.usb_page(),

            "Bluetooth": self.bluetooth_page(),

            "Audio": self.audio_page(),

            "Cameras": self.camera_page(),

            "Serial": self.serial_page(),

            "CAN": self.can_page(),

            "Workspace": self.workspace_page(),

            "Development": self.development_page(),

            "Appearance": self.simple_page(
                "Appearance",
                "Slate visual configuration."
            ),

            "Diagnostics": self.diagnostics_page(),

            "About": self.about_page(),
        }

        for name, page in sections.items():

            button = Gtk.Button(
                label=name
            )

            button.set_margin_start(15)
            button.set_margin_end(15)
            button.set_margin_bottom(3)

            button.connect(
                "clicked",
                lambda btn, n=name:
                    content.set_visible_child_name(n)
            )

            sidebar.append(button)

            content.add_named(
                page,
                name
            )

        main = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL
        )

        header = Gtk.Label()

        header.set_markup(
            "<span size='xx-large' weight='bold'>Settings</span>"
        )

        header.set_xalign(0)
        header.set_margin_start(35)
        header.set_margin_top(30)
        header.set_margin_bottom(20)

        header.add_css_class("page-title")

        main.append(header)
        main.append(content)

        root.append(sidebar)
        root.append(main)

        window.set_child(root)
        window.present()

    def page_container(self):

        box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL
        )

        box.set_margin_start(35)
        box.set_margin_end(35)
        box.set_margin_bottom(35)
        box.set_spacing(12)

        return box

    def label(self, text):

        label = Gtk.Label(
            label=text
        )

        label.set_xalign(0)
        label.set_wrap(True)

        return label

    def section(self, title):

        label = Gtk.Label()

        label.set_markup(
            f"<span size='large' weight='bold'>{title}</span>"
        )

        label.set_xalign(0)

        return label

    def simple_page(self, title, description):

        box = self.page_container()

        box.append(
            self.section(title)
        )

        box.append(
            self.label(description)
        )

        return box

    def overview_page(self):

        box = self.page_container()

        box.append(
            self.section("System Overview")
        )

        info = system.system_overview()

        cpu = info["cpu"]
        mem = info["memory"]

        items = [

            f"CPU: {cpu['model']}",

            f"CPU cores: {cpu['cores']}",

            f"Memory: "
            f"{mem['used'] // (1024**2)} MB used / "
            f"{mem['total'] // (1024**2)} MB total",

            f"GPU: {len(info['gpu'])} detected",

            f"USB devices: {len(info['usb'])}",

            f"Cameras: {len(info['camera'])}",

            f"Serial devices: {len(info['serial'])}",

            f"CAN interfaces: {len(info['can'])}",

            f"Bluetooth: {info['bluetooth']}",


            f"Workspace: "
            + (
                "Available"
                if info["workspace"]["exists"]
                else "Not initialized"
            ),
        ]

        for item in items:

            text = str(item)

            if ": " in text:
                key, value = text.split(": ", 1)
            else:
                key, value = text, ""

            row = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL
            )

            row.add_css_class("row")

            key_label = Gtk.Label(label=key, xalign=0)
            key_label.add_css_class("row-key")
            key_label.set_hexpand(True)

            value_label = Gtk.Label(label=value, xalign=1)
            value_label.add_css_class("row-value")
            value_label.set_selectable(True)

            row.append(key_label)
            row.append(value_label)

            box.append(row)

        return box

    def network_wifi_set(self, enabled):

        try:
            import network

            return network.wifi_set(enabled)

        except Exception as e:

            return {
                "success": False,
                "error": str(e)
            }


    def network_wifi_connect(self, ssid, password=None):

        try:
            import network

            return network.wifi_connect(
                ssid,
                password
            )

        except Exception as e:

            return {
                "success": False,
                "error": str(e)
            }


    def bluetooth_set_power(self, enabled):

        try:
            import bluetooth

            return bluetooth.set_power(
                enabled
            )

        except Exception as e:

            return {
                "success": False,
                "error": str(e)
            }



    def display_page(self):
        box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=18,
        )

        box.append(self.section("Display"))

        subtitle = Gtk.Label(
            label="Configure monitors, resolution, refresh rate, and hardware brightness."
        )
        subtitle.set_xalign(0)
        subtitle.add_css_class("muted")
        box.append(subtitle)

        # Display status
        status_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8,
        )
        status_card.add_css_class("card")

        status_title = Gtk.Label(label="Display Status")
        status_title.set_xalign(0)
        status_title.add_css_class("card-title")

        status_label = Gtk.Label(
            label="Checking display session..."
        )
        status_label.set_xalign(0)
        status_label.set_wrap(True)

        status_card.append(status_title)
        status_card.append(status_label)

        box.append(status_card)

        # Monitor
        monitor_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10,
        )
        monitor_card.add_css_class("card")

        monitor_title = Gtk.Label(label="Monitor")
        monitor_title.set_xalign(0)
        monitor_title.add_css_class("card-title")

        monitor_combo = Gtk.ComboBoxText()
        monitor_combo.set_hexpand(True)

        monitor_card.append(monitor_title)
        monitor_card.append(monitor_combo)

        box.append(monitor_card)

        # Resolution
        resolution_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10,
        )
        resolution_card.add_css_class("card")

        resolution_title = Gtk.Label(
            label="Resolution & Refresh Rate"
        )
        resolution_title.set_xalign(0)
        resolution_title.add_css_class("card-title")

        resolution_combo = Gtk.ComboBoxText()
        resolution_combo.set_hexpand(True)

        apply_button = Gtk.Button(label="Apply")
        apply_button.add_css_class("suggested-action")
        apply_button.set_halign(Gtk.Align.START)

        resolution_card.append(resolution_title)
        resolution_card.append(resolution_combo)
        resolution_card.append(apply_button)

        box.append(resolution_card)

        # Brightness
        brightness_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10,
        )
        brightness_card.add_css_class("card")

        brightness_title = Gtk.Label(label="Brightness")
        brightness_title.set_xalign(0)
        brightness_title.add_css_class("card-title")

        brightness_row = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=12,
        )

        brightness_scale = Gtk.Scale.new_with_range(
            Gtk.Orientation.HORIZONTAL,
            0,
            100,
            1,
        )
        brightness_scale.set_hexpand(True)
        brightness_scale.set_draw_value(False)

        brightness_value = Gtk.Label(label="--")
        brightness_value.set_width_chars(6)
        brightness_value.set_xalign(1)

        brightness_row.append(brightness_scale)
        brightness_row.append(brightness_value)

        brightness_status = Gtk.Label(
            label="Checking hardware backlight..."
        )
        brightness_status.set_xalign(0)
        brightness_status.set_wrap(True)
        brightness_status.add_css_class("muted")

        brightness_card.append(brightness_title)
        brightness_card.append(brightness_row)
        brightness_card.append(brightness_status)

        box.append(brightness_card)

        # Refresh
        refresh_button = Gtk.Button(label="Refresh")
        refresh_button.set_halign(Gtk.Align.START)

        box.append(refresh_button)

        state = {
            "outputs": [],
            "brightness_device": None,
            "brightness_updating": False,
        }

        def load_modes(output_name):
            resolution_combo.remove_all()

            if not output_name:
                resolution_combo.set_sensitive(False)
                apply_button.set_sensitive(False)
                return

            result = system.display_modes(output_name)

            if not result.get("available"):
                resolution_combo.append_text(
                    "Display modes unavailable"
                )
                resolution_combo.set_active(0)
                resolution_combo.set_sensitive(False)
                apply_button.set_sensitive(False)
                return

            modes = result.get("modes", [])

            if not modes:
                resolution_combo.append_text(
                    "No display modes detected"
                )
                resolution_combo.set_active(0)
                resolution_combo.set_sensitive(False)
                apply_button.set_sensitive(False)
                return

            for mode in modes:
                width = mode.get("width")
                height = mode.get("height")
                rates = mode.get("refresh_rates", [])

                if rates:
                    for rate in rates:
                        resolution_combo.append_text(
                            f"{width} × {height} @ {rate:g} Hz"
                        )
                else:
                    resolution_combo.append_text(
                        f"{width} × {height}"
                    )

            resolution_combo.set_active(0)
            resolution_combo.set_sensitive(True)
            apply_button.set_sensitive(True)

        def load_displays():
            monitor_combo.remove_all()
            resolution_combo.remove_all()

            state["outputs"] = []

            result = system.display_outputs()

            if not result.get("available"):
                status_label.set_text(
                    result.get(
                        "error",
                        "No active X11 display session.",
                    )
                )

                monitor_combo.append_text(
                    "Display session unavailable"
                )
                monitor_combo.set_active(0)
                monitor_combo.set_sensitive(False)

                resolution_combo.append_text(
                    "Unavailable outside an active X11 session"
                )
                resolution_combo.set_active(0)
                resolution_combo.set_sensitive(False)

                apply_button.set_sensitive(False)
                return

            outputs = [
                item
                for item in result.get("outputs", [])
                if item.get("connected")
            ]

            state["outputs"] = outputs

            if not outputs:
                status_label.set_text(
                    "No connected displays detected."
                )

                monitor_combo.append_text(
                    "No connected displays"
                )
                monitor_combo.set_active(0)
                monitor_combo.set_sensitive(False)

                resolution_combo.append_text(
                    "No display modes available"
                )
                resolution_combo.set_active(0)
                resolution_combo.set_sensitive(False)

                apply_button.set_sensitive(False)
                return

            status_label.set_text(
                f"{len(outputs)} connected display"
                + ("s" if len(outputs) != 1 else "")
                + " detected."
            )

            monitor_combo.set_sensitive(True)

            for output in outputs:
                name = output.get("name", "Unknown")
                current = output.get("current")
                primary = output.get("primary")

                label = name

                if primary:
                    label += " (Primary)"

                if current:
                    label += (
                        f" — "
                        f"{current.get('width')} × "
                        f"{current.get('height')}"
                    )

                monitor_combo.append_text(label)

            monitor_combo.set_active(0)

        def load_brightness():
            result = system.display_brightness_info()

            if not result.get("available"):
                state["brightness_device"] = None

                brightness_scale.set_sensitive(False)
                brightness_value.set_text("--")

                brightness_status.set_text(
                    result.get(
                        "error",
                        "Hardware brightness control unavailable.",
                    )
                )
                return

            devices = result.get("devices", [])

            if not devices:
                state["brightness_device"] = None

                brightness_scale.set_sensitive(False)
                brightness_value.set_text("--")

                brightness_status.set_text(
                    "No hardware backlight device detected."
                )
                return

            device = devices[0]

            state["brightness_device"] = device.get("name")

            percentage = float(
                device.get("percentage", 0)
            )

            state["brightness_updating"] = True

            brightness_scale.set_value(percentage)

            brightness_value.set_text(
                f"{percentage:.0f}%"
            )

            state["brightness_updating"] = False

            brightness_scale.set_sensitive(True)

            brightness_status.set_text(
                f"Hardware backlight: "
                f"{device.get('name', 'unknown')}"
            )

        def refresh_all():
            load_displays()
            load_brightness()

        def on_monitor_changed(combo):
            index = combo.get_active()

            if index < 0:
                return

            if index >= len(state["outputs"]):
                return

            output = state["outputs"][index]

            load_modes(
                output.get("name")
            )

        def on_apply_clicked(_button):
            index = monitor_combo.get_active()

            if index < 0:
                return

            if index >= len(state["outputs"]):
                return

            output = state["outputs"][index]
            output_name = output.get("name")

            selected = resolution_combo.get_active_text()

            if not selected:
                return

            match = re.match(
                r"^(\d+)\s+×\s+(\d+)"
                r"(?:\s+@\s+([\d.]+)\s+Hz)?$",
                selected,
            )

            if not match:
                status_label.set_text(
                    "Invalid display mode selection."
                )
                return

            width = int(match.group(1))
            height = int(match.group(2))

            refresh_rate = None

            if match.group(3):
                refresh_rate = float(match.group(3))

            result = system.display_set_mode(
                output_name,
                width,
                height,
                refresh_rate,
            )

            if result.get("success"):
                status_label.set_text(
                    f"Display updated: "
                    f"{width} × {height}"
                    + (
                        f" @ {refresh_rate:g} Hz"
                        if refresh_rate is not None
                        else ""
                    )
                )

                GLib.timeout_add(
                    700,
                    refresh_all,
                )
            else:
                status_label.set_text(
                    result.get(
                        "error",
                        "Failed to change display mode.",
                    )
                )

        def on_brightness_changed(scale):
            if state["brightness_updating"]:
                return

            device = state.get("brightness_device")

            if not device:
                return

            value = scale.get_value()

            brightness_value.set_text(
                f"{value:.0f}%"
            )

            result = system.display_set_brightness(
                device,
                value,
            )

            if not result.get("success"):
                brightness_status.set_text(
                    result.get(
                        "error",
                        "Failed to change brightness.",
                    )
                )

        monitor_combo.connect(
            "changed",
            on_monitor_changed,
        )

        apply_button.connect(
            "clicked",
            on_apply_clicked,
        )

        brightness_scale.connect(
            "value-changed",
            on_brightness_changed,
        )

        refresh_button.connect(
            "clicked",
            lambda _button: refresh_all(),
        )

        refresh_all()

        return box

    def network_page(self):
        box = self.page_container()
        box.append(self.section("Network"))

        # ─────────────────────────────────────────────
        # Wi-Fi power
        # ─────────────────────────────────────────────

        wifi_row = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=12
        )

        wifi_info = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=3
        )
        wifi_info.set_hexpand(True)

        wifi_title = Gtk.Label(label="Wi-Fi")
        wifi_title.set_halign(Gtk.Align.START)
        wifi_title.set_markup("<b>Wi-Fi</b>")

        wifi_status = Gtk.Label(label="Checking status...")
        wifi_status.set_halign(Gtk.Align.START)
        wifi_status.add_css_class("dim-label")

        wifi_info.append(wifi_title)
        wifi_info.append(wifi_status)

        wifi_switch = Gtk.Switch()
        wifi_switch.set_valign(Gtk.Align.CENTER)

        wifi_row.append(wifi_info)
        wifi_row.append(wifi_switch)

        wifi_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12
        )
        wifi_card.add_css_class("card")
        wifi_card.append(wifi_row)

        box.append(wifi_card)

        # ─────────────────────────────────────────────
        # Controls
        # ─────────────────────────────────────────────

        controls = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=10
        )

        refresh_button = Gtk.Button(label="Refresh")
        refresh_button.set_hexpand(True)

        controls.append(refresh_button)

        box.append(controls)

        # ─────────────────────────────────────────────
        # Wi-Fi networks
        # ─────────────────────────────────────────────

        networks_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )
        networks_card.add_css_class("card")

        networks_title = Gtk.Label(label="Wi-Fi Networks")
        networks_title.set_halign(Gtk.Align.START)
        networks_title.set_markup("<b>Wi-Fi Networks</b>")

        networks_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8
        )

        networks_card.append(networks_title)
        networks_card.append(networks_box)

        box.append(networks_card)

        # ─────────────────────────────────────────────
        # Network devices
        # ─────────────────────────────────────────────

        devices_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )
        devices_card.add_css_class("card")

        devices_title = Gtk.Label(label="Network Devices")
        devices_title.set_halign(Gtk.Align.START)
        devices_title.set_markup("<b>Network Devices</b>")

        devices_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8
        )

        devices_card.append(devices_title)
        devices_card.append(devices_box)

        box.append(devices_card)

        # ─────────────────────────────────────────────
        # Helpers
        # ─────────────────────────────────────────────

        def clear_box(container):
            child = container.get_first_child()

            while child:
                next_child = child.get_next_sibling()
                container.remove(child)
                child = next_child

        def show_message(message):
            dialog = Gtk.AlertDialog()
            dialog.set_message(message)

            window = self.get_active_window()

            if window:
                dialog.show(window)

        def network_name(network):
            return (
                network.get("ssid")
                or network.get("name")
                or "Hidden Network"
            )

        # ─────────────────────────────────────────────
        # Connect dialog
        # ─────────────────────────────────────────────

        def connect_to_network(network):
            ssid = network_name(network)

            # NetworkManager may report security through
            # security / flags / authentication fields.
            security = str(
                network.get("security", "")
                or network.get("flags", "")
                or ""
            ).strip()

            protected = bool(security)

            if not protected:
                result = system.wifi_connect(
                    ssid,
                    None
                )

                if not result.get("success", False):
                    show_message(
                        "Could not connect to "
                        + ssid
                        + ".\n\n"
                        + result.get(
                            "error",
                            "Unknown error"
                        )
                    )
                    return

                refresh()
                return

            dialog = Gtk.Dialog()
            dialog.set_title("Connect to Wi-Fi")
            dialog.set_modal(True)

            window = self.get_active_window()

            if window:
                dialog.set_transient_for(window)

            content = dialog.get_content_area()
            content.set_spacing(12)
            content.set_margin_top(20)
            content.set_margin_bottom(20)
            content.set_margin_start(20)
            content.set_margin_end(20)

            title = Gtk.Label(label=ssid)
            title.set_markup(
                "<b>Connect to "
                + ssid
                + "</b>"
            )
            title.set_halign(Gtk.Align.START)

            password = Gtk.PasswordEntry()
            password.set_placeholder_text("Wi-Fi password")
            password.set_hexpand(True)

            content.append(title)
            content.append(password)

            cancel = dialog.add_button(
                "Cancel",
                Gtk.ResponseType.CANCEL
            )

            connect = dialog.add_button(
                "Connect",
                Gtk.ResponseType.OK
            )

            dialog.connect(
                "response",
                lambda d, response: connect_response(
                    d,
                    response,
                    ssid,
                    password
                )
            )

            dialog.present()

        def connect_response(
            dialog,
            response,
            ssid,
            password
        ):
            if response != Gtk.ResponseType.OK:
                dialog.destroy()
                return

            result = system.wifi_connect(
                ssid,
                password.get_text()
            )

            dialog.destroy()

            if not result.get("success", False):
                show_message(
                    "Could not connect to "
                    + ssid
                    + ".\n\n"
                    + result.get(
                        "error",
                        "Unknown error"
                    )
                )
                return

            refresh()

        # ─────────────────────────────────────────────
        # Populate Wi-Fi networks
        # ─────────────────────────────────────────────

        def populate_networks(networks):
            clear_box(networks_box)

            if not networks:
                label = Gtk.Label(
                    label="No Wi-Fi networks found."
                )
                label.set_halign(Gtk.Align.START)
                label.add_css_class("dim-label")
                networks_box.append(label)
                return

            for network in networks:
                row = Gtk.Box(
                    orientation=Gtk.Orientation.HORIZONTAL,
                    spacing=10
                )

                info = Gtk.Box(
                    orientation=Gtk.Orientation.VERTICAL,
                    spacing=2
                )
                info.set_hexpand(True)

                ssid = network_name(network)

                name = Gtk.Label(label=ssid)
                name.set_halign(Gtk.Align.START)

                details = []

                signal = network.get("signal")

                if signal is not None:
                    details.append(
                        "Signal: " + str(signal) + "%"
                    )

                security = (
                    network.get("security")
                    or network.get("flags")
                    or ""
                )

                if security:
                    details.append("Secured")
                else:
                    details.append("Open")

                detail_label = Gtk.Label(
                    label=" • ".join(details)
                )
                detail_label.set_halign(Gtk.Align.START)
                detail_label.add_css_class("dim-label")

                info.append(name)
                info.append(detail_label)

                connect_button = Gtk.Button(
                    label="Connect"
                )

                connect_button.connect(
                    "clicked",
                    lambda *_,
                    item=network:
                    connect_to_network(item)
                )

                row.append(info)
                row.append(connect_button)

                networks_box.append(row)

        # ─────────────────────────────────────────────
        # Populate network devices
        # ─────────────────────────────────────────────

        def populate_devices(devices):
            clear_box(devices_box)

            if not devices:
                label = Gtk.Label(
                    label="No network devices found."
                )
                label.set_halign(Gtk.Align.START)
                label.add_css_class("dim-label")
                devices_box.append(label)
                return

            for device in devices:
                row = Gtk.Box(
                    orientation=Gtk.Orientation.HORIZONTAL,
                    spacing=10
                )

                info = Gtk.Box(
                    orientation=Gtk.Orientation.VERTICAL,
                    spacing=2
                )
                info.set_hexpand(True)

                name = Gtk.Label(
                    label=device.get(
                        "name",
                        device.get(
                            "device",
                            "Unknown device"
                        )
                    )
                )
                name.set_halign(Gtk.Align.START)

                details = []

                device_type = device.get("type")

                if device_type:
                    details.append(str(device_type))

                state = device.get("state")

                if state:
                    details.append(str(state))

                detail_label = Gtk.Label(
                    label=" • ".join(details)
                )
                detail_label.set_halign(Gtk.Align.START)
                detail_label.add_css_class("dim-label")

                info.append(name)
                info.append(detail_label)

                disconnect_button = Gtk.Button(
                    label="Disconnect"
                )

                device_name_value = (
                    device.get("device")
                    or device.get("name")
                    or ""
                )

                disconnect_button.connect(
                    "clicked",
                    lambda *_,
                    name=device_name_value:
                    disconnect_device(name)
                )

                row.append(info)
                row.append(disconnect_button)

                devices_box.append(row)

        # ─────────────────────────────────────────────
        # Disconnect
        # ─────────────────────────────────────────────

        def disconnect_device(device):
            if not device:
                return

            result = system.network_disconnect(
                device
            )

            if not result.get("success", False):
                show_message(
                    "Could not disconnect "
                    + device
                    + ".\n\n"
                    + result.get(
                        "error",
                        "Unknown error"
                    )
                )
                return

            refresh()

        # ─────────────────────────────────────────────
        # Refresh
        # ─────────────────────────────────────────────

        def refresh():
            result = system.network_control_info()

            status = result.get(
                "status",
                {}
            )

            wifi = result.get(
                "wifi",
                {}
            )

            networks = result.get(
                "networks",
                {}
            )

            devices = result.get(
                "devices",
                {}
            )

            available = wifi.get(
                "available",
                False
            )

            enabled = wifi.get(
                "enabled",
                False
            )

            wifi_switch.set_active(enabled)

            if not available:
                wifi_status.set_text(
                    "NetworkManager unavailable"
                )

                wifi_switch.set_sensitive(False)

            else:
                wifi_switch.set_sensitive(True)

                if enabled:
                    state = wifi.get(
                        "state",
                        "enabled"
                    )
                    wifi_status.set_text(
                        "Wi-Fi "
                        + str(state)
                    )
                else:
                    wifi_status.set_text(
                        "Wi-Fi is off"
                    )

            populate_networks(
                networks.get(
                    "networks",
                    []
                )
            )

            populate_devices(
                devices.get(
                    "devices",
                    []
                )
            )

        # ─────────────────────────────────────────────
        # Wi-Fi switch
        # ─────────────────────────────────────────────

        def wifi_changed(_switch, state):
            result = system.wifi_set(state)

            if not result.get("success", False):
                wifi_switch.set_active(not state)

                show_message(
                    result.get(
                        "error",
                        "Could not change Wi-Fi state."
                    )
                )
                return

            if state:
                wifi_status.set_text(
                    "Wi-Fi is on"
                )
            else:
                wifi_status.set_text(
                    "Wi-Fi is off"
                )

            refresh()

        wifi_switch.connect(
            "state-set",
            wifi_changed
        )

        refresh_button.connect(
            "clicked",
            lambda *_: refresh()
        )

        refresh()

        return box

    def network_connect_dialog(self, ssid, callback):

        dialog = Gtk.Dialog(
            transient_for=self.get_active_window(),
            modal=True
        )

        dialog.set_title(
            f"Connect to {ssid}"
        )

        dialog.set_default_size(
            420,
            180
        )

        content = dialog.get_content_area()

        content.set_spacing(12)
        content.set_margin_top(20)
        content.set_margin_bottom(20)
        content.set_margin_start(20)
        content.set_margin_end(20)

        label = Gtk.Label(
            label=f"Password for {ssid}"
        )

        label.set_xalign(0)

        password = Gtk.PasswordEntry()

        password.set_show_peek_icon(True)

        password.set_hexpand(True)

        content.append(label)
        content.append(password)

        dialog.add_button(
            "Cancel",
            Gtk.ResponseType.CANCEL
        )

        dialog.add_button(
            "Connect",
            Gtk.ResponseType.OK
        )

        def response(dialog, response_id):

            if response_id == Gtk.ResponseType.OK:

                result = system.network_wifi_connect(
                    ssid,
                    password.get_text()
                )

                if not result.get(
                    "success",
                    False
                ):

                    error_dialog = Gtk.AlertDialog(
                        message=(
                            "Could not connect to "
                            f"{ssid}."
                        )
                    )

                    error_dialog.show(
                        self.get_active_window()
                    )

            dialog.destroy()

            callback()

        dialog.connect(
            "response",
            response
        )

        dialog.present()

    def audio_page(self):
        box = self.page_container()
        box.append(self.section("Audio"))

        # ─────────────────────────────────────────────
        # Output
        # ─────────────────────────────────────────────

        output_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12
        )
        output_card.add_css_class("card")

        output_title = Gtk.Label(label="Output")
        output_title.set_halign(Gtk.Align.START)
        output_title.set_markup("<b>Output Device</b>")

        output_status = Gtk.Label(
            label="Checking audio..."
        )
        output_status.set_halign(Gtk.Align.START)
        output_status.add_css_class("dim-label")

        output_list = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=6
        )

        output_card.append(output_title)
        output_card.append(output_status)
        output_card.append(output_list)

        box.append(output_card)

        # ─────────────────────────────────────────────
        # Volume
        # ─────────────────────────────────────────────

        volume_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12
        )
        volume_card.add_css_class("card")

        volume_title = Gtk.Label(label="Volume")
        volume_title.set_halign(Gtk.Align.START)
        volume_title.set_markup("<b>Volume</b>")

        volume_value = Gtk.Label(label="—")
        volume_value.set_halign(Gtk.Align.START)

        volume_scale = Gtk.Scale.new_with_range(
            Gtk.Orientation.HORIZONTAL,
            0,
            100,
            1
        )
        volume_scale.set_hexpand(True)
        volume_scale.set_draw_value(False)

        mute_button = Gtk.Button(
            label="Mute"
        )

        volume_card.append(volume_title)
        volume_card.append(volume_value)
        volume_card.append(volume_scale)
        volume_card.append(mute_button)

        box.append(volume_card)

        # ─────────────────────────────────────────────
        # Refresh
        # ─────────────────────────────────────────────

        refresh_button = Gtk.Button(
            label="Refresh"
        )
        refresh_button.set_hexpand(True)

        box.append(refresh_button)

        updating = False

        def show_error(message):
            dialog = Gtk.AlertDialog()
            dialog.set_message(message)

            window = self.get_active_window()

            if window:
                dialog.show(window)

        def refresh():
            nonlocal updating

            updating = True

            result = system.audio_info()

            if not result.get("available", False):
                output_status.set_text(
                    "PipeWire audio service unavailable"
                )

                volume_value.set_text("—")

                volume_scale.set_sensitive(False)
                mute_button.set_sensitive(False)

                while (child := output_list.get_first_child()) is not None:
                    output_list.remove(child)

                empty = Gtk.Label(
                    label="No audio devices detected."
                )
                empty.set_halign(Gtk.Align.START)
                empty.add_css_class("dim-label")

                output_list.append(empty)

                updating = False
                return

            volume_scale.set_sensitive(True)
            mute_button.set_sensitive(True)

            # Output devices
            while (child := output_list.get_first_child()) is not None:
                output_list.remove(child)

            outputs_data = result.get(
                "outputs",
                {}
            )

            outputs = outputs_data.get(
                "outputs",
                []
            )

            if outputs:
                for output in outputs:
                    label = Gtk.Label(
                        label=output.get(
                            "name",
                            "Unknown output"
                        )
                    )
                    label.set_halign(Gtk.Align.START)
                    output_list.append(label)

                output_status.set_text(
                    "Audio output devices detected"
                )

            else:
                output_status.set_text(
                    "No output devices detected"
                )

            # Volume
            volume_data = result.get(
                "volume",
                {}
            )

            current_volume = volume_data.get(
                "volume"
            )

            muted = volume_data.get(
                "muted",
                False
            )

            if current_volume is not None:
                volume_scale.set_value(
                    current_volume
                )

                volume_value.set_text(
                    f"{current_volume:.0f}%"
                )

            else:
                volume_value.set_text("—")

            mute_button.set_label(
                "Unmute" if muted else "Mute"
            )

            updating = False

        def change_volume(scale):
            if updating:
                return

            value = scale.get_value()

            volume_value.set_text(
                f"{value:.0f}%"
            )

            result = system.audio_set_volume(value)

            if not result.get("success", False):
                show_error(
                    result.get(
                        "error",
                        "Could not change volume."
                    )
                )
                refresh()

        def toggle_mute(_button):
            result = system.audio_toggle_mute()

            if not result.get("success", False):
                show_error(
                    result.get(
                        "error",
                        "Could not change mute state."
                    )
                )

            refresh()

        volume_scale.connect(
            "value-changed",
            change_volume
        )

        mute_button.connect(
            "clicked",
            toggle_mute
        )

        refresh_button.connect(
            "clicked",
            lambda *_: refresh()
        )

        refresh()

        return box

    def power_page(self):
        box = self.page_container()
        box.append(self.section("Power"))

        # ─────────────────────────────────────────────
        # Power Profile
        # ─────────────────────────────────────────────

        profile_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=14
        )
        profile_card.add_css_class("card")

        profile_title = Gtk.Label(label="Power Profile")
        profile_title.set_halign(Gtk.Align.START)
        profile_title.set_markup("<b>Power Profile</b>")

        profile_status = Gtk.Label(
            label="Checking power profile..."
        )
        profile_status.set_halign(Gtk.Align.START)
        profile_status.add_css_class("dim-label")

        profile_group = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8
        )

        performance = Gtk.CheckButton(label="Performance")
        balanced = Gtk.CheckButton(label="Balanced")
        power_saver = Gtk.CheckButton(label="Power Saver")

        performance.set_group(balanced)
        power_saver.set_group(balanced)

        profile_group.append(performance)
        profile_group.append(balanced)
        profile_group.append(power_saver)

        profile_card.append(profile_title)
        profile_card.append(profile_status)
        profile_card.append(profile_group)

        box.append(profile_card)

        # ─────────────────────────────────────────────
        # Battery
        # ─────────────────────────────────────────────

        battery_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )
        battery_card.add_css_class("card")

        battery_title = Gtk.Label(label="Battery")
        battery_title.set_halign(Gtk.Align.START)
        battery_title.set_markup("<b>Battery</b>")

        battery_status = Gtk.Label(
            label="Checking battery..."
        )
        battery_status.set_halign(Gtk.Align.START)

        battery_percentage = Gtk.Label(label="")
        battery_percentage.set_halign(Gtk.Align.START)

        battery_time = Gtk.Label(label="")
        battery_time.set_halign(Gtk.Align.START)
        battery_time.add_css_class("dim-label")

        battery_card.append(battery_title)
        battery_card.append(battery_status)
        battery_card.append(battery_percentage)
        battery_card.append(battery_time)

        box.append(battery_card)

        refresh_button = Gtk.Button(label="Refresh")
        refresh_button.set_hexpand(True)
        box.append(refresh_button)

        updating = False

        def show_error(message):
            dialog = Gtk.AlertDialog()
            dialog.set_message(message)

            window = self.get_active_window()

            if window:
                dialog.show(window)

        def refresh():
            nonlocal updating

            updating = True

            result = system.power_info()

            profile = result.get("profile", {})
            battery = result.get("battery", {})

            # Power profile
            if not profile.get("available", False):
                profile_status.set_text(
                    "Power management service unavailable"
                )

                performance.set_sensitive(False)
                balanced.set_sensitive(False)
                power_saver.set_sensitive(False)

            else:
                performance.set_sensitive(True)
                balanced.set_sensitive(True)
                power_saver.set_sensitive(True)

                current = profile.get("profile", "")

                if current == "performance":
                    performance.set_active(True)
                    profile_status.set_text(
                        "Performance mode active"
                    )

                elif current == "balanced":
                    balanced.set_active(True)
                    profile_status.set_text(
                        "Balanced mode active"
                    )

                elif current == "power-saver":
                    power_saver.set_active(True)
                    profile_status.set_text(
                        "Power Saver mode active"
                    )

                else:
                    profile_status.set_text(
                        "Unknown power profile"
                    )

            # Battery
            batteries = battery.get("batteries", [])

            if not battery.get("available", False):
                battery_status.set_text(
                    "Battery service unavailable"
                )
                battery_percentage.set_text("")
                battery_time.set_text("")

            elif not batteries:
                battery_status.set_text(
                    "No battery detected"
                )
                battery_percentage.set_text("")
                battery_time.set_text("")

            else:
                item = batteries[0]

                state = item.get("state", "unknown")
                percentage = item.get("percentage", "")
                time_empty = item.get("time to empty", "")
                time_full = item.get("time to full", "")

                battery_status.set_text(
                    "Status: " + state
                )

                battery_percentage.set_text(
                    "Charge: " + percentage
                )

                if state == "charging" and time_full:
                    battery_time.set_text(
                        "Time to full: " + time_full
                    )

                elif state == "discharging" and time_empty:
                    battery_time.set_text(
                        "Time remaining: " + time_empty
                    )

                else:
                    battery_time.set_text("")

            updating = False

        def set_profile(profile):
            if updating:
                return

            result = system.power_set_profile(profile)

            if not result.get("success", False):
                show_error(
                    result.get(
                        "error",
                        "Could not change power profile."
                    )
                )

            refresh()

        performance.connect(
            "toggled",
            lambda button: (
                set_profile("performance")
                if button.get_active()
                else None
            )
        )

        balanced.connect(
            "toggled",
            lambda button: (
                set_profile("balanced")
                if button.get_active()
                else None
            )
        )

        power_saver.connect(
            "toggled",
            lambda button: (
                set_profile("power-saver")
                if button.get_active()
                else None
            )
        )

        refresh_button.connect(
            "clicked",
            lambda *_: refresh()
        )

        refresh()

        return box

    def storage_page(self):

        box = self.page_container()

        box.append(
            self.section("Storage")
        )

        box.append(
            self.label(
                system.storage_info()
            )
        )

        return box

    def hardware_page(self):

        box = self.page_container()

        box.append(
            self.section("CPU & Memory")
        )

        cpu = system.cpu_info()
        mem = system.memory_info()

        box.append(
            self.label(
                f"CPU: {cpu['model']}"
            )
        )

        box.append(
            self.label(
                f"Cores: {cpu['cores']}"
            )
        )

        box.append(
            self.label(
                f"RAM: "
                f"{mem['used'] // (1024**2)} MB used / "
                f"{mem['total'] // (1024**2)} MB total"
            )
        )

        return box

    def gpu_page(self):

        box = self.page_container()

        box.append(
            self.section("GPU")
        )

        data = system.gpu_info()

        if data:

            for item in data:

                box.append(
                    self.label(item)
                )

        else:

            box.append(
                self.label(
                    "No GPU detected."
                )
            )

        return box

    def usb_page(self):

        box = self.page_container()

        box.append(
            self.section("USB Devices")
        )

        data = system.usb_info()

        if data:

            for item in data:

                box.append(
                    self.label(item)
                )

        else:

            box.append(
                self.label(
                    "No USB devices detected."
                )
            )

        return box

    def bluetooth_page(self):

        box = self.page_container()

        box.append(
            self.section("Bluetooth")
        )

        status_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL
        )

        status_card.set_spacing(10)
        status_card.add_css_class("card")

        title = Gtk.Label()

        title.set_markup(
            "<span size='large' weight='bold'>Bluetooth</span>"
        )

        title.set_xalign(0)

        status_card.append(title)

        power_row = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL
        )

        power_label = Gtk.Label(
            label="Bluetooth radio"
        )

        power_label.set_xalign(0)
        power_label.set_hexpand(True)

        power_switch = Gtk.Switch()

        power_switch.set_valign(
            Gtk.Align.CENTER
        )

        power_row.append(power_label)
        power_row.append(power_switch)

        status_card.append(power_row)

        status_label = Gtk.Label()

        status_label.set_xalign(0)

        status_card.append(status_label)

        box.append(status_card)


        # -------------------------------------------------
        # Paired devices
        # -------------------------------------------------

        devices_header = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL
        )

        paired_title = Gtk.Label()

        paired_title.set_markup(
            "<span size='large' weight='bold'>Paired Devices</span>"
        )

        paired_title.set_xalign(0)
        paired_title.set_hexpand(True)

        scan_button = Gtk.Button(
            label="Scan"
        )

        devices_header.append(paired_title)
        devices_header.append(scan_button)

        box.append(devices_header)


        devices_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL
        )

        devices_box.set_spacing(8)

        box.append(devices_box)


        def refresh_bluetooth(*args):

            child = devices_box.get_first_child()

            while child:

                next_child = child.get_next_sibling()

                devices_box.remove(child)

                child = next_child


            data = system.bluetooth_control_info()

            status = data.get(
                "status",
                {}
            )

            if not status.get(
                "available",
                False
            ):

                power_switch.set_sensitive(False)

                status_label.set_text(
                    "Bluetooth is unavailable in this environment."
                )

                devices_box.append(
                    self.label(
                        "Bluetooth hardware/service unavailable."
                    )
                )

                return


            power_switch.set_sensitive(True)

            power_switch.set_active(
                status.get(
                    "powered",
                    False
                )
            )

            status_label.set_text(
                "Bluetooth is available."
            )


            paired = data.get(
                "paired",
                {}
            )

            if not paired.get(
                "available",
                False
            ):

                devices_box.append(
                    self.label(
                        "Unable to read paired devices."
                    )
                )

                return


            devices = paired.get(
                "devices",
                []
            )

            if not devices:

                devices_box.append(
                    self.label(
                        "No paired Bluetooth devices."
                    )
                )

            else:

                for device in devices:

                    row = Gtk.Box(
                        orientation=Gtk.Orientation.HORIZONTAL
                    )

                    row.set_spacing(10)
                    row.add_css_class("card")

                    name = Gtk.Label(
                        label=device["name"]
                    )

                    name.set_xalign(0)
                    name.set_hexpand(True)

                    address = Gtk.Label(
                        label=device["address"]
                    )

                    address.set_xalign(0)

                    row.append(name)
                    row.append(address)

                    devices_box.append(row)


        def power_changed(switch, state):

            result = system.bluetooth_set_power(
                state
            )

            if not result.get(
                "success",
                False
            ):

                switch.set_active(
                    not state
                )

            refresh_bluetooth()


        power_switch.connect(
            "state-set",
            power_changed
        )

        scan_button.connect(
            "clicked",
            refresh_bluetooth
        )

        refresh_bluetooth()

        return box


    def camera_page(self):

        box = self.page_container()

        box.append(
            self.section("Cameras")
        )

        data = system.camera_info()

        if data:

            for item in data:

                box.append(
                    self.label(item)
                )

        else:

            box.append(
                self.label(
                    "No camera devices detected."
                )
            )

        return box

    def serial_page(self):

        box = self.page_container()

        box.append(
            self.section("Serial")
        )

        data = system.serial_info()

        if data:

            for item in data:

                box.append(
                    self.label(item)
                )

        else:

            box.append(
                self.label(
                    "No USB serial devices detected."
                )
            )

        return box

    def can_page(self):

        box = self.page_container()

        box.append(
            self.section("CAN")
        )

        data = system.can_info()

        if data:

            for item in data:

                box.append(
                    self.label(item)
                )

        else:

            box.append(
                self.label(
                    "No active CAN interfaces detected."
                )
            )

        return box

    def ros_page(self):

        box = self.page_container()

        box.append(
            self.section("ROS")
        )

        info = system.ros_info()

        if info["installed"]:

            box.append(
                self.label(
                    f"ROS detected: "
                    f"{info['distro']}"
                )
            )

        else:

            box.append(
                self.label(
                    "ROS is not installed "
                    "in this Slate build."
                )
            )

        return box

    def workspace_page(self):

        box = self.page_container()

        box.append(
            self.section(
                "Developer Workspace"
            )
        )

        info = system.workspace_info()

        box.append(
            self.label(
                f"Path: {info['path']}"
            )
        )

        box.append(
            self.label(
                "Workspace: "
                + (
                    "Available"
                    if info["exists"]
                    else "Not initialized"
                )
            )
        )

        box.append(
            self.label(
                "Source directory: "
                + (
                    "Available"
                    if info["src"]
                    else "Missing"
                )
            )
        )

        return box

    def development_page(self):

        box = self.page_container()

        box.append(
            self.section(
                "Development Environment"
            )
        )

        for name, version in system.developer_info().items():

            box.append(
                self.label(
                    f"{name}: {version}"
                )
            )

        return box

    def diagnostics_page(self):

        box = self.page_container()

        box.append(
            self.section(
                "Slate Diagnostics"
            )
        )

        checks = [

            ("Python", "python3"),

            ("Git", "git"),

            ("CMake", "cmake"),

            ("GDB", "gdb"),

            ("GCC", "gcc"),

            ("NetworkManager", "nmcli"),

            ("USB tools", "lsusb"),

            ("PCI tools", "lspci"),
        ]

        for name, command in checks:

            status = (
                "OK"
                if system.exists(command)
                else "MISSING"
            )

            box.append(
                self.label(
                    f"{name}: {status}"
                )
            )

        return box

    def about_page(self):

        box = self.page_container()

        box.append(
            self.section(
                "About Slate"
            )
        )

        logo_card = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL
        )

        logo_card.set_halign(Gtk.Align.CENTER)
        logo_card.set_margin_top(10)
        logo_card.set_margin_bottom(20)
        logo_card.add_css_class("about-logo-card")

        logo = Gtk.Image.new_from_file(
            "/usr/share/slate/branding/logo_slate_second_no_bg.png"
        )

        logo.set_pixel_size(180)
        logo.set_halign(Gtk.Align.CENTER)
        logo.set_margin_top(20)
        logo.set_margin_bottom(15)

        logo_card.append(logo)

        name = Gtk.Label(
            label="Slate"
        )

        name.set_markup(
            "<span size='xx-large' weight='bold'>Slate</span>"
        )

        name.set_halign(Gtk.Align.CENTER)
        name.set_margin_bottom(5)

        logo_card.append(name)

        tagline = Gtk.Label(
            label="A light, terminal-first system for programmers"
        )

        tagline.set_halign(Gtk.Align.CENTER)
        tagline.set_margin_bottom(20)

        logo_card.append(tagline)

        box.append(logo_card)

        box.append(
            self.label(
                "Slate is a -focused developer operating system "
                "built on Ubuntu LTS."
            )
        )

        box.append(
            self.label(
                "Architecture: terminal-first, hardware-first, "
                "ROS-ready and developer-oriented."
            )
        )

        box.append(
            self.label(
                "Version: Slate 0.1"
            )
        )

        box.append(
            self.label(
                "Base: Ubuntu 24.04 LTS"
            )
        )

        return box



if __name__ == "__main__":
    app = SlateSettings()
    app.run()
