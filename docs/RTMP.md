# Experimental Action 4 RTMP

This opt-in path uses the Action 4 binary livestream sequence reported by
[Osmosis](VIDEO_QUALITY_RESEARCH.md), FFmpeg as a single-publisher RTMP listener,
and PyAV for decoding. It does not need Mimo during normal operation or a PC
Wi-Fi adapter. The user validated this path on an Action 4 at 1080p30, approximately 6.2 Mbit/s, with no decoding errors or reconnects; observed camera-to-display latency was 4–5 seconds.
Live View remains the default. RTMP currently requires an identified Action 4,
LAN mode, and the router SSID; the documented sequence sends the Wi-Fi join even
when the camera is already connected. On exit Champs-Libre attempts to stop the
stream and restore the camera's own access point. If restoration fails, restore
it using the camera menu. The host's Wi-Fi settings are not touched in LAN mode.

## Windows setup and validation

1. Install OBS Studio and FFmpeg, and ensure `ffmpeg -version` works in
   PowerShell. Use the existing Python 3.12 environment. The camera and PC must
   be on a mutually reachable LAN; 2.4 GHz is sufficient if it carries the
   selected bitrate. Note the camera's DHCP address and the PC's Ethernet IPv4
   address, for example using `ipconfig`. Use the actual addresses below.
2. Close Mimo and other clients. Run the existing automated checks:

   ```powershell
   .\.venv\Scripts\python.exe -m unittest discover -s tests -v
   ```

3. On a trusted private network, allow inbound TCP 1935 on the **private**
   Windows firewall profile for FFmpeg. Do not configure router port forwarding.
   The listener binds only the selected private interface but has no RTMP
   authentication; other hosts able to reach it can publish to it. Remove the
   firewall rule when it is no longer needed. The browser preview is loopback-only.
4. Provision the router password for this PowerShell session, then run:

   ```powershell
   $env:CHAMPS_LIBRE_WIFI_PASSWORD = Read-Host 'Router Wi-Fi password' -AsSecureString | ConvertFrom-SecureString -AsPlainText
   .\.venv\Scripts\python.exe .\champs_libre.py --network-mode lan --camera-ip 192.168.1.50 --ssid 'YOUR-ROUTER-SSID' --stream-mode rtmp --rtmp-address 192.168.1.10 --resolution 1080p --bitrate 6000 --vcam-resolution 1080p --fps 30 --preview-quality 95
   Remove-Item Env:CHAMPS_LIBRE_WIFI_PASSWORD
   ```

   Replace both example IP addresses and the SSID. Windows PowerShell 5.1 does
   not support `ConvertFrom-SecureString -AsPlainText`; on that version omit
   the first and last lines and Champs-Libre prompts without echoing the password.
   Alternatively omit the environment variable and use that prompt in any
   PowerShell version. Avoid `--password` because process arguments may be visible.
5. Approve pairing on the camera if prompted. Read the log: requested camera
   settings are separate from the decoded dimensions, codec, pixel format,
   measured decoded rate and received video-packet bitrate. The receiver startup
   time includes Bluetooth pairing and configuration. RTMP has no measured
   capture-to-display latency in this implementation. The virtual camera reports
   its output dimensions and advertised `--fps`; it may scale the input, so its
   size is not evidence of native camera resolution. `--preview-quality` affects
   only JPEG browser preview, not Discord. Compare browser preview and OBS Virtual
   Camera in Discord, and select OBS Virtual Camera in Discord's video settings.
6. Stop with Ctrl+C. Confirm the listener has disappeared with
   `Get-NetTCPConnection -LocalPort 1935 -ErrorAction SilentlyContinue` and
   confirm the camera access point has returned. Repeat a start/stop cycle.
   To compare with the existing low-latency path, run the established LAN
   command without `--stream-mode rtmp` after the camera rejoins your LAN.

If startup fails, check FFmpeg, the address assigned to Ethernet, the private
firewall rule, router client isolation, the camera's Wi-Fi connection, and that
the port is unused. A timeout ends the session and attempts cleanup; RTMP does
not yet reconnect automatically. Try 720p at 6000 kbit/s if the network or
receiver cannot sustain the request. The source documents hardware experiments
at 6000 and 10000 kbit/s; other values are protocol-encodable but unverified.
The camera's codec and successful handling of these settings are not guaranteed.
The listener drops audio, has no source authentication, and is intended only for
a trusted LAN. Do not use the reported Live View packet-to-output time as an
end-to-end camera latency measurement.


## Latency investigation and comparison

Use the same camera, lighting, network and Discord settings for both runs. The
following commands prompt for the router password; substitute your actual LAN
addresses and SSID. Stop each run with Ctrl+C and restart the camera stream.

