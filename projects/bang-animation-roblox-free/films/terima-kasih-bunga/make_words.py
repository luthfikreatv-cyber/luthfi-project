#!/usr/bin/env python3
"""Word timings estimasi: distribusi kata proporsional panjang karakter di atas
segmen bicara hasil ffmpeg silencedetect, lalu diskala tempo mix.
Dipakai karena model transkripsi gratis mengembalikan teks polos tanpa timing."""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
TEMPO = 0.9559

def main():
    audio = HERE / "audio/narration.wav"
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
        "-of","csv=p=0",str(audio)],capture_output=True,text=True).stdout)
    err = subprocess.run(["ffmpeg","-i",str(audio),"-af","silencedetect=noise=-35dB:d=0.25",
        "-f","null","-"],capture_output=True,text=True).stderr
    sil = []
    start = None
    for line in err.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m: start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and start is not None:
            sil.append((start, float(m.group(1)))); start = None
    if start is not None: sil.append((start, dur))
    speech, cur = [], 0.0
    for a,b in sil:
        if a > cur: speech.append((cur,a))
        cur = max(cur,b)
    if cur < dur: speech.append((cur,dur))
    words = (HERE/"narration.txt").read_text(encoding="utf-8").split()
    weights = [len(w.strip(".,!?"))+1 for w in words]
    total_speech = sum(b-a for a,b in speech)
    total_w = sum(weights)
    # peta posisi "waktu bicara" -> waktu absolut
    def abs_time(x):
        acc = 0.0
        for a,b in speech:
            if x <= acc + (b-a): return a + (x-acc)
            acc += b-a
        return speech[-1][1]
    out, acc = [], 0.0
    for w, wt in zip(words, weights):
        span = total_speech * wt / total_w
        out.append({"w": w, "s": round(abs_time(acc)/TEMPO,3),
                    "e": round(abs_time(acc+span)/TEMPO,3)})
        acc += span
    (HERE/"audio/words.json").write_text(json.dumps({"words": out, "note": "estimasi proporsional di atas segmen bicara silencedetect, tempo 0.9559; model transkripsi gratis memberi teks polos tanpa timing"},indent=2,ensure_ascii=False),encoding="utf-8")
    print(f"{len(out)} kata, durasi asli {dur:.2f}s, tempo {TEMPO}, film {dur/TEMPO:.2f}s")
    for w in out[::16]: print(w)

if __name__ == "__main__":
    main()
