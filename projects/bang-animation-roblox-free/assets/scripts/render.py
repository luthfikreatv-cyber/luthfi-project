"""Final render: scene -> frames (headless browser, GPU first, CPU fallback) -> one MP4 with the soundtrack and the
burned-in subtitles (GPU video encoder first, libx264 CPU fallback). Run it only after the user approved the preview.

    python render.py <project>/three [--scene scene.js] [--frames all | 1-123] [--out <project>/render/film.mp4]
                     [--gpu auto|on|off] [--encoder auto|cpu|nvenc|qsv|amf|videotoolbox] [--no-captions] [--no-audio]
                     [--browser PATH] [--port 8810] [--keep-frames]

Needs: Python 3, ffmpeg, and Chrome, Edge or Chromium installed (no extra Python packages).
--gpu auto  renders WebGL on the graphics card; if the browser cannot get a GPU context (no GPU, broken driver,
            remote desktop) it starts again with SwiftShader, the browser's CPU renderer (works everywhere, slower).
--gpu on    fail instead of falling back.   --gpu off   CPU (SwiftShader) only.
Speed measured on one PC (S01, 1080x1920): GPU (RTX 3070 Ti) ~0.13 s a frame with 5-sample motion blur; SwiftShader on
the CPU ~7 s a frame with 5 samples, so the CPU fallback uses --cpu-blur 1 (about 1.4 s a frame) unless told otherwise.
Reads from the project: ../audio/soundtrack.wav (if present), ../captions.json (if present).
Writes: <project>/three/frames/f_NNNN.png (motion-blurred frames), the MP4, and <out>.json (what was used, timings).
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import captions  # noqa: E402
import encoders  # noqa: E402

BROWSERS = {
    'nt': [r'%ProgramFiles%\Google\Chrome\Application\chrome.exe', r'%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe',
           r'%LocalAppData%\Google\Chrome\Application\chrome.exe', r'%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe',
           r'%ProgramFiles%\Microsoft\Edge\Application\msedge.exe', r'%LocalAppData%\Chromium\Application\chrome.exe'],
    'darwin': ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
               '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/Applications/Chromium.app/Contents/MacOS/Chromium'],
    'linux': ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge'],
}


def find_browser(explicit=None):
    if explicit:
        return explicit
    key = 'nt' if os.name == 'nt' else ('darwin' if sys.platform == 'darwin' else 'linux')
    for c in BROWSERS[key]:
        p = os.path.expandvars(c)
        if os.path.isfile(p):
            return p
        w = shutil.which(c)
        if w:
            return w
    sys.exit('no Chrome, Edge or Chromium found: install one, or pass --browser PATH')


def flags(gpu, profile):
    common = ['--headless=new', '--user-data-dir=' + profile, '--no-first-run', '--no-default-browser-check',
              '--disable-extensions', '--mute-audio', '--hide-scrollbars', '--window-size=1080,1920',
              '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
              '--disable-backgrounding-occluded-windows', '--disable-features=Translate,MediaRouter']
    if gpu:
        g = ['--ignore-gpu-blocklist', '--enable-gpu', '--enable-webgl']
        if os.name == 'nt':
            g.append('--use-angle=d3d11')
        return common + g
    return common + ['--disable-gpu', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']


def kill(proc):
    if proc.poll() is not None:
        return
    if os.name == 'nt':
        subprocess.run(['taskkill', '/T', '/F', '/PID', str(proc.pid)], capture_output=True)
    else:
        proc.terminate()
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            proc.kill()


def run_browser(browser, url, gpu, state, stall_s):
    """one headless attempt. Returns 'done', 'no-webgl', 'software' (--gpu on but only software WebGL) or 'stalled'."""
    profile = tempfile.mkdtemp(prefix='render-profile-')
    for k in ('status', 'done', 'last', 'frames'):
        state.pop(k, None)
    state['t'] = time.time()
    proc = subprocess.Popen([browser] + flags(gpu, profile) + [url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t_start, shown, result = time.time(), 0.0, 'stalled'
    try:
        while True:
            time.sleep(0.5)
            st = state.get('status')
            if st and st.get('error'):
                result = 'no-webgl'
                print('  page error:', st['error'], flush=True)
                break
            if st and gpu and st.get('software') and state.get('gpu_mode') == 'on':
                result = 'software'                                   # asked for the GPU, got a software renderer
                break
            if state.get('done'):
                r = str(state['done'].get('result', ''))
                result = 'done' if r.startswith('ok') else 'failed: ' + r     # 'fail N' = the page gave up at frame N
                if result != 'done':
                    print('  page stopped: %s' % r, flush=True)
                break
            if proc.poll() is not None and not state.get('done'):
                result = 'no-webgl'
                print('  browser exited early (code %s)' % proc.returncode, flush=True)
                break
            limit = 60 if not st else stall_s
            if time.time() - state['t'] > limit:
                print('  no progress for %d s' % limit, flush=True)
                break
            if st and time.time() - shown > 3 and state.get('frames'):
                n, tot = state['frames'], st['last'] - st['first'] + 1
                el = time.time() - t_start
                print('  %d/%d frames  %.0f ms/frame  eta %.0f s' % (n, tot, 1000 * el / n, el / n * (tot - n)), flush=True)
                shown = time.time()
    finally:
        kill(proc)
        time.sleep(0.5)
        shutil.rmtree(profile, ignore_errors=True)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('three', help='the project\'s three/ folder (a copy of assets/starter)')
    ap.add_argument('--scene', default='scene.js')
    ap.add_argument('--frames', default='all', help="'all' or A-B")
    ap.add_argument('--out')
    ap.add_argument('--gpu', default='auto', choices=['auto', 'on', 'off'])
    ap.add_argument('--encoder', default='auto')
    ap.add_argument('--no-captions', action='store_true')
    ap.add_argument('--no-audio', action='store_true')
    ap.add_argument('--browser')
    ap.add_argument('--port', type=int, default=8810)
    ap.add_argument('--keep-frames', action='store_true', help='keep old frames instead of clearing the folder first')
    ap.add_argument('--cpu-blur', type=int, default=1, help='motion blur samples on the CPU fallback (GPU uses the scene\'s 5); '
                    '1 = about 5x faster on SwiftShader')
    a = ap.parse_args()

    three = os.path.abspath(a.three)
    proj = os.path.dirname(three)
    out = os.path.abspath(a.out or os.path.join(proj, 'render', 'film.mp4'))
    frames = os.path.join(three, 'frames')
    if os.path.isdir(frames) and not a.keep_frames:
        for f in os.listdir(frames):
            if f.startswith('f_') and f.endswith('.png'):
                os.remove(os.path.join(frames, f))

    spec = importlib.util.spec_from_file_location('project_serve', os.path.join(three, 'serve.py'))
    serve_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(serve_mod)                           # its argument parsing runs only under __main__
    state = {'gpu_mode': a.gpu}
    srv, state = serve_mod.serve(a.port, frames, state, quiet=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    browser = find_browser(a.browser)
    sub = os.path.basename(three)
    url = 'http://127.0.0.1:%d/%s/index.html?scene=%s&export=%s' % (a.port, sub, a.scene, a.frames)
    print('browser:', browser, flush=True)
    t0 = time.time()
    attempts = [True, False] if a.gpu == 'auto' else [a.gpu == 'on']
    used, res, info = None, None, None
    base = url.rsplit('&export=', 1)[0]
    for gpu in attempts:
        print('rendering on the %s...' % ('GPU' if gpu else 'CPU (SwiftShader, slower)'), flush=True)
        frames_arg, resumes = a.frames, 0
        while True:
            u = base + '&export=' + frames_arg + ('' if gpu else '&mb=%d' % a.cpu_blur)
            res = run_browser(browser, u, gpu, state, stall_s=120 if gpu else 900)
            st = state.get('status') or {}
            if st.get('renderer') and info is None:
                info = dict(st)                                    # first, last, fps, renderer of the whole range
            got = state.get('last')
            # a failure after frames arrived (dropped connection, lost context) resumes from the next frame
            # in the same mode; only a renderer that never started is a reason to change mode
            if res != 'done' and got and info and got < info['last'] and resumes < 3:
                resumes += 1
                frames_arg = '%d-%d' % (got + 1, info['last'])
                print('  stopped at frame %d (%s): resuming from %d' % (got, res, got + 1), flush=True)
                continue
            break
        if res == 'done':
            used = 'CPU (software WebGL)' if (info or st).get('software') else 'GPU'
            print('  renderer: %s (%s)' % ((info or st).get('renderer', '?'), used), flush=True)
            break
        if a.gpu == 'on':
            sys.exit('GPU render failed (%s) and --gpu on forbids the CPU fallback' % res)
        if gpu:
            print('  no usable GPU (%s): falling back to the CPU' % res, flush=True)
            info = None
    srv.shutdown()
    if res != 'done':
        sys.exit('render failed: %s' % res)
    st = info
    first, last, fps = st['first'], st['last'], st.get('fps', 30)
    t_frames = time.time() - t0
    count = last - first + 1
    missing = [i for i in range(first, last + 1) if not os.path.exists(os.path.join(frames, 'f_%04d.png' % i))]
    if missing:                                                    # ffmpeg would silently stop at the first gap
        sys.exit('frames missing after the render: %s%s' % (missing[:10], ' ...' if len(missing) > 10 else ''))

    # ---------------------------------------------------------------- encode: frames + soundtrack + subtitles, one pass
    name, enc_args, enc_gpu = encoders.pick(a.encoder)
    print('encoding with %s (%s)...' % (name, 'GPU' if enc_gpu else 'CPU'), flush=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    off = (first - 1) / fps
    cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-start_number', str(first), '-i', os.path.join(frames, 'f_%04d.png')]
    audio = os.path.join(proj, 'audio', 'soundtrack.wav')
    if os.path.exists(audio) and not a.no_audio:
        cmd += ['-ss', '%.3f' % off, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    vf, cwd = [], None
    cfg = os.path.join(proj, 'captions.json')
    if os.path.exists(cfg) and not a.no_captions:
        ev, style = captions.load_config(cfg)
        ass = captions.write_ass(ev, os.path.splitext(out)[0] + '.ass', style['font'], style['size'], style.get('safe', captions.SAFE))
        cwd = os.path.dirname(ass)
        # subtitles use film time: shift the clock to the first frame's time, then back to zero
        vf = ['setpts=PTS+%.6f/TB' % off, captions.subtitles_filter(os.path.basename(ass)), 'setpts=PTS-STARTPTS']
    if vf:
        cmd += ['-vf', ','.join(vf)]
    cmd += enc_args + ['-pix_fmt', 'yuv420p', '-frames:v', str(count), '-t', '%.3f' % (count / fps), '-movflags', '+faststart', out]
    t1 = time.time()
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode != 0 and enc_gpu:
        print('  %s failed, encoding again on the CPU (libx264)' % name, flush=True)
        name, enc_args, enc_gpu = encoders.pick('cpu')
        cmd = cmd[:cmd.index('-c:v')] + enc_args + cmd[cmd.index('-pix_fmt'):]
        r = subprocess.run(cmd, cwd=cwd)
    if r.returncode != 0:
        sys.exit('ffmpeg failed')
    t_enc = time.time() - t1
    log = {'out': out, 'frames': [first, last], 'fps': fps, 'renderer': st.get('renderer'), 'render': used,
           'ms_per_frame': round(1000 * t_frames / count, 1), 'encoder': name, 'encoder_gpu': enc_gpu,
           'seconds_frames': round(t_frames, 1), 'seconds_encode': round(t_enc, 1),
           'audio': os.path.exists(audio) and not a.no_audio, 'captions': bool(vf)}
    json.dump(log, open(os.path.splitext(out)[0] + '.json', 'w', encoding='utf-8'), indent=1)
    print('done: %d frames (%.1f s) in %.0f s [%s, %s] + encode %.0f s [%s] -> %s'
          % (count, count / fps, t_frames, used, st.get('renderer', '?'), t_enc, name, out), flush=True)


if __name__ == '__main__':
    main()
