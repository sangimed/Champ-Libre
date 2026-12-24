"""Passive Studio startup checks. Never open the camera or change a radio setting."""

import ctypes
import json
import shutil
import subprocess
import sys
from pathlib import Path

from . import wifi


def _read(*command):
    return subprocess.run(command, capture_output=True, timeout=3, check=True,
                          text=True, errors="replace").stdout


def _bluetooth():
    if sys.platform == "win32":
        api = ctypes.WinDLL("bthprops.cpl", use_last_error=True)
        api.BluetoothFindFirstRadio.restype = ctypes.c_void_p
        # BLUETOOTH_FIND_RADIO_PARAMS contains only the size of the structure.
        size = ctypes.c_uint32(4)
        radio = ctypes.c_void_p()
        search = api.BluetoothFindFirstRadio(ctypes.byref(size), ctypes.byref(radio))
        if not search:
            if ctypes.get_last_error() != 259:  # ERROR_NO_MORE_ITEMS
                raise ctypes.WinError(ctypes.get_last_error())
            return False
        ctypes.windll.kernel32.CloseHandle(radio)
        api.BluetoothFindRadioClose(ctypes.c_void_p(search))
        return True
    if sys.platform == "darwin":
        data = json.loads(_read("/usr/sbin/system_profiler", "-json", "SPBluetoothDataType"))
        for item in data.get("SPBluetoothDataType", []):
            state = item.get("controller_properties", {}).get("controller_state")
            if state in ("attrib_on", "attrib_off"):
                return state == "attrib_on"
        return None
    return any(Path("/sys/class/bluetooth").glob("hci[0-9]*"))


def _wifi():
    if sys.platform == "win32":
        try:
            return bool(wifi.adapter_name())
        except RuntimeError:  # WLAN service unavailable, as on Ethernet-only PCs
            return False
    if sys.platform == "darwin":
        ports = _read("/usr/sbin/networksetup", "-listallhardwareports")
        return "Wi-Fi" in ports or "AirPort" in ports
    return "wifi" in _read("nmcli", "-t", "-f", "TYPE", "device", "status").splitlines()


def _virtual_camera():
    if sys.platform == "win32":
        import winreg

        # DirectShow video capture devices registered for this process.
        key = r"CLSID\{860BB310-5D01-11D0-BD3B-00A0C911CE86}\Instance"
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, key) as devices:
            for index in range(winreg.QueryInfoKey(devices)[0]):
                with winreg.OpenKey(devices, winreg.EnumKey(devices, index)) as device:
                    try:
                        if winreg.QueryValueEx(device, "FriendlyName")[0] == "OBS Virtual Camera":
                            return True
                    except FileNotFoundError:
                        continue
        return False
    if sys.platform == "darwin":
        return True if Path("/Applications/OBS.app").is_dir() else None
    return Path("/sys/module/v4l2loopback").is_dir()


def _check(probe, found, missing, unknown):
    try:
        result = probe()
    except (OSError, RuntimeError, subprocess.SubprocessError, json.JSONDecodeError):
        result = None
    if result is None:
        return {"status": "unknown", "message": unknown}
    if result:
        return {"status": "ok", "message": found}
    return {"status": "warning", "message": missing}


def check_system():
    """Return local evidence only. A successful check doesn't guarantee a working stream."""
    linux = sys.platform.startswith("linux")
    return {
        "bluetooth": _check(_bluetooth, "Bluetooth adapter detected.",
                            "No active adapter found. Enable Bluetooth.",
                            "Check Bluetooth settings, then scan for the camera."),
        "wifi": _check(_wifi, "Wi-Fi adapter detected.",
                       "Wi-Fi unavailable. Use LAN or enable Wi-Fi.",
                       "Check NetworkManager or join manually." if linux else "Check Wi-Fi settings or use LAN."),
        "ffmpeg": _check(lambda: shutil.which("ffmpeg") is not None, "FFmpeg found on PATH.",
                         "Install FFmpeg for RTMP.", "Check that FFmpeg is on PATH."),
        "virtual_camera": _check(
            _virtual_camera,
            "v4l2loopback loaded." if linux else
            "OBS detected. Allow its camera extension." if sys.platform == "darwin" else "OBS Virtual Camera registered.",
            "Load v4l2loopback for webcam output." if linux else "Install OBS Studio for webcam output.",
            "Check v4l2loopback." if linux else "Check OBS Virtual Camera in OBS Studio.",
        ),
    }
