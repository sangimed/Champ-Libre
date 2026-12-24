"""Passive Studio diagnostics with simulated OS responses."""

import subprocess
import unittest
from unittest.mock import patch

from camlink.diagnostics import check_system


class DiagnosticTests(unittest.TestCase):
    @patch("camlink.diagnostics.sys.platform", "linux")
    def test_linux_missing_dependencies(self):
        with patch("camlink.diagnostics.Path") as path, patch("shutil.which", return_value=None), \
                patch("subprocess.run", side_effect=FileNotFoundError("nmcli")) as run:
            path.return_value.glob.return_value = []
            path.return_value.is_dir.return_value = False
            results = check_system()
        self.assertEqual({key: value["status"] for key, value in results.items()}, {
            "bluetooth": "warning", "wifi": "unknown", "ffmpeg": "warning", "virtual_camera": "warning",
        })
        self.assertEqual(run.call_args.args[0][-2:], ("device", "status"))
        self.assertLessEqual(run.call_args.kwargs["timeout"], 3)

    @patch("camlink.diagnostics.sys.platform", "darwin")
    def test_timeout_does_not_hide_other_results(self):
        ports = subprocess.CompletedProcess([], 0, stdout="Hardware Port: Wi-Fi")
        with patch("camlink.diagnostics.Path") as path, patch("shutil.which", return_value="/bin/ffmpeg"), \
                patch("subprocess.run", side_effect=[subprocess.TimeoutExpired("system_profiler", 3), ports]):
            path.return_value.is_dir.return_value = False
            results = check_system()
        self.assertEqual(results["bluetooth"]["status"], "unknown")
        self.assertEqual(results["wifi"]["status"], "ok")
        self.assertEqual(results["ffmpeg"]["status"], "ok")
        self.assertEqual(results["virtual_camera"]["status"], "unknown")

    @patch("camlink.diagnostics.sys.platform", "win32")
    def test_windows_service_errors_are_not_exposed(self):
        with patch("camlink.diagnostics._bluetooth", return_value=True), \
                patch("camlink.diagnostics.wifi.adapter_name", side_effect=RuntimeError("private details")), \
                patch("camlink.diagnostics._virtual_camera", return_value=False), patch("shutil.which", return_value=None):
            results = check_system()
        self.assertEqual(results["wifi"]["status"], "warning")
        self.assertNotIn("private details", str(results))
        self.assertEqual(results["virtual_camera"]["status"], "warning")
        self.assertEqual(results["bluetooth"]["status"], "ok")
