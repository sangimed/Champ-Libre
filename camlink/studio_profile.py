"""Persist Studio preferences separately from system-managed Wi-Fi credentials."""

import importlib
import ipaddress
import json
import os
import sys
import tempfile

from .lan_discovery import PRIVATE_LANS
from .util import data_dir

# Keep the vault identifier so existing installs can continue to read saved Wi-Fi passwords.
SERVICE = "OsmoCam Studio Wi-Fi"
FIELDS = ("mode", "network", "address", "interface", "camera_ip", "ssid",
          "rtmp_address", "resolution", "bitrate", "virtual_camera", "password_saved", "remember_password")


def preferences(data):
    if not isinstance(data, dict) or not isinstance(data.get("address", ""), str):
        return {}
    return {key: data[key] for key in FIELDS if key in data and isinstance(data[key], (str, int, bool))}


def system_vault():
    module, name = {
        "win32": ("Windows", "WinVaultKeyring"),
        "darwin": ("macOS", "Keyring"),
    }.get(sys.platform, ("SecretService", "Keyring"))
    return getattr(importlib.import_module(f"keyring.backends.{module}"), name)()


def profile_address(data):
    address = data.get("address", "")
    if not isinstance(address, str) or len(address) > 160 or any(ord(char) < 32 for char in address):
        raise ValueError("Invalid camera selection.")
    return address.strip()


def editable_settings(data, address, profiles):
    settings = {"address": address}
    for key in ("mode", "network", "interface", "camera_ip", "ssid", "rtmp_address", "resolution"):
        value = data.get(key, "")
        if not isinstance(value, str) or len(value) > 160 or any(ord(char) < 32 for char in value):
            raise ValueError(f"Invalid value for {key}.")
        settings[key] = value if key == "ssid" else value.strip()
    if settings["mode"] not in {"liveview", "rtmp"} or settings["network"] not in {"lan", "direct"}:
        raise ValueError("Choose a valid stream mode and network.")
    if settings["mode"] == "rtmp" and settings["network"] != "lan":
        raise ValueError("RTMP requires Local network mode.")
    if len(settings["ssid"].encode("utf-8")) > 32:
        raise ValueError("Wi-Fi names allow up to 32 bytes.")
    for key, label in (("camera_ip", "the camera"), ("rtmp_address", "this PC")):
        if not settings[key]:
            continue
        try:
            address_value = ipaddress.IPv4Address(settings[key])
            if not any(address_value in network for network in PRIVATE_LANS):
                raise ValueError
        except ValueError:
            raise ValueError(f"Enter a valid private IPv4 address for {label}.") from None
    settings["bitrate"] = data.get("bitrate", 6000)
    if (settings["resolution"] not in {"480p", "720p", "1080p"}
            or type(settings["bitrate"]) is not int or not 1 <= settings["bitrate"] <= 65535):
        raise ValueError("Choose a valid RTMP format and a bitrate between 1 and 65,535 kbps.")
    for key in ("virtual_camera", "remember_password"):
        settings[key] = data.get(key, True)
        if type(settings[key]) is not bool:
            raise ValueError(f"Invalid value for {key}.")
    ssid = settings["ssid"]
    settings["password_saved"] = bool(ssid) and any(
        item.get("ssid") == ssid and item.get("password_saved") for item in profiles.values()
    )
    return settings


class StudioProfile:
    def __init__(self, path=None):
        self.path = path or data_dir() / "studio.json"

    def load(self):
        return self.load_all()[0]

    def load_all(self):
        """Return the last selection and all profiles, including the default camera under ''."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}, {}
        selected = preferences(data)
        others = data.get("profiles") if isinstance(data, dict) else None
        profiles = {}
        if isinstance(others, dict):
            for address, item in others.items():
                settings = preferences(item)
                if settings and settings.get("address", "") == address:
                    profiles[address] = settings
        if selected:
            profiles[selected.get("address", "")] = selected
        return selected, profiles

    def save(self, data, profiles=None):
        # Keep the active profile at the top level so older releases can still read it.
        settings = preferences(data)
        if profiles is None:
            profiles = self.load_all()[1]
        others = {address: preferences(item) for address, item in profiles.items()
                  if not settings or address != settings.get("address", "")}
        if others:
            settings["profiles"] = others
        self.path.parent.mkdir(parents=True, exist_ok=True)
        name = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", delete=False,
                                             dir=self.path.parent, prefix=".studio-") as file:
                name = file.name
                json.dump(settings, file, ensure_ascii=False, indent=2)
            os.replace(name, self.path)
        finally:
            if name:
                try:
                    os.unlink(name)
                except FileNotFoundError:
                    pass

    def manage(self, action, data, selected, profiles):
        """Change saved settings without running a session or touching the system vault."""
        address = profile_address(data)
        updated = dict(profiles)
        if action == "save-profile":
            selected = editable_settings(data, address, profiles)
            updated[address] = selected
        elif action == "delete-profile":
            updated.pop(address, None)
            if selected and selected.get("address", "") == address:
                selected = updated.get("") or next(iter(updated.values()), {})
        else:
            raise ValueError("Unknown profile action.")
        try:
            self.save(selected, updated)
        except OSError:
            raise RuntimeError("Could not save Studio profiles on this computer.") from None
        return selected, updated

    def password(self, ssid):
        return system_vault().get_password(SERVICE, ssid)

    def store_password(self, ssid, password):
        vault = system_vault()
        if password is not None:
            vault.set_password(SERVICE, ssid, password)
        elif vault.get_password(SERVICE, ssid) is not None:
            vault.delete_password(SERVICE, ssid)
