"""Exported PNG frames (+ soundtrack) -> MP4, and an optional side-by-side comparison.

    python encode.py frames/ --out render/film.mp4 [--audio audio/soundtrack.wav] [--fps 30] [--first 1] [--last 1140]
    python encode.py --compare a.mp4 b.mp4 --labels "BEFORE" "AFTER" --out compare.mp4

Frames are frames/f_NNNN.png as written by serve.py. H.264 yuv420p +faststart (Shorts-ready), on a GPU encoder when
one works here (NVENC / Quick Sync / AMF / VideoToolbox), else libx264 on the CPU (--encoder to choose).
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encoders  # noqa: E402


def font_arg():
    for f in ('C:/Windows/Fonts/segoeuib.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(f):
            return "fontfile='%s':" % f.replace(':', '\\:')
    return ''


ap = argparse.ArgumentParser()
ap.add_argument('frames', nargs='?')
ap.add_argument('--out', required=True)
ap.add_argument('--audio')
ap.add_argument('--fps', type=float, default=30)
ap.add_argument('--first', type=int, default=1)
ap.add_argument('--last', type=int)
ap.add_argument('--compare', nargs=2)
ap.add_argument('--labels', nargs=2, default=['A', 'B'])
ap.add_argument('--encoder', default='auto', help='auto (GPU first, CPU fallback) | cpu | nvenc | qsv | amf | videotoolbox')
a = ap.parse_args()
ENC, ENC_ARGS, ENC_GPU = encoders.pick(a.encoder)
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)

if a.compare:
    F = font_arg()
    lab = lambda i, t, c: ("[%d:v]scale=540:960,pad=540:1020:0:60:color=0x141414,"
                           "drawtext=%stext='%s':fontcolor=%s:fontsize=30:x=(w-tw)/2:y=16[v%d]" % (i, F, t, c, i))
    fc = lab(0, a.labels[0], 'white') + ';' + lab(1, a.labels[1], '0xffd84a') + ';[v0][v1]hstack=inputs=2,format=yuv420p[v]'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', a.compare[0], '-i', a.compare[1], '-filter_complex', fc, '-map', '[v]',
           '-map', '1:a?'] + ENC_ARGS + ['-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', a.out]
    sys.exit(subprocess.run(cmd).returncode)

if not a.frames:
    sys.exit('give the frames folder (or --compare)')
pngs = sorted(f for f in os.listdir(a.frames) if f.startswith('f_') and f.endswith('.png'))
nums = [int(f[2:-4]) for f in pngs]
last = a.last or max(n for n in nums if n >= a.first)
missing = [n for n in range(a.first, last + 1) if n not in set(nums)]
if missing:
    sys.exit('missing frames: %s%s' % (missing[:12], ' ...' if len(missing) > 12 else ''))
count = last - a.first + 1
cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(a.fps), '-start_number', str(a.first),
       '-i', os.path.join(a.frames, 'f_%04d.png')]
if a.audio:
    cmd += ['-i', a.audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
cmd += ['-frames:v', str(count)] + ENC_ARGS + ['-pix_fmt', 'yuv420p', '-movflags', '+faststart']
if a.audio:
    cmd += ['-t', '%.3f' % (count / a.fps)]
cmd.append(a.out)
r = subprocess.run(cmd)
if r.returncode == 0:
    print('%d frames (%.2f s), encoder %s (%s) -> %s' % (count, count / a.fps, ENC, 'GPU' if ENC_GPU else 'CPU', a.out))
sys.exit(r.returncode)
