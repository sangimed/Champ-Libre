"""Verify Studio telemetry using a simulated RTMP stream."""

import unittest
from unittest.mock import AsyncMock, Mock, patch

import champs_libre


class RtmpMetricsTests(unittest.IsolatedAsyncioTestCase):
    async def test_report_only_includes_measurable_quality_counters(self):
        args = champs_libre.build_parser().parse_args([
            "--no-vcam", "--preview-port", "0", "--seconds", "3", "--report", "2",
            "--address", "AA", "--ssid", "router", "--rtmp-address", "192.168.1.2",
        ])
        args.password = "test"
        monitor = Mock()
        with patch("champs_libre.time") as clock, patch("champs_libre.asyncio.sleep", new_callable=AsyncMock), \
                patch("champs_libre.CameraRegistry"), patch("champs_libre.ble.BleLink") as ble, \
                patch("champs_libre.rtmp.StreamControl") as control, patch("champs_libre.rtmp.Receiver") as receiver:
            clock.monotonic.side_effect = [100, 100, 102, 103]
            link = ble.return_value
            link.advert = {"model_id": 0x14}
            link.connect, link.close = AsyncMock(), AsyncMock()
            link.disconnected.is_set.return_value = False
            control.return_value.start, control.return_value.stop = AsyncMock(), AsyncMock()
            control.return_value.join_attempted = False
            stream = receiver.return_value
            stream.process.poll.return_value = None
            stream.done.is_set.return_value = False
            stream.last_frame, stream.codec_name = 102, "h264"
            stream.frames, stream.bytes, stream.errors = 60, 1_000_000, 3
            stream.timed_packets = 0
            await champs_libre.run_rtmp(args, monitor)
            monitor.report.assert_called_once_with("h264", 30, 4, decode_errors=3, reconnects=0)
