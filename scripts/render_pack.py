#!/usr/bin/env python3
"""
Year on Disk: headless Instagram 4:5 carousel + 9:16 MP4 video renderer.
Zero third-party Python or Node packages required.
Uses local Chrome/Chromium (via pure-stdlib CDP WebSocket) + ffmpeg + offline procedural WAV synth.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import os
import pathlib
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
import wave


def find_chrome() -> str | None:
    candidates = [
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for c in candidates:
        p = shutil.which(c) if not c.startswith("/") else (c if os.path.exists(c) else None)
        if p:
            return p
    return None


def pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class MinimalCDP:
    """Minimal pure-stdlib RFC 6455 WebSocket client for localhost Chrome DevTools Protocol."""

    def __init__(self, ws_url: str):
        assert ws_url.startswith("ws://"), f"Unsupported WS URL: {ws_url}"
        rest = ws_url[5:]
        host_port, path = rest.split("/", 1)
        host, port_s = host_port.split(":")
        self.sock = socket.create_connection((host, int(port_s)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {host_port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("WebSocket handshake closed")
            buf += chunk
        header_end = buf.index(b"\r\n\r\n") + 4
        if b"101 " not in buf[:header_end]:
            raise RuntimeError(f"WebSocket handshake failed: {buf[:header_end]!r}")
        self._buf = bytearray(buf[header_end:])
        self._msg_id = 0

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("WebSocket closed")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def _send_frame(self, payload: bytes, opcode: int = 0x1):
        mask = os.urandom(4)
        header = bytearray([0x80 | opcode])
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_message(self) -> str:
        chunks = []
        while True:
            b1, b2 = self._read_exact(2)
            fin = (b1 & 0x80) != 0
            opcode = b1 & 0x0F
            masked = (b2 & 0x80) != 0
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            mask = self._read_exact(4) if masked else None
            data = self._read_exact(length)
            if mask:
                data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
            if opcode == 0x9:  # ping
                self._send_frame(data, opcode=0xA)
                continue
            if opcode == 0x8:  # close
                raise EOFError("WebSocket closed by peer")
            if opcode in (0x1, 0x2, 0x0):
                chunks.append(data)
                if fin:
                    return b"".join(chunks).decode("utf-8")

    def call(self, method: str, params: dict | None = None) -> dict:
        self._msg_id += 1
        mid = self._msg_id
        self._send_frame(json.dumps({"id": mid, "method": method, "params": params or {}}).encode("utf-8"))
        while True:
            msg = json.loads(self._recv_message())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} error: {msg['error']}")
                return msg.get("result", {})

    def eval_json(self, expression: str):
        res = self.call("Runtime.evaluate", {"expression": expression, "returnByValue": True})
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def synthesize_synth_track(wav_path: pathlib.Path, duration_sec: float, sample_rate: int = 44100):
    """Pure-stdlib offline ambient synthwave beat generator (stereo 16-bit WAV)."""
    total_samples = int(duration_sec * sample_rate)
    bpm = 108.0
    step_sec = 60.0 / bpm / 4.0  # 16th note
    bass_notes = [110.0, 110.0, 146.83, 130.81, 110.0, 110.0, 164.81, 146.83]
    arp_notes = [220.0, 261.63, 329.63, 392.0, 440.0, 392.0, 329.63, 261.63]
    pad_freqs = [110.0, 164.81, 220.0, 261.63]

    frames = bytearray(total_samples * 4)
    two_pi = 2.0 * math.pi
    fade_in = int(0.8 * sample_rate)
    fade_out_start = max(0, total_samples - int(1.6 * sample_rate))

    for i in range(total_samples):
        t = i / sample_rate
        step_f = t / step_sec
        step = int(step_f)
        st = (step_f - step) * step_sec

        # Warm kick on every 4th 16th-note
        kick = 0.0
        if step % 4 == 0 and st < 0.16:
            env = math.exp(-st * 24.0)
            freq = 44.0 + 95.0 * math.exp(-st * 32.0)
            kick = 0.42 * env * math.sin(two_pi * freq * st)

        # Crisp soft hi-hat on off-beats
        hat = 0.0
        if step % 2 == 1 and st < 0.045:
            env = math.exp(-st * 90.0)
            # Deterministic metallic noise proxy
            hat = 0.055 * env * math.sin(i * 1.71 + math.sin(i * 0.37) * 5.0)

        # Warm pulsing bassline on 8th notes
        bass = 0.0
        if step % 2 == 0 and st < 0.24:
            bn = bass_notes[(step // 2) % len(bass_notes)]
            env = math.exp(-st * 9.5)
            bass = 0.22 * env * (0.7 * math.sin(two_pi * bn * t) + 0.3 * math.sin(two_pi * bn * 2.0 * t))

        # Subtle crystalline arpeggio
        arp = 0.0
        if st < 0.12:
            an = arp_notes[step % len(arp_notes)]
            env = math.exp(-st * 18.0)
            arp = 0.075 * env * math.sin(two_pi * an * t)

        # Wide stereo pad shimmer
        pad_l = 0.0
        pad_r = 0.0
        swell = 0.55 + 0.45 * math.sin(two_pi * 0.125 * t)
        for idx, pf in enumerate(pad_freqs):
            detune = 1.0 + (idx - 1.5) * 0.0022
            pad_l += 0.032 * swell * math.sin(two_pi * pf * detune * t)
            pad_r += 0.032 * swell * math.sin(two_pi * pf / detune * t)

        env_master = 1.0
        if i < fade_in:
            env_master = i / max(1, fade_in)
        elif i > fade_out_start:
            env_master = max(0.0, (total_samples - i) / max(1, total_samples - fade_out_start))

        l = max(-0.98, min(0.98, (kick + hat + bass + arp * 0.85 + pad_l) * env_master))
        r = max(-0.98, min(0.98, (kick + hat * 0.8 + bass + arp * 1.15 + pad_r) * env_master))
        struct.pack_into("<hh", frames, i * 4, int(l * 32767), int(r * 32767))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))


def build_contact_sheet(slide_paths: list[pathlib.Path], out_path: pathlib.Path):
    """Build a 3x3 contact sheet PNG of the 4:5 Instagram slides using Pillow if available."""
    try:
        from PIL import Image
    except ImportError:
        return False
    if not slide_paths:
        return False
    cols = 3
    rows = math.ceil(len(slide_paths) / cols)
    tw, th = 360, 450
    gap = 20
    pad = 28
    W = pad * 2 + cols * tw + (cols - 1) * gap
    H = pad * 2 + rows * th + (rows - 1) * gap
    sheet = Image.new("RGB", (W, H), (8, 11, 20))
    for i, p in enumerate(slide_paths):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        sheet.paste(im, (pad + c * (tw + gap), pad + r * (th + gap)))
    sheet.save(out_path, format="PNG", optimize=True)
    return True


def build_og_card(wide_png: pathlib.Path, out_path: pathlib.Path) -> bool:
    """Create a 1200x630 Open Graph / X summary_large_image PNG from the 1920x1080 share card."""
    try:
        from PIL import Image
    except ImportError:
        return False
    im = Image.open(wide_png).convert("RGB")
    # Crop slightly vertically to exact 1200:630 (1.9048:1) from 1920x1080 (1.7778:1) centered
    target_h = int(round(im.width / (1200 / 630)))
    top = max(0, (im.height - target_h) // 2)
    cropped = im.crop((0, top, im.width, top + target_h)).resize((1200, 630), Image.Resampling.LANCZOS)
    cropped.save(out_path, format="PNG", optimize=True)
    return True


def encode_mp4_from_frames(cdp: MinimalCDP, js_fn: str, total_dur: float, fps: int, wav_path: pathlib.Path, mp4_path: pathlib.Path, ffmpeg: str):
    total_frames = int(math.ceil(total_dur * fps))
    print(f"Rendering video ({total_frames} frames @ {fps}fps, {total_dur:.1f}s) -> {mp4_path}")
    ff = subprocess.Popen(
        [
            ffmpeg,
            "-y",
            "-loglevel", "error",
            "-f", "image2pipe",
            "-vcodec", "mjpeg",
            "-framerate", str(fps),
            "-i", "-",
            "-i", str(wav_path),
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
            str(mp4_path),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert ff.stdin is not None
    for f in range(total_frames):
        t_sec = f / fps
        data_url = cdp.eval_json(f"{js_fn}({t_sec:.4f})")
        jpg = base64.b64decode(data_url.split(",", 1)[1])
        ff.stdin.write(jpg)
    ff.stdin.close()
    _, ff_err = ff.communicate(timeout=180)
    if ff.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({ff.returncode}): {ff_err.decode('utf-8', 'replace')}")
    print(f"MP4 complete: {mp4_path} ({mp4_path.stat().st_size / (1024 * 1024):.2f} MB)")


def render_pack(html_path: pathlib.Path, out_dir: pathlib.Path, year: int, fps: int = 24, skip_video: bool = False, skip_16x9: bool = False, only_16x9: bool = False):
    chrome = find_chrome()
    if not chrome:
        raise RuntimeError("No Chrome/Chromium binary found on PATH. Install Chrome/Chromium for headless PNG/MP4 rendering.")

    insta_dir = out_dir / "instagram"
    insta_dir.mkdir(parents=True, exist_ok=True)
    port = pick_free_port()
    user_data_dir = tempfile.mkdtemp(prefix="yod-chrome-")
    url = f"{html_path.resolve().as_uri()}?render=1"

    proc = subprocess.Popen(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={user_data_dir}",
            "--window-size=1080,1920",
            url,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    cdp = None
    try:
        ws_url = None
        deadline = time.time() + 15.0
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=1.0) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        ws_url = t["webSocketDebuggerUrl"]
                        break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.15)
        if not ws_url:
            raise RuntimeError("Timed out waiting for headless Chrome DevTools endpoint")

        cdp = MinimalCDP(ws_url)
        # Wait until __YOD_META is defined
        for _ in range(80):
            ready = cdp.eval_json("typeof window.__YOD_META === 'function'")
            if ready:
                break
            time.sleep(0.1)

        meta = cdp.eval_json("window.__YOD_META()")
        slides = meta["slides"]
        total_dur = float(meta["totalDuration"])
        caption = meta["caption"]

        # 1. Render Instagram 4:5 (1080x1350) Carousel PNGs
        slide_paths = []
        if not only_16x9:
            for idx, s in enumerate(slides):
                data_url = cdp.eval_json(f"window.__YOD_RENDER_INSTA({idx})")
                b64 = data_url.split(",", 1)[1]
                out_png = insta_dir / f"{s['id']}.png"
                out_png.write_bytes(base64.b64decode(b64))
                slide_paths.append(out_png)
            (insta_dir / "caption.txt").write_text(caption + "\n", encoding="utf-8")
            sheet_ok = build_contact_sheet(slide_paths, insta_dir / "contact-sheet.png")
            print(f"Instagram 4:5 pack: {len(slide_paths)} slides -> {insta_dir}" + (" (+ contact-sheet.png)" if sheet_ok else ""))

        # 2. Render 16:9 Raycast-style Hero Share Card (1920x1080) + 1200x630 OG card
        share_16x9 = out_dir / "share-16x9.png"
        og_card = out_dir / "og-card.png"
        has_wide = bool(cdp.eval_json("typeof window.__YOD_RENDER_16X9_CARD === 'function'"))
        if has_wide and not skip_16x9:
            card_url = cdp.eval_json("window.__YOD_RENDER_16X9_CARD()")
            share_16x9.write_bytes(base64.b64decode(card_url.split(",", 1)[1]))
            og_ok = build_og_card(share_16x9, og_card)
            print(f"16:9 Raycast share card: {share_16x9}" + (f" (+ {og_card})" if og_ok else ""))

        # 3. Render 9:16 (1080x1920) and 16:9 (1920x1080) H.264/AAC MP4 Videos
        mp4_path = out_dir / f"yearondisk-{year}.mp4"
        mp4_wide_path = out_dir / f"yearondisk-{year}-16x9.mp4"
        ffmpeg = shutil.which("ffmpeg")
        if skip_video or not ffmpeg:
            if not ffmpeg and not skip_video:
                print("ffmpeg not found: skipping MP4 render (use the browser's 'Record Video' button or install ffmpeg).")
            return {"instagram": slide_paths, "mp4": None, "mp4_16x9": None, "share_16x9": share_16x9 if has_wide else None}

        if not only_16x9:
            wav_9x16 = pathlib.Path(user_data_dir) / "synth-9x16.wav"
            synthesize_synth_track(wav_9x16, total_dur)
            encode_mp4_from_frames(cdp, "window.__YOD_RENDER_VIDEO_FRAME", total_dur, fps, wav_9x16, mp4_path, ffmpeg)

        if has_wide and not skip_16x9:
            wide_meta = cdp.eval_json("window.__YOD_WIDE_META()")
            wide_dur = float(wide_meta["totalDuration"])
            wav_16x9 = pathlib.Path(user_data_dir) / "synth-16x9.wav"
            synthesize_synth_track(wav_16x9, wide_dur)
            encode_mp4_from_frames(cdp, "window.__YOD_RENDER_16X9_FRAME", wide_dur, fps, wav_16x9, mp4_wide_path, ffmpeg)

        return {"instagram": slide_paths, "mp4": mp4_path, "mp4_16x9": mp4_wide_path if has_wide else None, "share_16x9": share_16x9 if has_wide else None}
    finally:
        if cdp:
            cdp.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(user_data_dir, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Render 4:5 Instagram PNG carousel + 9:16 MP4 video from a Year on Disk microsite.")
    ap.add_argument("--html", required=True, help="Path to generated Year on Disk index.html")
    ap.add_argument("--out-dir", required=True, help="Output directory for instagram/ and MP4")
    ap.add_argument("--year", type=int, default=2026)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--skip-video", action="store_true")
    ap.add_argument("--skip-16x9", action="store_true")
    ap.add_argument("--only-16x9", action="store_true")
    args = ap.parse_args()
    render_pack(
        pathlib.Path(args.html),
        pathlib.Path(args.out_dir),
        args.year,
        fps=args.fps,
        skip_video=args.skip_video,
        skip_16x9=args.skip_16x9,
        only_16x9=args.only_16x9,
    )


if __name__ == "__main__":
    main()
