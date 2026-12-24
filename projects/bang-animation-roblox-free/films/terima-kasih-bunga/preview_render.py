#!/usr/bin/env python3
"""Render preview resolusi rendah (360x640, CPU SwiftShader) untuk gerbang persetujuan user.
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
    ap.add_argument("--width", type=int, default=360)
    ap.add_argument("--height", type=int, default=640)
    ap.add_argument("--out", default=os.path.join(HERE, "preview", "preview.mp4"))
    ap.add_argument("--step", type=int, default=2, help="export every Nth frame (preview fps = 30/step)")
    a = ap.parse_args()
    first, last = (int(x) for x in a.frames.split("-"))
    frames_dir = os.path.join(THREE, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    for f in os.listdir(frames_dir):
        if f.startswith("f_") and f.endswith(".png"):
            os.remove(os.path.join(frames_dir, f))
    spec = importlib.util.spec_from_file_location("project_serve", os.path.join(THREE, "serve.py"))
    serve_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(serve_mod)
    state = {}
    srv, state = serve_mod.serve(a.port, frames_dir, state, quiet=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = (f"http://127.0.0.1:{a.port}/three/index.html?scene=scene.js&export={a.frames}"
           f"&w={a.width}&h={a.height}&ao=0&mb=1&look=flat&step={a.step}")
    profile = tempfile.mkdtemp(prefix="preview-profile-", dir=os.path.expanduser("~/workspace"))  # sandbox browser hanya bisa membaca profil di workspace
    flags = ["--headless=new", "--no-sandbox", "--disable-dev-shm-usage", f"--user-data-dir={profile}",
             "--no-first-run", "--disable-extensions", "--mute-audio", "--hide-scrollbars",
             f"--window-size={a.width},{a.height}", "--disable-gpu", "--use-angle=swiftshader",
             "--enable-unsafe-swiftshader"]
    print("preview render CPU (SwiftShader)", a.width, "x", a.height, "frames", a.frames, flush=True)
    proc = subprocess.Popen([a.browser] + flags + [url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    try:
        while not state.get("done"):
            if proc.poll() is not None:
                sys.exit("browser exited early: %s" % state)
            if time.time() - t0 > 3600:
                sys.exit("preview render timeout")
            n = len([f for f in os.listdir(frames_dir) if f.endswith(".png")])
            print(f"  {n}/{(last - first) // a.step + 1} frames, {time.time() - t0:.0f}s", flush=True)
            time.sleep(10)
    finally:
        proc.terminate()
        shutil.rmtree(profile, ignore_errors=True)
    print("export:", state["done"], f"{time.time() - t0:.0f}s")
    a.out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    raw = a.out + ".raw.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(30 / a.step), "-pattern_type", "glob",
                    "-i", os.path.join(frames_dir, "f_*.png"),
                    "-i", os.path.join(HERE, "audio", "soundtrack.wav"),
                    "-vf", "scale=540:960", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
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
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", a.out],
                   cwd=os.path.dirname(ass), check=True)
    os.remove(raw)
    print("preview ->", a.out)


if __name__ == "__main__":
    main()
