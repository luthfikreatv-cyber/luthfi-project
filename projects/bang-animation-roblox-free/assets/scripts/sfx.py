"""Cartoon sound effects computed in numpy: no recordings, no sound library, no internet.

    python sfx.py --demo out_dir        renders every sound once to out_dir/<name>.wav (to audition)

Every function returns a mono float array at SR (48 kHz) peaking at 1.0. soundtrack.py places them on frames.
They are synthesized, so they read as "cartoon": fine for kids' shorts, not a replacement for real foley.

Sounds (name -> what it is, good for). The check column is earshot (a local audio model) matching each sound against a
plain description, z >= 3 strong, 2-3 plausible/weak, < 2 no match (2026-12-19). Nobody has listened to them yet.
  alarm(seconds)            twin-bell wind-up alarm clock ringing                       strong (z 3.1)
  slide_whistle(s, f0, f1)  falling (or rising) slide whistle: falls, drops, sinking    strong (z 5.8)
  boing(s, f0)              jaw-harp spring boing: jumps, surprise, bounces             strong (z 3.7)
  bloop(f0)                 bubbly up-glide: passing through a surface, ripples, magic  strong (z 3.1)
  shimmer(s, root)          sparkly arpeggio: a power switching on, magic, glow         strong (z 3.8)
  whoosh(s)                 air swish: fast moves, whip pans, swings                    strong (z 4.0)
  pop(f0)                   bright cartoon pop: buttons, things appearing               strong (z 4.3)
  thud(heavy)               body landing on a floor; reads as a punchy impact / kick    weak as "thud" (z 2.4)
  knock(f0)                 wooden block hit: a door tap, a box, steps on wood (low f0)  reads as "wooden block hit" (z 4.7)
  click()                   small click: a button press; reads as a key / toggle click  weak (z 2.0)
  ding(f0)                  bell / chime: notifications, an idea, a happy ending        plausible (z 2.8)
  rattle()                  metal rattle (a locked door shaking)                        NOT recognised (z 0.7): use sparingly
  clatter()                 small metal object falling and bouncing                     NOT recognised (z 1.4): use sparingly
"""
import argparse
import os
import wave

import numpy as np

SR = 48000


def n_of(s):
    return max(1, int(round(s * SR)))


def t_of(n):
    return np.arange(n) / SR


def norm(y, peak=1.0):
    m = np.abs(y).max()
    return y * (peak / m) if m > 0 else y


def fade(y, a=0.002, b=0.02):
    y = y.copy()
    na, nb = min(len(y), n_of(a)), min(len(y), n_of(b))
    y[:na] *= np.linspace(0, 1, na)
    y[len(y) - nb:] *= np.linspace(1, 0, nb)
    return y


def band(x, lo=None, hi=None, order=2.0):
    """zero-phase band limit in the frequency domain (smooth Butterworth-like edges)"""
    n = len(x)
    X = np.fft.rfft(x, 2 * n)
    f = np.fft.rfftfreq(2 * n, 1 / SR)
    g = np.ones_like(f)
    if hi:
        g /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        g /= np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(X * g)[:n]


def modes(freqs, decays, amps, seconds, rng, spread=0.0):
    """sum of exponentially decaying sines: bells, wood, metal"""
    t = t_of(n_of(seconds))
    y = np.zeros_like(t)
    for f, d, a in zip(freqs, decays, amps):
        f = f * (1 + spread * rng.standard_normal())
        y += a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
    return y


def place(dst, x, t, gain=1.0):
    i = int(round(t * SR))
    if i >= len(dst) or i + len(x) <= 0:
        return
    a, b = max(0, -i), min(len(x), len(dst) - i)
    dst[i + a:i + b] += gain * x[a:b]


def osc_saw(f):
    ph = np.cumsum(f) / SR
    return 2 * (ph - np.floor(ph + 0.5))


def room(y, rt60=0.25, wet=0.08, seed=0):
    """small-room tail: decaying noise convolution"""
    r = np.random.default_rng(seed)
    n = n_of(rt60)
    ir = r.standard_normal(n) * np.exp(-6.9 * t_of(n) / rt60)
    ir = band(ir, 200, 6000)
    tail = np.convolve(y, ir)
    out = np.concatenate([y, np.zeros(n)])
    out[:len(tail)] += wet * norm(tail, np.abs(y).max())
    return out


