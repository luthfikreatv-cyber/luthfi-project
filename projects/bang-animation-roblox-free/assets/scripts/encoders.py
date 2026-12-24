"""Video encoder choice: a GPU encoder when the machine has one that works, otherwise libx264 on the CPU.

    python encoders.py            prints what this machine can use

Order tried with 'auto': NVIDIA NVENC, Intel Quick Sync, AMD AMF, Apple VideoToolbox, then libx264 (CPU).
Each candidate is tested with a tiny real encode, because ffmpeg lists encoders the hardware may not have.
"""
import subprocess
import sys

ARGS = {
    'nvenc': ['-c:v', 'h264_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-profile:v', 'high'],
    'qsv': ['-c:v', 'h264_qsv', '-global_quality', '20'],
    'amf': ['-c:v', 'h264_amf', '-quality', 'quality', '-rc', 'cqp', '-qp_i', '18', '-qp_p', '20'],
    'videotoolbox': ['-c:v', 'h264_videotoolbox', '-q:v', '65'],
    'x264': ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium'],
}
ORDER = ['nvenc', 'qsv', 'amf', 'videotoolbox', 'x264']


def works(name):
    cmd = ['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=1080x1920:r=30:d=0.2', '-frames:v', '4',
           '-pix_fmt', 'yuv420p'] + ARGS[name] + ['-f', 'null', '-']
    try:
        return subprocess.run(cmd, capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def pick(mode='auto'):
    """mode: 'auto' (GPU first, CPU fallback), 'cpu' / 'x264', or one name from ORDER. Returns (name, args, is_gpu)."""
    if mode in ('cpu', 'x264'):
        return 'x264', ARGS['x264'], False
    if mode != 'auto':
        if mode not in ARGS:
            raise SystemExit('unknown encoder %r (one of: auto, cpu, %s)' % (mode, ', '.join(ORDER)))
        if works(mode):
            return mode, ARGS[mode], mode != 'x264'
        print('encoder %s does not work here, falling back to the CPU (libx264)' % mode, flush=True)
        return 'x264', ARGS['x264'], False
    for name in ORDER[:-1]:
        if works(name):
            return name, ARGS[name], True
    return 'x264', ARGS['x264'], False


if __name__ == '__main__':
    for n in ORDER:
        print('%-13s %s' % (n, 'works' if works(n) else '-'))
    print('auto ->', pick(sys.argv[1] if len(sys.argv) > 1 else 'auto')[0])
