<div align="center">

<img src="camlink/studio/logo.svg" alt="" width="120" height="120">

# Champ Libre

**Use your DJI Osmo as a wireless webcam.** Get a local browser preview or send the camera feed to Zoom, Teams, Meet, and other apps through OBS Virtual Camera on Windows and macOS or v4l2loopback on Linux.

[![License: MIT](https://img.shields.io/badge/license-MIT-7a5cff?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](LICENSE)
[![Windows · macOS · Linux](https://img.shields.io/badge/runs%20on-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-2d333b?style=for-the-badge)](#requirements)
[![Hardware tests: Osmo Nano, Pocket 3 and Action 4](https://img.shields.io/badge/hardware%20tests-Nano%20%C2%B7%20Pocket%203%20%C2%B7%20Action%204-456529?style=for-the-badge)](#compatibility)

**[Download for Windows x64](#windows)** · [macOS](#macos) · [Linux](#linux) · [Studio](#studio) · [Camera compatibility](#compatibility) · [Support](#support)

</div>

Champ Libre is an independent fork of [OsmoCam by Luis Rey San](https://github.com/luisreysan/osmocam). See [Legal](#legal) and [third-party credits](NOTICE.md).

## Studio

- **Windows** — open the [portable executable or installed app](#windows). Studio opens in your browser.
- **From source** — run `.\champ-libre.bat --studio` on Windows or `sh champ-libre.sh --studio` on macOS and Linux. The scripts use <http://127.0.0.1:8765/> by default.

Click **Scan**, choose your camera, then
click **Start stream**. Use **Live View** for a responsive preview or **RTMP**
for up to 1080p on the Osmo Action 4 (requires FFmpeg and a local network).

If your computer uses Ethernet, select **Local network (LAN)**. On Windows, leave
the camera IP blank for automatic discovery. Studio remembers your settings
and can save the Wi-Fi password in your system's credential store.
When Studio shows **Saved in system vault**, it uses that password even if
`CHAMP_LIBRE_WIFI_PASSWORD` is set. If Studio cannot remove a saved password,
unlock the credential store and start the stream again.

Starting a stream saves a separate profile for the selected camera. Choose a
camera to restore its stream mode, network and output settings. **Default camera**
has its own profile. Cameras on the same Wi-Fi network share one vault entry.
Use **Save profile** or **Delete profile** to manage these settings while idle.
Deleting a profile leaves the shared Wi-Fi credential in the system vault.

Open **System checks** to review Bluetooth, Wi-Fi, FFmpeg and virtual camera
availability. The summary counts warnings for your current settings. Use
**Check again** after changing your setup. Use **Check setup** in the session
form to check the requirements for the selected mode before starting.

While streaming, open **Stream quality** for session totals. Live View also
shows median latency from the first packet to video output. Queue drops count
frames discarded by the decoder queue. RTMP reports decode errors only.

Enable **Virtual camera** to use the feed in compatible apps, or watch it in the
Studio preview. **Stop** ends the stream and **Quit Studio** closes the app.
Use **Retry preview** if the browser loses the image during an active session.
Use **Copy diagnostic report** in **Session log** to share session status and
metrics. The report excludes Wi-Fi credentials, network identifiers and raw logs.

Live View reconnects after 3 seconds without video packets or decoded frames
by default. While packets are arriving, it allows at least 10 seconds for the
first frame of each connection. In the CLI, use `--stall` to adjust the timeout.

## Compatibility

Hardware results below come from the upstream OsmoCam project. **Expected** means the model uses
the same connection and commands as a tested camera. For related camera controls and file transfers,
see the [Osmo Client companion project](https://github.com/luisreysan/osmo-client).

| Camera | Status | Notes |
|---|---|---|
| **Osmo Nano** | Tested | The camera used to develop OsmoCam. Upstream tested its Live View on macOS. |
| **Osmo Action 4** | Tested | [@stvdrag225](https://github.com/stvdrag225) reported about 77,000 frames without decoding errors on a Raspberry Pi 4 with v4l2loopback ([test report](https://github.com/luisreysan/osmo-client/issues/1)). |
| **Osmo Pocket 3** | Tested | H.264 Live View at 1280×720. |
| Osmo Pocket 4, 4P | Expected | H.265 Live View. |
| Osmo Action 2, 3, 5 Pro, 6 | Expected | Same connection as the Action 4. |
| Osmo Pocket 2, Osmo Pocket | Unsupported | Older connection and accessory required for Wi-Fi and Bluetooth. |
| Osmo Action (first model) | Unsupported | Uses an older connection. |
| Osmo 360 | Unsupported | WPA3-only Wi-Fi and 360° video. |

## Requirements

- A computer with **Bluetooth LE** and **Wi-Fi**:
  - **Windows** 10 or 11.
  - **macOS** 12 or newer.
  - **Linux** with **NetworkManager** (Ubuntu, Fedora, Mint, Debian desktop and most others) and BlueZ.
- **[Python](https://www.python.org/downloads/) 3.10 to 3.14** for running from source (3.14 recommended).
  The Windows executables include Python.
- A **virtual camera**: [OBS Studio](https://obsproject.com/) on Windows and macOS, v4l2loopback on
  Linux (see below for each system). Without one you can still use the preview page (`--no-vcam`).
- **Internet through another adapter** (Ethernet, USB tethering or a second Wi-Fi adapter) if you need
  it while Champ Libre runs: the Wi-Fi adapter joins the camera's network. The first run also needs
  internet, to install the requirements.

## Install and run

Before you start: turn the camera on and close the DJI Mimo app on your phone (the camera accepts one
app at a time).

For the source-based instructions below, clone this repository or choose **Code → Download ZIP** on
GitHub and extract the archive.

### Windows

Get the x64 executables under **Assets** on the [latest Champ Libre release](https://github.com/sangimed/Champ-Libre/releases/latest).

- **Portable (`…-Portable.exe`)** — double-click it to open Studio directly in your browser.
- **Installer (`…-Setup.exe`)** — run it to install Studio for your Windows account. Open the app from the Start menu.

Both editions include Python and share per-user settings and cached dependencies. The first launch
needs internet access to install those dependencies. The published v1.3.0 downloads and Start menu
shortcut still carry the original OsmoCam name.

Install OBS Studio for virtual camera output, or put FFmpeg on PATH to use RTMP.
To start a session, follow the [Studio steps](#studio).

To build the two Windows binaries from source, see [Windows packaging](docs/WINDOWS_PACKAGING.md).

#### Run from source

1. Install **Python 3.14** from <https://www.python.org/downloads/windows/>.
2. Install [OBS Studio](https://obsproject.com/). OBS does not need to be open while Champ Libre runs.
3. Double-click **`champ-libre.bat`**. The first run takes a minute: it creates a private Python environment
   and installs the requirements.
4. The first time, the camera shows **"OSMO"**: approve it on the camera screen within ~20 seconds.
5. In your video-call app, choose the camera **"OBS Virtual Camera"**.

Stop with **Ctrl+C** in the console window: the PC's Wi-Fi goes back to the network it was on.

### macOS

1. Install **Python 3.14**: on <https://www.python.org/downloads/macos/>, download the **macOS 64-bit
   universal2 installer** of the latest Python 3.14 and run it. (The `python3` that comes with macOS is
   too old. With Homebrew: `brew install python@3.14`.)
2. Set up the virtual camera, once:
   1. Install [OBS Studio](https://obsproject.com/) 30 or newer and open it.
   2. Click **Start Virtual Camera** (in the Controls panel, bottom right).
   3. macOS asks to allow OBS's **system extension**: open System Settings > Privacy & Security and
      click **Allow** for OBS. Restart the Mac if macOS asks you to.
   4. Click **Stop Virtual Camera** and quit OBS. It does not need to be open while Champ Libre runs.
3. Open **Terminal** (press Cmd+Space, type `Terminal`, press Return). Type `cd ` (with a space at the
   end), drag the project folder onto the Terminal window, and press Return. Then run:
   ```
   sh champ-libre.sh
   ```
   The first run takes a minute: it creates a private Python environment and installs the
   requirements.
4. macOS asks whether **Terminal** may use **Bluetooth**: click **Allow**.
5. The first time, the camera shows **"OSMO"**: approve it on the camera screen within ~20 seconds.
6. In FaceTime, Zoom, Meet or another app, choose the camera **"OBS Virtual Camera"** (in a browser,
   allow it to use the camera when asked).

While Champ Libre runs, the Mac's Wi-Fi is on the camera's network, so there is no internet over Wi-Fi.
Stop with **Ctrl+C** in Terminal: Champ Libre makes the Mac forget the camera's network and switches Wi-Fi
off and on, and the Mac rejoins its usual network by itself within a few seconds.

Next time, open Terminal, `cd` to the folder again (or press the Up arrow to find the earlier commands)
and run `sh champ-libre.sh`: nothing is installed again.

### Linux

1. Install Python 3.10 to 3.14 if your system doesn't have it. On Debian and Ubuntu, also run
   `sudo apt install python3-venv`.
2. Set up the virtual camera (v4l2loopback). On Ubuntu:
   ```
   sudo apt install v4l2loopback-dkms
   sudo modprobe v4l2loopback devices=1 exclusive_caps=1 card_label="Champ Libre"
   ```
   `exclusive_caps=1` lets Chrome and other browsers see it. The `modprobe` lasts until you restart.
3. In a terminal in the project folder, run `sh champ-libre.sh` (or `./champ-libre.sh`). The first run takes a minute:
   it creates a private Python environment and installs the requirements.
4. The first time, approve **"OSMO"** on the camera screen.
5. In your video-call app, choose the camera **"Champ Libre"**.

Stop with **Ctrl+C**: the Wi-Fi goes back to the connection it was on.

### Preview, updates and options

The CLI preview page is at <http://127.0.0.1:8090/>. To update a Windows executable, download the new
version from [Releases](https://github.com/sangimed/Champ-Libre/releases). For a source-based setup,
download a fresh ZIP or pull the latest changes. Linked cameras and cached dependencies are retained.

Pass options to the Windows executable, `champ-libre.bat`, or `sh champ-libre.sh`:

```
--no-vcam            preview page only (no virtual camera needed)
--scan               list the DJI Osmo cameras nearby and exit
--address ADDRESS    use this camera, as --scan lists it (default: the one used last, else the first found)
--interface NAME     Wi-Fi adapter to use: "Wi-Fi 2" on Windows, en0 on macOS, wlan0 on Linux
                     (default: the first one)
--home NETWORK       Wi-Fi network to go back to on Windows and Linux (default: the one the computer is on)
--preview-port 0     no preview page
--help               everything else
```

`tools/check_vcam.py` reads the virtual camera like a video-call app would and saves one frame, to
check that the picture gets through.

## How it works

1. **Bluetooth LE**: finds the camera, pairs (the "OSMO" prompt), wakes it and asks for the name and
   password of its Wi-Fi access point.
2. **Wi-Fi**: the computer joins that access point (the camera is `192.168.2.1`).
3. **Datalink**: a small UDP protocol carries the camera's H.264 live view; Champ Libre decodes it with
   FFmpeg (PyAV) and hands each frame to the virtual camera. A live view that isn't 16:9 is
   letterboxed, never stretched.

The protocol is documented in [docs/PROTOCOL.md](docs/PROTOCOL.md). The `camlink` package is reusable
for other projects.

## Video quality and measurements

The default proprietary Live View remains unchanged. Action 4 tests reported in this
repository observed HEVC at 1280x720 and about 25 fps; recording format settings do
not establish the Live View format. The default virtual camera outputs 1280x720;
`--fps` sets its advertised frame rate, not the camera encoder. The log reports
actual decoded dimensions and pixel format, decoded frames per second, incoming
video bitrate, decoder errors and decoder queue drops. The latency figure starts
at receipt of a frame's first packet and ends at output; it excludes capture,
encoding and earlier network delay and is not end-to-end latency.

`--preview-quality 95` raises the browser preview's JPEG quality (default 80,
valid range 1–100). This affects only the browser preview, not the virtual camera
or the native camera stream, and can increase CPU and bandwidth use.

Experimental Action 4 RTMP can request 480p, 720p or 1080p at 30 fps. It requires
FFmpeg on PATH, Bluetooth, a private IPv4 address on the computer, and the router
SSID and password. It uses the camera's Wi-Fi connection and works with an
Ethernet-only computer; the computer does not need a Wi-Fi adapter. See
[RTMP setup and validation](docs/RTMP.md) and [protocol research](docs/VIDEO_QUALITY_RESEARCH.md).
The camera's actual stream properties, startup time and quality remain unverified
on your camera. RTMP may have substantially higher latency than Live View.

## Troubleshooting

- **"No DJI Osmo camera found"**: turn the camera on, bring it closer, and make sure the phone app is
  not connected to it. `--scan` shows what the computer can hear.
- **Stuck at "approve"**: look at the camera screen and accept "OSMO" (the prompt lasts ~20 s).
- **No internet while it runs**: expected on the Wi-Fi adapter; use Ethernet or a second adapter.
- **"Virtual camera unavailable"**: Champ Libre carries on with the preview page only. Set up the virtual
  camera for your system (see [Install and run](#install-and-run)) and start Champ Libre again.
- **"OBS Virtual Camera" missing in an app**: install OBS Studio, then restart the video-call app. On
  macOS, start the virtual camera once from OBS first.
- **Linux, "No v4l2 loopback device found"**: run the `modprobe` line again (it is lost on restart).
- **"Python 3.10 to 3.14 is needed"** (or, with version 1.1.0 and older, **"Failed building wheel for
  winrt-…"**, **"Microsoft Visual C++ 14.0 or greater is required"** or **"No matching distribution found
  for pyvirtualcam"**): only Python 3.15 is installed, and some libraries have no build for it yet.
  Install Python 3.14 as well (see [Requirements](#requirements)) and start Champ Libre again: it picks 3.14
  by itself.
- **Windows, "Connection request failed with error 0x80342002"** (version 1.1.1 and older): Wi-Fi is
  turned off on the computer (the Wi-Fi button in the quick settings, or airplane mode). Newer versions
  turn it on by themselves; otherwise turn it on and try again. Bluetooth alone is not enough: the
  video comes over Wi-Fi.
- **macOS, "Bluetooth is not available" or no camera found**: allow Bluetooth for Terminal (or the app
  you started it from) in System Settings > Privacy & Security > Bluetooth, then start it again.
- **macOS 15 or newer, "No route to host"**: allow Terminal under System Settings > Privacy & Security >
  Local Network.
- **Linux, "NetworkManager (nmcli) was not found"**: join the camera's Wi-Fi yourself; its name and
  password are in `cameras.json` (see [Privacy](#privacy)). Champ Libre carries on once you are connected.
- **The camera gets warm**: streaming over Wi-Fi uses power; keep it on its dock or a USB charger.

## Privacy

Champ Libre communicates with the camera over your local network and serves the browser preview only on `127.0.0.1`. Experimental RTMP listens on the private address you select. The cameras you
link (Bluetooth address, name, and the camera's Wi-Fi password) are stored in `cameras.json`, shared
with Osmo Client:

- Windows: `%LOCALAPPDATA%\osmo-pc\cameras.json`
- macOS: `~/Library/Application Support/osmo-pc/cameras.json`
- Linux: `~/.local/share/osmo-pc/cameras.json`

The same folder holds Champ Libre's private Python environment. No telemetry.

## Support

Donations are used exclusively for AI usage credits and subscriptions that support Champ Libre's
development, including tools such as Claude, Codex, and Mistral.

[![Support Champ Libre on Ko-fi](https://img.shields.io/badge/support-Ko--fi-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sangi_med)

## Legal

Champ Libre is an independent project, not affiliated with, endorsed or sponsored by DJI. DJI, Osmo,
Osmo Nano and DJI Mimo are trademarks of SZ DJI Technology Co., Ltd., used here only to name the
cameras this software works with. The repository contains no DJI code, firmware or assets. Its purpose
is interoperability: letting owners use their own camera with their computer.

It is provided "as is", without warranty of any kind (see [LICENSE](LICENSE)). It may stop working after
a camera firmware update. Use it at your own risk.

Third-party notices and credits: [NOTICE.md](NOTICE.md).

## License

[MIT](LICENSE). Note that Champ Libre uses pyvirtualcam (GPL-2.0) as a separately installed library; see
[NOTICE.md](NOTICE.md).
