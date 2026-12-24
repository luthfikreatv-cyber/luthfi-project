#!/usr/bin/env python3
"""Gemini free-tier helper for bang-animation-roblox-free (stdlib only).

Roles (see ../../models.free.json):
  script      theme -> synopsis + voice-over script (text model)
  tts         narration text -> WAV (TTS model)
  transcribe  narration audio -> word timings JSON (transcribe model)

Reads GEMINI_API_KEY from the environment. Never hard-code or commit a key.
Use --dry-run to print the request shape without calling the API.
"""
import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

BASE = "https://generativelanguage.googleapis.com/v1beta"
DEFAULTS = {
    "script": "gemini-3.8-flash",
    "tts": "gemini-3.8-flash-tts",
    "transcribe": "gemini-transcribe-1",
}


def api_key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("GEMINI_API_KEY belum diset. Buat key free tier di "
                 "https://aistudio.google.com/apikey lalu export GEMINI_API_KEY=...")
    return key


def generate(model, body, dry_run=False):
    url = f"{BASE}/models/{model}:generateContent"
    if dry_run:
        safe = json.loads(json.dumps(body))
        for part in safe.get("contents", [{}])[0].get("parts", []):
            if "inlineData" in part:
                part["inlineData"]["data"] = "<base64 omitted>"
        print(json.dumps({"dry_run": True, "url": url, "body": safe}, indent=2))
        return None
    request = urllib.request.Request(
        url, data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key()})
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:1000]
        sys.exit(f"Gemini API error {error.code}: {detail}\n"
                 "Bila 429, kuota free tier habis: pakai fallback gratis di models.free.json atau tunggu reset.")


def first_parts(result):
    candidates = result.get("candidates") or []
    if not candidates:
        sys.exit(f"Respons Gemini kosong: {json.dumps(result)[:1000]}")
    return candidates[0].get("content", {}).get("parts", [])


def cmd_script(args):
    prompt = (
        "Kamu membantu membuat animasi anak 3D gaya blocky, format 'Di kota ini, ...' "
        f"(satu aturan aneh, montage akibatnya, masalah, twist, callback, lelucon). "
        f"Tema: {args.theme}. Durasi target: {args.seconds} detik. "
        "Keluarkan dua bagian: (1) SINOPSIS singkat: judul, 9 beats, karakter, set; "
        "(2) SCRIPT VOICE-OVER: hanya kata yang diucapkan, satu kalimat per baris, "
        "sekitar 2.8 kata per detik, bahasa Indonesia kecuali diminta lain. "
        "Cerita dan karakter harus original."
    )
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    result = generate(args.model, body, args.dry_run)
    if result is None:
        return
    text = "".join(p.get("text", "") for p in first_parts(result))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Ditulis ke {args.out}")
    else:
        print(text)


def cmd_tts(args):
    # PERINGATAN: Gemini 3.8 TTS membaca field teks verbatim. Jangan pernah
    # menambahkan instruksi gaya/prompt ke teks narasi, karena akan ikut
    # terbaca dengan suara (terjadi 2026-12-24). Gaya penyampaian hanya lewat
    # anotasi speech_metadata di Interactions API, bukan di dalam teks.
    text = Path(args.text_file).read_text(encoding="utf-8") if args.text_file else args.text
    if not text or not text.strip():
        sys.exit("Teks narasi kosong. Pakai --text atau --text-file.")
    body = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": args.voice}}},
        },
    }
    result = generate(args.model, body, args.dry_run)
    if result is None:
        return
    audio = None
    for part in first_parts(result):
        if "inlineData" in part:
            audio = part["inlineData"]
            break
    if not audio:
        sys.exit("Respons TTS tidak berisi audio.")
    raw = base64.b64decode(audio["data"])
    mime = audio.get("mimeType", "")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if "wav" in mime or raw[:4] == b"RIFF":
        out.write_bytes(raw)
    else:  # raw PCM16 mono; rate from mime like audio/L16;codec=pcm;rate=24000
        rate = 24000
        for token in mime.split(";"):
            if token.strip().startswith("rate="):
                rate = int(token.strip().split("=", 1)[1])
        with wave.open(str(out), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(rate)
            wav.writeframes(raw)
    print(f"Narasi ditulis ke {out} ({mime or 'pcm'})")


def cmd_transcribe(args):
    path = Path(args.audio)
    mime = mimetypes.guess_type(path.name)[0] or "audio/wav"
    prompt = ("Transcribe this narration and return ONLY a JSON array of word timings: "
              '[{"word": "...", "start": 0.00, "end": 0.00}, ...] with seconds from the start. '
              "Keep the exact spoken words and spelling.")
    body = {"contents": [{"parts": [
        {"text": prompt},
        {"inlineData": {"mimeType": mime,
                        "data": base64.b64encode(path.read_bytes()).decode()}},
    ]}]}
    result = generate(args.model, body, args.dry_run)
    if result is None:
        return
    text = "".join(p.get("text", "") for p in first_parts(result)).strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    words = json.loads(text)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(words, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(words)} word timings ditulis ke {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("script", help="Tema -> sinopsis + script voice-over")
    p.add_argument("--theme", required=True)
    p.add_argument("--seconds", type=int, default=60)
    p.add_argument("--model", default=DEFAULTS["script"])
    p.add_argument("--out")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_script)

    p = sub.add_parser("tts", help="Teks narasi -> WAV")
    p.add_argument("--text")
    p.add_argument("--text-file")
    p.add_argument("--voice", default="Puck")
    p.add_argument("--model", default=DEFAULTS["tts"])
    p.add_argument("--out", default="audio/narration.wav")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_tts)

    p = sub.add_parser("transcribe", help="Audio narasi -> JSON word timings")
    p.add_argument("--audio", required=True)
    p.add_argument("--model", default=DEFAULTS["transcribe"])
    p.add_argument("--out", default="audio/words.json")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_transcribe)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
