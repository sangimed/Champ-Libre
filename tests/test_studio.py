import asyncio
import http.client
import ipaddress
import json
import os
import threading
import unittest
from contextlib import closing
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import av

import champs_libre
from camlink.lan_discovery import matching_ip
from camlink.studio_server import Studio, handler_for
from camlink.studio_profile import StudioProfile


class StudioTests(unittest.IsolatedAsyncioTestCase):
    def studio_with_saved_password(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        profile = StudioProfile(Path(folder.name) / "studio.json")
        profile.save({"ssid": "Studio", "password_saved": True, "remember_password": True})
        app = SimpleNamespace(build_parser=champs_libre.build_parser, finish_thread_call=champs_libre.finish_thread_call,
                              run=AsyncMock())
        studio = Studio(app, profile)
        self.addCleanup(studio.close)
        return studio

    async def test_reuse_saved_password_ignores_environment(self):
        studio = self.studio_with_saved_password()
        with patch.dict(os.environ, {"CHAMPS_LIBRE_WIFI_PASSWORD": "from-env"}), \
                patch("camlink.studio_profile.system_vault") as vault:
            vault.return_value.get_password.return_value = "from-vault"
            studio.command("start", {"network": "lan", "ssid": "Studio", "remember_password": True})
            await studio.task
            self.assertEqual(studio.app.run.await_args.args[0].password, "from-vault")
            vault.return_value.set_password.assert_not_called()

    async def test_failed_password_removal_preserves_saved_state(self):
        studio = self.studio_with_saved_password()
        with patch("camlink.studio_profile.system_vault") as vault:
            vault.return_value.delete_password.side_effect = RuntimeError("locked")
            studio.command("start", {"network": "lan", "ssid": "Studio", "password": "manual",
                                     "remember_password": False})
            with self.assertRaisesRegex(RuntimeError, "Could not remove"):
                await studio.task
            self.assertTrue(studio.profile.load()["password_saved"])
            self.assertTrue(studio.state()["settings"]["password_saved"])
            self.assertIn("Could not remove", studio.state()["message"])
            studio.app.run.assert_not_awaited()

    async def test_environment_password_is_session_only_for_another_network(self):
        studio = self.studio_with_saved_password()
        with patch.dict(os.environ, {"CHAMPS_LIBRE_WIFI_PASSWORD": "from-env"}), \
                patch("camlink.studio_profile.system_vault") as vault:
            studio.command("start", {"network": "lan", "ssid": "Other", "remember_password": True})
            await studio.task
            self.assertEqual(studio.app.run.await_args.args[0].password, "from-env")
            self.assertFalse(studio.profile.load()["password_saved"])
            vault.assert_not_called()

    def test_profile_only_persists_preferences(self):
        with TemporaryDirectory() as folder:
            profile = StudioProfile(Path(folder) / "studio.json")
            profile.save({"ssid": "Camera Studio", "password": "do-not-store", "password_saved": True})
            self.assertEqual(profile.load(), {"ssid": "Camera Studio", "password_saved": True})
            self.assertNotIn("do-not-store", profile.path.read_text(encoding="utf-8"))

    async def test_report_does_not_share_free_form_diagnostics(self):
        studio = self.studio_with_saved_password()
        studio.app.run.side_effect = TimeoutError("Cannot reach 192.168.1.50 on Private-network")
        studio.checks = {"bluetooth": {"status": "warning", "message": "Private device name"}}
        studio.command("start", {"network": "lan", "ssid": "Private-network", "password": "Secret-pass"})
        with patch("camlink.studio_profile.system_vault"):
            with self.assertRaises(TimeoutError):
                await studio.task
        studio.report("unexpected-camera-string", 25, 4, interface="Private-interface")
        report = studio.diagnostic_report()["report"]
        self.assertIn("Video session timed out.", report)
        self.assertIn("Bluetooth: warning", report)
        for value in ("192.168.1.50", "Private-", "Secret-pass", "unexpected-camera-string"):
            self.assertNotIn(value, report)

    async def test_preflight_checks_only_selected_requirements(self):
        studio = self.studio_with_saved_password()
        studio.direct_available = False
        studio.checks = {"bluetooth": {"status": "ok", "message": "Bluetooth detected."},
                         "wifi": {"status": "warning", "message": "Wi-Fi unavailable."},
                         "virtual_camera": {"status": "warning", "message": "Enable the virtual camera."}}
        lan = {"network": "lan", "virtual_camera": False}
        self.assertEqual(studio.preflight(lan)["checks"][0]["status"], "ok")
        self.assertEqual(studio.preflight(dict(lan, virtual_camera=True))["checks"],
                         [{"status": "warning", "message": "Enable the virtual camera."}])
        self.assertEqual(studio.preflight({"virtual_camera": False})["checks"][0]["status"], "error")
        with patch("camlink.studio_server.shutil.which", return_value=None):
            rtmp = dict(lan, mode="rtmp", ssid="Studio", rtmp_address="192.168.1.2")
            self.assertIn("FFmpeg", studio.preflight(rtmp)["checks"][0]["message"])
        studio.app.run.assert_not_awaited()

    async def test_legacy_camera_profile_survives_switch_and_restart(self):
        studio = self.studio_with_saved_password()
        profile = studio.profile
        profile.path.write_text(json.dumps({"address": "A", "ssid": "First", "password": "discard",
                                            "resolution": "480p", "camera_ip": "192.168.1.4"}), encoding="utf-8")
        restored = Studio(studio.app, profile)
        self.addCleanup(restored.close)
        restored.command("start", {"address": "B", "virtual_camera": False})
        await restored.task
        self.assertEqual(restored.state()["settings"]["ssid"], "")
        self.assertNotIn("discard", profile.path.read_text(encoding="utf-8"))
        reopened = Studio(studio.app, profile)
        self.addCleanup(reopened.close)
        state = reopened.state()
        self.assertEqual(state["settings"]["address"], "B")
        self.assertFalse(state["profiles"]["B"]["virtual_camera"])
        self.assertEqual(state["profiles"]["A"]["camera_ip"], "192.168.1.4")
        self.assertTrue({"A", "B"} <= {camera["address"] for camera in state["cameras"]})
        reopened.command("start", {"address": "A"})
        await reopened.task
        self.assertEqual(profile.load()["resolution"], "480p")
        self.assertEqual(profile.load()["ssid"], "First")

    async def test_vault_removal_updates_every_profile_on_same_network(self):
        studio = self.studio_with_saved_password()
        with patch("camlink.studio_profile.system_vault") as vault:
            vault.return_value.get_password.return_value = "saved"
            studio.command("start", {"address": "A", "network": "lan", "ssid": "Studio",
                                     "remember_password": False, "password": "manual"})
            await studio.task
            vault.return_value.delete_password.assert_called_once()
            self.assertFalse(studio.state()["profiles"][""]["password_saved"])
            reopened = Studio(studio.app, studio.profile)
            self.addCleanup(reopened.close)
            self.assertFalse(reopened.state()["profiles"][""]["password_saved"])

    def test_action4_neighbor_match_requires_same_lan_and_unique_identity(self):
        lan = ipaddress.IPv4Network("192.168.1.0/24")
        address = "8C:58:23:DC:48:57"
        neighbor = {"IPAddress": "192.168.1.115", "LinkLayerAddress": "8C-58-23-DC-48-56", "State": "Reachable"}
        self.assertEqual(matching_ip([neighbor], address, 0x14, lan, True), "192.168.1.115")
        self.assertIsNone(matching_ip([neighbor], address, None, lan, True))
        self.assertIsNone(matching_ip([neighbor, dict(neighbor, IPAddress="192.168.1.40")], address, 0x14, lan, True))
        self.assertIsNone(matching_ip([dict(neighbor, IPAddress="192.168.2.115")], address, 0x14, lan, True))

    async def test_http_session_lifecycle_and_preview(self):
        release_cleanup = asyncio.Event()
        preview_ready = asyncio.Event()

        async def run(args, studio):
            outputs = champs_libre.Outputs(not args.no_vcam, args.fps)
            studio.outputs = outputs
            outputs.on_frame(av.VideoFrame(160, 90, "yuv420p"))
            studio.report("hevc", 25, 4, decode_errors=2, latency_ms=12.5)
            preview_ready.set()
            try:
                await asyncio.Future()
            finally:
                await release_cleanup.wait()
                outputs.close()

        profile_dir = TemporaryDirectory()
        self.addCleanup(profile_dir.cleanup)
        profile = StudioProfile(Path(profile_dir.name) / "studio.json")
        studio = Studio(SimpleNamespace(build_parser=champs_libre.build_parser, run=run), profile)
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(studio))
        worker = threading.Thread(target=server.serve_forever)
        worker.start()

        def request(path, data=None, headers=None, raw=False):
            with closing(http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)) as connection:
                if data is None:
                    connection.request("GET", path, headers=headers or {})
                else:
                    connection.request("POST", path, json.dumps(data), headers or {})
                response = connection.getresponse()
                if raw:
                    return response.status, response.read(64)
                return response.status, json.loads(response.read())

        async def call(*args, **kwargs):
            return await asyncio.to_thread(request, *args, **kwargs)

        headers = {"Content-Type": "application/json", "X-Champs-Libre": "studio"}
        try:
            self.assertEqual((await call("/api/start", {}))[0], 403)
            self.assertEqual((await call("/api/check", {}))[0], 403)
            self.assertEqual((await call("/api/preflight", {}))[0], 403)
            checks = {"bluetooth": {"status": "ok", "message": "Adapter detected."}}
            with patch("camlink.studio_server.check_system", return_value=checks):
                self.assertEqual((await call("/api/check", {}, headers))[0], 202)
                await asyncio.wait_for(studio.check_task, timeout=3)
            _, state = await call("/api/state")
            self.assertEqual(state["checks"], checks)
            self.assertFalse(state["checking"])
            self.assertEqual(state["phase"], "idle")
            self.assertEqual((await call("/api/state", headers={"Host": "example.org"}))[0], 403)
            status, preflight = await call("/api/preflight", {"network": "lan", "virtual_camera": False}, headers)
            self.assertEqual(status, 200)
            self.assertEqual(preflight["checks"][0]["status"], "ok")
            status, preflight = await call("/api/preflight", {"network": "lan", "camera_ip": "bad"}, headers)
            self.assertEqual(status, 200)
            self.assertEqual(preflight["checks"][0]["status"], "error")
            self.assertIsNone(studio.task)
            self.assertEqual((await call("/api/start", {"network": "lan", "camera_ip": "bad"}, headers))[0], 400)
            self.assertEqual((await call("/api/start", {"virtual_camera": False}, headers))[0], 202)
            await asyncio.wait_for(preview_ready.wait(), timeout=3)
            _, state = await call("/api/state")
            self.assertEqual(state["phase"], "live")
            self.assertEqual(state["telemetry"]["width"], 160)
            self.assertEqual(state["telemetry"]["latency_ms"], 12.5)
            self.assertEqual(state["telemetry"]["decode_errors"], 2)
            self.assertEqual(state["virtual_camera"], "disabled")
            self.assertFalse(state["stream_interrupted"])
            status, report = await call("/api/diagnostic-report")
            self.assertEqual(status, 200)
            self.assertIn("Decode errors: 2", report["report"])
            status, first_chunk = await call("/preview.mjpg", raw=True)
            self.assertEqual(status, 200)
            self.assertTrue(first_chunk.startswith(b"--frame\r\nContent-Type: image/jpeg\r\n"))
            studio.outputs.last_image -= 4
            _, state = await call("/api/state")
            self.assertTrue(state["stream_interrupted"])
            self.assertFalse(state["preview"])
            self.assertEqual((await call("/api/stop", {}, headers))[0], 202)
            self.assertEqual((await call("/api/state"))[1]["phase"], "stopping")
            self.assertEqual((await call("/api/start", {}, headers))[0], 409)
            release_cleanup.set()
            with self.assertRaises(asyncio.CancelledError):
                await studio.task
            self.assertEqual((await call("/api/state"))[1]["phase"], "idle")
            self.assertIn("Decode errors: 2", (await call("/api/diagnostic-report"))[1]["report"])
            self.assertEqual((await call("/api/quit", {}, headers))[0], 202)
            await asyncio.wait_for(studio.close_requested.wait(), timeout=1)
        finally:
            release_cleanup.set()
            await studio.shutdown_session()
            studio.close()
            await asyncio.to_thread(server.shutdown)
            server.server_close()
            worker.join()