```powershell
.\.venv\Scripts\python.exe .\champs_libre.py --network-mode lan --camera-ip 192.168.1.50 --ssid 'YOUR-ROUTER-SSID' --stream-mode rtmp --rtmp-address 192.168.1.10 --resolution 1080p --bitrate 6000 --vcam-resolution 1080p --fps 30 --report 5
.\.venv\Scripts\python.exe .\champs_libre.py --network-mode lan --camera-ip 192.168.1.50 --ssid 'YOUR-ROUTER-SSID' --stream-mode rtmp --rtmp-address 192.168.1.10 --resolution 1080p --bitrate 6000 --vcam-resolution 1080p --fps 30 --report 5 --rtmp-pipe-read1
```

For preview-only measurements add `--no-vcam` to each command; for Discord-only
add `--preview-port 0`. Keep the same options for the comparison. Film a
millisecond stopwatch alongside the display with a second camera; compare the
physical stopwatch and the image in the same recorded frame. Repeat and report
median and worst observed difference. The log averages decode time per demuxed
packet and callback time per decoded frame since startup. The callback includes
virtual-camera conversion and send, when enabled, and publication of the latest
preview frame. It excludes browser JPEG encoding, downstream presentation, and
all upstream buffering. It is not camera-to-display latency. Packet decode
calls may yield zero or multiple frames, so the two averages are different units.

A local synthetic test embeds monotonic timestamps in frames before H.264
encoding and measures through the receiver callback:

```powershell
.\.venv\Scripts\python.exe .\tools\benchmark_rtmp.py --seconds 10
.\.venv\Scripts\python.exe .\tools\benchmark_rtmp.py --seconds 10 --read1
.\.venv\Scripts\python.exe .\tools\benchmark_rtmp.py --seconds 10 --direct
.\.venv\Scripts\python.exe .\tools\benchmark_rtmp.py --seconds 10 --direct --nobuffer
```

It includes the synthetic encoder and local transport but excludes a real camera,
network, virtual camera and display. Its mostly flat image is highly compressible,
so actual bitrate differs greatly from the requested 6 Mbit/s. A timestamp may
be delayed at the end when the source stops; the p95 includes this behavior.
This benchmark does not prove a camera latency improvement.

FFmpeg documents `rtmp_buffer` as a client playback buffer; its source sends the
buffer-time message in the client play sequence, so its 3000 ms default is not
evidence that this publishing listener holds three seconds. `fflags=nobuffer`
reduces buffering during initial stream analysis; it can discard startup packets
and is not assumed to reduce steady-state latency. Test it independently by adding
`--rtmp-direct --rtmp-nobuffer`; the synthetic test lost startup frames, so it
remains opt-in. The existing listener already
uses limited probing and flushes MPEG-TS packets. The pipe normally uses Python's
buffered `read`, which may wait to fill the requested size; `--rtmp-pipe-read1`
asks for currently available bytes instead, retaining the validated default for
comparison. It never discards compressed packets. MPEG-TS remuxing adds another
format and pipe, but its contribution has not been isolated. Decoder reordering
depends on the actual H.264 bitstream; forcing low-delay could mishandle B-frames,
so it has not been enabled without evidence. Decode time can reveal a bottleneck;
no GPU decoding is enabled.

Use `--rtmp-direct` to try the experimental direct PyAV listener instead of
the FFmpeg subprocess and MPEG-TS pipe. It supports interrupting a listener
waiting for a publisher and has a three-second read timeout; PyAV builds may
differ in protocol support. The default receiver remains available without this
option. A short Action 4 test received 1080p30 without decoding errors; actual
end-to-end latency still requires a visual measurement.
MediaMTX and go2rtc can receive or route RTMP; neither is established to be faster
for this camera, and an extra hop/client can add buffering. Compare them only
with identical end-to-end measurements. Camera capture, encoding, B-frame
reordering, Wi-Fi and firmware RTMP buffering remain unknown and could dominate
latency; a fast receiver cannot remove a delay already present before publishing.
The <200 ms preferred and <500 ms acceptable targets are not yet demonstrated.

References: [FFmpeg protocol options](https://ffmpeg.org/ffmpeg-protocols.html),
[FFmpeg protocol source](https://github.com/FFmpeg/FFmpeg/blob/master/libavformat/rtmpproto.c),
[FFmpeg format options](https://ffmpeg.org/ffmpeg-formats.html),
[MediaMTX RTMP features](https://mediamtx.org/docs/features/rtmp-specific-features),
[go2rtc](https://github.com/AlexxIT/go2rtc).