# ---------------------------------------------------------------- the sounds
def alarm(seconds=1.1, seed=1):
    r = np.random.default_rng(seed)
    y = np.zeros(n_of(seconds + 0.4))
    t, i = 0.0, 0
    while t < seconds - 0.03:
        f0 = 2380.0 if i % 2 == 0 else 2715.0
        b = modes([f0, f0 * 2.32, f0 * 4.1], [0.16, 0.08, 0.04], [1, 0.5, 0.25], 0.4, r, 0.004)
        place(y, b, t, 0.55 + 0.35 * r.uniform())
        t += (1 / 17.0) * (1 + 0.07 * r.standard_normal())
        i += 1
    y = band(y, 700, None)[:n_of(seconds + 0.25)]
    env = np.interp(t_of(len(y)), [0, seconds - 0.02, seconds + 0.25], [1, 1, 0])
    return norm(fade(y * env))


def slide_whistle(seconds=1.1, f0=900.0, f1=290.0, curve=1.1, seed=2):
    r = np.random.default_rng(seed)
    n = n_of(seconds)
    t = t_of(n)
    f = f0 * (f1 / f0) ** ((t / seconds) ** curve)
    f *= 1 + 0.012 * np.sin(2 * np.pi * 5.6 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.10 * np.sin(2 * ph + 0.3) + 0.035 * np.sin(3 * ph + 1.1)
    breath = band(r.standard_normal(n), 1500, 7000)
    env = np.interp(t, [0, 0.035, seconds * 0.7, seconds - 0.07, seconds], [0, 1, 0.85, 0.7, 0])
    y = (tone + 0.05 * norm(breath)) * env
    return norm(fade(room(y, 0.12, 0.05), 0.002, 0.04))


def boing(seconds=0.42, f0=220.0, rise=0.55):
    n = n_of(seconds)
    t = t_of(n)
    f = f0 * (1 + rise * (1 - np.exp(-t / 0.045)))
    wob = np.exp(-t / 0.14)
    f = f * (1 + 0.16 * wob * np.sin(2 * np.pi * 15.0 * t))
    saw = osc_saw(f)
    y = band(saw, 120, 1800) + 0.5 * band(saw, 1800, 4200) * wob
    y *= np.minimum(1, t / 0.003) * np.exp(-t / 0.17)
    return norm(fade(y, 0.001, 0.05))


def bloop(f0=440.0, seconds=0.32):
    n = n_of(seconds)
    t = t_of(n)
    f = f0 * (0.55 + 0.9 * (1 - np.exp(-t / 0.06)))          # quick upward glide
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.minimum(1, t / 0.004) * np.exp(-t / 0.08)
    return norm(fade(room(y, 0.18, 0.06), 0.001, 0.04))


def shimmer(seconds=0.9, root=1046.5, seed=3):
    r = np.random.default_rng(seed)
    y = np.zeros(n_of(seconds + 0.6))
    steps = [1, 5 / 4, 3 / 2, 2, 5 / 2, 3, 4]
    for k in range(int(seconds / 0.045)):
        f = root * steps[k % len(steps)] * (1 + 0.003 * r.standard_normal())
        b = modes([f, f * 2.0, f * 3.01], [0.35, 0.15, 0.08], [1, 0.3, 0.12], 0.6, r)
        place(y, b, k * 0.045, 0.4 + 0.6 * (k / (seconds / 0.045)))
    y *= 1 + 0.25 * np.sin(2 * np.pi * 9 * t_of(len(y)))
    return norm(fade(band(y, 600, None), 0.002, 0.2))


def thud(heavy=1.0, seed=4):
    r = np.random.default_rng(seed)
    s = 0.45
    n = n_of(s)
    t = t_of(n)
    f = 45 + 85 * np.exp(-t / 0.05)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.09 * heavy))
    slap = band(r.standard_normal(n), 150, 2500) * np.exp(-t / 0.012)
    wood = modes([180, 320, 560], [0.06, 0.04, 0.025], [1, 0.6, 0.35], s, r, 0.03)
    y = body + 0.35 * slap + 0.25 * wood
    return norm(fade(room(y, 0.25, 0.06), 0.0005, 0.08))


def knock(f0=300.0, seed=5):
    r = np.random.default_rng(seed)
    s = 0.25
    t = t_of(n_of(s))
    res = modes([f0, f0 * 1.92, f0 * 3.1, f0 * 4.6], [0.05, 0.03, 0.018, 0.01], [1, 0.6, 0.35, 0.2], s, r, 0.02)
    click = band(r.standard_normal(len(t)), 1500, 8000) * np.exp(-t / 0.002)
    return norm(fade(room(res + 0.3 * click, 0.2, 0.05), 0.0003, 0.05))


