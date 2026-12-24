#!/usr/bin/env python3
"""Render preview (default 450x800 internal -> 540x960, CPU SwiftShader, toy-realism cinematic + AO ringan).
MP4 final 1080x1920 memakai assets/scripts/render.py setelah preview disetujui.

    python3 preview_render.py [--frames 1-1804] [--browser /path/chrome] [--port 8819]
"""
import argparse
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
THREE = os.path.join(HERE, "three")
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "scripts"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default="1-1804")
    ap.add_argument("--browser", default=os.environ.get("CHROME") or os.environ.get("PUPPETEER_EXECUTABLE_PATH", "chromium"))
    ap.add_argument("--port", type=int, default=8819)
    ap.add_argument("--width", type=int, default=450)
    ap.add_argument("--height", type=int, default=800)
    ap.add_argument("--out", default=os.path.join(HERE, "preview", "preview.mp4"))
    ap.add_argument("--step", type=int, default=3, help="export every Nth frame (preview fps = 30/step)")
    ap.add_argument("--ao", default="0.55", help="GTAO blend (0 = off)")
    ap.add_argument("--look", default="cinematic", choices=["cinematic", "flat"], help="cinematic = toy-realism layer on")
    ap.add_argument("--extra", default="aos=8&msaa=2", help="extra engine URL params (GTAO samples, MSAA, dof=0, ...)")
    a = ap.parse_args()
    first, last = (int(x) for x in a.frames.split("-"))
    frames_dir = os.path.join(THREE, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    # Headless Chromium di sandbox Muse tidak punya jaringan (localhost tidak terjangkau),
    # jadi frame di-export lewat Puppeteer pipe transport: render_puppeteer.mjs menjawab
    # request file dari disk dan menangkap POST frame. Butuh puppeteer-core (npm) +
    # PUPPETEER_EXECUTABLE_PATH menunjuk Chromium; PUPPETEER_CORE_PATH bila tidak ter-resolve.
    print("preview render CPU (SwiftShader)", a.width, "x", a.height, "frames", a.frames, flush=True)
    t0 = time.time()
    subprocess.run(["node", os.path.join(HERE, "render_puppeteer.mjs"),
                    "--film=" + HERE, "--frames=" + a.frames, "--step=" + str(a.step),
                    "--w=" + str(a.width), "--h=" + str(a.height), "--ao=" + a.ao,
                    "--look=" + a.look, "--extra=" + a.extra], check=True)
    print("export selesai", f"{time.time() - t0:.0f}s", flush=True)
    a.out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    raw = a.out + ".raw.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(30 / a.step), "-pattern_type", "glob",
                    "-i", os.path.join(frames_dir, "f_*.png"),
                    "-i", os.path.join(HERE, "audio", "soundtrack.wav"),
                    "-vf", "scale=540:960:flags=lanczos,unsharp=5:5:0.45:5:5:0.0", "-c:v", "libx264", "-preset", "slow", "-crf", "19",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest",
                    "-movflags", "+faststart", raw], check=True)
    sys.path.insert(0, SCRIPTS)
    import captions
    ev, style = captions.load_config(os.path.join(HERE, "captions.json"))
    ass = captions.write_ass(ev, os.path.join(HERE, "preview", "preview.ass"),
                             style["font"], style["size"], style["safe"])
    fonts = os.path.join(THREE, "lib", "fonts")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw,
                    "-vf", captions.subtitles_filter(os.path.basename(ass), fonts),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "19",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", a.out],
                   cwd=os.path.dirname(ass), check=True)
    os.remove(raw)
    print("preview ->", a.out)


if __name__ == "__main__":
    main()
