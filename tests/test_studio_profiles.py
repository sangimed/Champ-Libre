import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from camlink.studio_profile import StudioProfile


class StudioProfileTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.profile = StudioProfile(Path(directory.name) / "studio.json")

    def test_edit_settings_without_touching_shared_vault(self):
        previous = {"address": "A", "ssid": "Camera Wi-Fi", "password_saved": True}
        profiles = {"A": previous, "B": {"address": "B", "resolution": "480p"}}
        self.profile.save(previous, profiles)
        data = {
            "address": "B", "mode": "rtmp", "network": "lan", "ssid": previous["ssid"],
            "resolution": "720p", "bitrate": 4000, "password": "do-not-store",
            "virtual_camera": False,
        }
        with patch("camlink.studio_profile.system_vault") as vault:
            selected, updated = self.profile.manage("save-profile", data, previous, profiles)
            vault.assert_not_called()
        self.assertTrue(selected["password_saved"])
        self.assertFalse(selected["virtual_camera"])
        self.assertEqual(updated["A"], previous)
        self.assertEqual(self.profile.load_all(), (selected, updated))
        self.assertNotIn("do-not-store", self.profile.path.read_text(encoding="utf-8"))

    def test_delete_selected_profile_and_default_profile(self):
        selected = {"address": "A", "virtual_camera": False}
        default = {"address": "", "virtual_camera": True}
        profiles = {"A": selected, "": default}
        self.profile.save(selected, profiles)
        selected, profiles = self.profile.manage("delete-profile", {"address": "A"}, selected, profiles)
        self.assertEqual(self.profile.load_all(), (default, {"": default}))
        self.profile.manage("delete-profile", {"address": ""}, selected, profiles)
        self.assertEqual(self.profile.load_all(), ({}, {}))

    def test_invalid_edit_preserves_saved_data(self):
        selected = {"address": "A", "virtual_camera": False}
        self.profile.save(selected)
        with self.assertRaisesRegex(ValueError, "valid private IPv4"):
            self.profile.manage("save-profile", {
                "address": "A", "mode": "liveview", "network": "lan",
                "camera_ip": "8.8.8.8", "resolution": "1080p",
            }, selected, {"A": selected})
        self.assertEqual(self.profile.load_all(), (selected, {"A": selected}))
