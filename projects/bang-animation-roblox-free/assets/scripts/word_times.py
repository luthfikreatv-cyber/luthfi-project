"""Word timings of a narration file (the user's TTS export or own recording), for shot planning and captions.

    python word_times.py narration.mp3 --out audio/words.json [--model small.en] [--language en]

Writes {"duration": 58.4, "words": [{"w": "A", "s": 0.31, "e": 0.42}, ...]} (seconds).
Needs `pip install openai-whisper` and ffmpeg. Read the result against the script: fix a misheard word in the JSON by
hand (keep its times) before planning shots on it.
"""
import argparse
import json
import subprocess

ap = argparse.ArgumentParser()
ap.add_argument('audio')
ap.add_argument('--out', default='words.json')
ap.add_argument('--model', default='small.en')
ap.add_argument('--language', default='en')
a = ap.parse_args()

import whisper  # noqa: E402  (slow import, after argument errors)

res = whisper.load_model(a.model).transcribe(a.audio, word_timestamps=True, language=a.language)
words = [{'w': w['word'].strip(), 's': round(w['start'], 2), 'e': round(w['end'], 2)}
         for seg in res['segments'] for w in seg['words'] if w['word'].strip()]
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.audio],
                           capture_output=True, text=True).stdout.strip())
json.dump({'duration': round(dur, 2), 'words': words}, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('%d words, %.2f s -> %s' % (len(words), dur, a.out))
print(' '.join('%s@%.1f' % (w['w'], w['s']) for w in words))
