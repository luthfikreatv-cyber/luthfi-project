"""Soundtrack mixer: narration (optionally pitched up to a kid voice) + optional music + code-made SFX placed on
frames -> one mastered WAV.

    python soundtrack.py sound.json --out audio/soundtrack.wav [--stems audio/stems]

Needs numpy and ffmpeg (decodes the narration/music, masters to -14 LUFS, true peak -1.5 dBTP).

sound.json (paths relative to the JSON file; times as seconds "t" or film frames "f", frame 1 = 0.00 s):
{
  "fps": 30, "duration": 38.0,
  "vo":    [{"file": "audio/narration.mp3", "t": 0.0, "pitch": 4, "tempo": 1.0}],     pitch = semitones up, same length;
                                                                                         tempo 1.08 = 8% faster (scale word times by 1/tempo)
  "music": {"file": "audio/music.mp3", "t": 2.1, "from": 0.0, "gain_db": -15.5, "duck_db": -5,
            "fade_in": 0.0, "fade_out": 1.5, "loop": false,
            "ride": [[0, 0], [20.4, 0], [20.9, -5], [37.7, 0], [38.0, -30]]},          optional, the user's own track;
                                                                                         from = seconds into the track,
                                                                                         ride = [time, dB]
  "sfx": [
    {"f": 1,  "sound": "alarm", "args": {"seconds": 1.1}, "peak_db": -27, "pan": 0.12, "align": "start"},
    {"f": 66, "sound": "slide_whistle", "args": {"seconds": 1.1, "f0": 900, "f1": 290}, "peak_db": -23, "align": "start"},
    {"f": 102, "sound": "thud", "peak_db": -8},
    {"f": 69, "sound": "bloop", "args": {"f0": 440}, "peak_db": -16}
  ]
}
align: "onset" (default: the attack lands on the frame), "peak" (loudest point on the frame: whooshes),
"start" (the file starts on the frame: long sounds), "end" (the sound ends on the frame: risers).
peak_db is the sample peak of that effect before mastering: -8 for a big landing, -15 to -20 for ordinary
hits, -24 to -32 for small details. pan -1 (left) .. 1 (right).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx  # noqa: E402

SR = sfx.SR


_RUBBERBAND = None


def has_rubberband():
    global _RUBBERBAND
    if _RUBBERBAND is None:
        out = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
        _RUBBERBAND = ' rubberband ' in out
    return _RUBBERBAND


def pitch_filter(semitones):
    """raise (or lower) the pitch without changing the length, so word timings and frames stay valid.
    Formants move with the pitch on purpose: that is what makes an adult TTS voice sound like a kid."""
    r = 2 ** (semitones / 12.0)
    if has_rubberband():
        return 'rubberband=pitch=%.6f:pitchq=quality' % r
    return 'aresample=%d,asetrate=%d,aresample=%d,atempo=%.6f' % (SR, round(SR * r), SR, 1 / r)   # any input rate


def load(path, pitch=0.0, tempo=1.0):
    """tempo > 1 speeds the narration up without changing its pitch (atempo is linear: word times divide by tempo)"""
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    af = ([pitch_filter(pitch)] if pitch else []) + (['atempo=%.6f' % tempo] if tempo != 1.0 else [])
    if af:
        cmd += ['-af', ','.join(af)]
    raw = subprocess.run(cmd + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def onset(x, db=-24.0):
    env = np.convolve(np.abs(x), np.ones(240) / 240, mode='same')
    idx = np.nonzero(env > env.max() * 10 ** (db / 20))[0]
    return idx[0] / SR if len(idx) else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--out', required=True)
    ap.add_argument('--stems', default=None)
    ap.add_argument('--lufs', type=float, default=-14.0)
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.spec))
    S = json.load(open(a.spec, encoding='utf-8'))
    fps = S.get('fps', 30)
    N = int(S['duration'] * SR)
    when = lambda c: c['t'] if 't' in c else (c['f'] - 1) / fps
    path = lambda p: p if os.path.isabs(p) else os.path.join(base, p)

    vo = np.zeros((N, 2))
    for v in S.get('vo', []):
        x = load(path(v['file']), v.get('pitch', 0), v.get('tempo', 1.0)) * 10 ** (v.get('gain_db', 0) / 20)
        for ch in range(2):
            sfx.place(vo[:, ch], x[:, ch], when(v))

    fx = np.zeros((N, 2))
    log = []
    for c in S.get('sfx', []):
        if c['sound'] not in sfx.SOUNDS:
            sys.exit('unknown sound %r (one of: %s)' % (c['sound'], ', '.join(sfx.SOUNDS)))
        x = sfx.SOUNDS[c['sound']](**c.get('args', {})) * 10 ** (c.get('peak_db', -18) / 20)
        t, al = when(c), c.get('align', 'onset')
        t0 = {'onset': t - onset(x) - 0.008, 'peak': t - np.argmax(np.abs(x)) / SR, 'start': t, 'end': t - len(x) / SR}[al]
        pan = float(c.get('pan', 0.0))
        gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)   # equal-power pan
        sfx.place(fx[:, 0], x * gl * np.sqrt(2), t0)
        sfx.place(fx[:, 1], x * gr * np.sqrt(2), t0)
        log.append('%6.2fs %-14s %s %+.0f dB pan %+.2f' % (t, c['sound'], al, c.get('peak_db', -18), pan))

    mus = np.zeros((N, 2))
    m = S.get('music')
    if m:
        x = load(path(m['file']))
        x = x[int(m.get('from', 0.0) * SR):]                          # start this many seconds into the track
        need = N - int(when(m) * SR)
        if m.get('loop') and 0 < len(x) < need:
            x = np.concatenate([x] * (need // len(x) + 1))
        x = x[:max(0, need)].copy()
        fi, fo = int(m.get('fade_in', 0.0) * SR), int(m.get('fade_out', 1.5) * SR)
        if fi and len(x) > fi:
            x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if fo and len(x) > fo:
            x[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
        for ch in range(2):
            sfx.place(mus[:, ch], x[:, ch], when(m))
        t = np.arange(N) / SR
        ride = np.interp(t, *zip(*m['ride'])) if m.get('ride') else np.zeros(N)
        # duck under the voice: duck_db while the narration is active (40 ms attack, 350 ms release)
        ve = np.sqrt(np.convolve(vo.mean(1) ** 2, np.ones(1440) / 1440, mode='same'))
        active = (20 * np.log10(ve + 1e-9) > -38).astype(float)
        duck = np.zeros(N)
        att, rel, g = np.exp(-1 / (0.04 * SR)), np.exp(-1 / (0.35 * SR)), 0.0
        for i in range(0, N, 48):
            tgt = m.get('duck_db', -5.0) * active[i]
            g = tgt + (g - tgt) * (att if tgt < g else rel) ** 48
            duck[i:i + 48] = g
        mus *= (10 ** ((m.get('gain_db', -15.5) + ride + duck) / 20))[:, None]

    pre = vo + mus + fx
    if a.stems:
        os.makedirs(a.stems, exist_ok=True)
        for name, y in (('vo', vo), ('music', mus), ('sfx', fx), ('premaster', pre)):
            sfx.write_wav(os.path.join(a.stems, name + '.wav'), y / max(1.0, np.abs(pre).max()))
    tmp = a.out + '.pre.wav'
    sfx.write_wav(tmp, pre / max(1.0, np.abs(pre).max() / 0.98))
    # two-pass loudness normalisation to the delivery target
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af',
                           'loudnorm=I=%g:TP=-1.5:LRA=11:print_format=json' % a.lufs, '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    js = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
    af = ('loudnorm=I=%g:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:'
          'offset=%s:linear=true' % (a.lufs, js['input_i'], js['input_tp'], js['input_lra'], js['input_thresh'],
                                     js['target_offset']))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR), a.out], check=True)
    os.remove(tmp)
    print('\n'.join(log))
    print('%d effects | input %.1f LUFS -> %s' % (len(log), float(js['input_i']), a.out))


if __name__ == '__main__':
    main()
