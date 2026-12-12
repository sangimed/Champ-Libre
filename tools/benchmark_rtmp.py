"""Benchmark local RTMP transport using timestamps encoded into video pixels."""
import argparse
import socket
import subprocess
import threading
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from camlink.rtmp import Receiver


def main():
    """Publish real-time timestamped H.264 and report capture-to-callback delay."""
    parser = argparse.ArgumentParser()
    parser.add_argument('--read1', action='store_true')
    parser.add_argument('--direct', action='store_true')
    parser.add_argument('--nobuffer', action='store_true')
    parser.add_argument('--seconds', type=float, default=8)
    args = parser.parse_args()
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    delays = []
    def on_frame(frame, _):
        pixels = frame.to_ndarray(format='gray')
        stamp = sum((int(pixels[20, 20 + i * 30]) > 128) << i for i in range(32))
        delay = ((int(time.monotonic() * 1000) & 0xffffffff) - stamp) & 0xffffffff
        if delay < 60000:
            delays.append(delay)
    receiver = Receiver('127.0.0.1', port, on_frame, pipe_read1=args.read1, direct=args.direct, nobuffer=args.nobuffer)
    receiver.start()
    thread = threading.Thread(target=receiver.run, daemon=True)
    thread.start()
    publisher = None
    try:
        time.sleep(0.5)
        publisher = subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pixel_format', 'gray', '-video_size', '1920x1080', '-framerate', '30', '-i', 'pipe:0', '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-tune', 'zerolatency', '-b:v', '6M', '-g', '30', '-pix_fmt', 'yuv420p', '-f', 'flv', receiver.url], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        start = time.monotonic()
        index = 0
        while time.monotonic() - start < args.seconds:
            deadline = start + index / 30
            time.sleep(max(0, deadline - time.monotonic()))
            image = np.full((1080, 1920), 96, dtype=np.uint8)
            stamp = int(time.monotonic() * 1000) & 0xffffffff
            for bit in range(32):
                image[0:40, bit * 30:bit * 30 + 30] = 235 if stamp & (1 << bit) else 16
            publisher.stdin.write(image.tobytes())
            index += 1
        time.sleep(1)
    finally:
        if publisher:
            publisher.terminate()
            publisher.wait(timeout=5)
        receiver.stop()
        thread.join(3)
    if not delays:
        raise SystemExit('No valid timestamped frames received')
    print(f'mode={"direct" if args.direct else "read1" if args.read1 else "default"} frames={len(delays)} median_ms={np.median(delays):.1f} p95_ms={np.percentile(delays, 95):.1f} errors={receiver.errors}')
    print('Includes synthetic publisher encoding; excludes physical camera, virtual camera and display.')


if __name__ == '__main__':
    main()
