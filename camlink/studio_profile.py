"""Persist Studio preferences separately from system-managed Wi-Fi credentials."""

import importlib
import json
import os
import sys
import tempfile

from .util import data_dir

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
                  if address != settings.get("address", "")}
        if others:
            settings["profiles"] = others
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", delete=False,
                                         dir=self.path.parent, prefix=".studio-") as file:
            name = file.name
            json.dump(settings, file, ensure_ascii=False, indent=2)
        try:
            os.replace(name, self.path)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def password(self, ssid):
        return system_vault().get_password(SERVICE, ssid)

    def store_password(self, ssid, password):
        vault = system_vault()
        if password is not None:
            vault.set_password(SERVICE, ssid, password)
        elif vault.get_password(SERVICE, ssid) is not None:
            vault.delete_password(SERVICE, ssid)