def whoosh(seconds=0.45, bright=1.0, seed=7):
    """noise through bands whose mix sweeps up then down, peaking at 40% of the length"""
    r = np.random.default_rng(seed)
    n = n_of(seconds)
    t = t_of(n) / seconds
    noise = r.standard_normal(n)
    bands = [(150, 500), (500, 1200), (1200, 2800), (2800, 6500 * bright)]
    sweep = np.clip(1 - np.abs(t - 0.4) / 0.6, 0, 1)
    y = np.zeros(n)
    for k, (lo, hi) in enumerate(bands):
        w = np.clip(sweep * len(bands) - k + 0.5, 0, 1)
        y += band(noise, lo, hi) * w
    env = np.interp(t, [0, 0.4, 1], [0, 1, 0]) ** 1.5
    return norm(fade(y * env, 0.005, 0.03))


def pop(f0=880.0):
    s = 0.12
    t = t_of(n_of(s))
    f = f0 * (0.6 + 0.6 * (1 - np.exp(-t / 0.012)))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.002) * np.exp(-t / 0.03)
    return norm(fade(y, 0.0005, 0.02))


def click(seed=8):
    r = np.random.default_rng(seed)
    s = 0.06
    t = t_of(n_of(s))
    y = band(r.standard_normal(len(t)), 2000, 9000) * np.exp(-t / 0.0025) + 0.5 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.008)
    return norm(fade(y, 0.0002, 0.01))


def ding(f0=1318.5, seconds=1.4, seed=9):
    r = np.random.default_rng(seed)
    y = modes([f0, f0 * 2.76, f0 * 5.40, f0 * 8.93], [0.9, 0.35, 0.15, 0.07], [1, 0.45, 0.2, 0.08], seconds, r)
    t = t_of(len(y))
    y *= np.minimum(1, t / 0.001)
    return norm(fade(y, 0.0005, 0.1))


def metal(r, n=26, lo=1400, hi=9500, decay=0.03, seconds=0.3):
    """a clink: many inharmonic partials with short decays (reads as metal, not as a bell)"""
    f = np.sort(r.uniform(lo, hi, n))
    d = decay * r.uniform(0.3, 1.0, n) * (lo / f) ** 0.4
    a = r.uniform(0.3, 1.0, n) * (lo / f) ** 0.5
    t = t_of(n_of(seconds))
    noise = band(r.standard_normal(len(t)), 2500, 12000) * np.exp(-t / 0.003)
    return modes(f, d, a, seconds, r) + 0.6 * norm(noise)


def rattle(seed=10):
    r = np.random.default_rng(seed)
    y = np.zeros(n_of(0.7))
    for t, a in ((0.0, 1.0), (0.09, 0.8), (0.17, 0.65), (0.26, 0.45), (0.33, 0.3), (0.39, 0.18)):
        for j in range(2 + int(r.uniform() < 0.5)):
            place(y, metal(r, decay=0.02), t + j * r.uniform(0.004, 0.012), a * (1 if j == 0 else 0.5))
        place(y, modes([165, 255, 410], [0.03, 0.02, 0.012], [1, 0.6, 0.3], 0.12, r), t, 0.35 * a)
    return norm(fade(room(y, 0.2, 0.06), 0.001, 0.05))


def clatter(light=False, seed=11):
    r = np.random.default_rng(seed)
    hits = ((0.0, 0.5), (0.03, 0.25)) if light else ((0.0, 1.0), (0.017, 0.45), (0.045, 0.7), (0.07, 0.3), (0.105, 0.5),
                                                       (0.13, 0.2), (0.17, 0.3), (0.2, 0.12))
    y = np.zeros(n_of(0.6))
    for t, a in hits:
        place(y, metal(r, decay=0.05 if t == 0 else 0.03, lo=1200, seconds=0.35), t, a)
    return norm(fade(room(y, 0.25, 0.06), 0.0005, 0.06))


SOUNDS = {k: v for k, v in globals().items() if k in (
    'alarm', 'slide_whistle', 'boing', 'bloop', 'shimmer', 'thud', 'knock', 'whoosh', 'pop', 'click', 'ding',
    'rattle', 'clatter')}


def write_wav(path, y, sr=SR):
    """mono (n,) or stereo (n, 2) float -> 16-bit WAV"""
    y = np.asarray(y, np.float64)
    if y.ndim == 1:
        y = y[:, None]
    pcm = (np.clip(y, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(y.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--demo', required=True, help='folder for one WAV per sound')
    a = ap.parse_args()
    os.makedirs(a.demo, exist_ok=True)
    for name, fn in SOUNDS.items():
        y = 0.7 * fn()
        write_wav(os.path.join(a.demo, name + '.wav'), y)
        print('%-14s %.2f s' % (name, len(y) / SR))
