# Di Kota Ini, Terima Kasih Menumbuhkan Bunga

Film pertama `bang-animation-roblox-free`, dibuat Muse sebagai eksekutor dengan model Gemini free tier saja.
Vertikal 9:16, 30 fps, target 60 detik, narasi Bahasa Indonesia, caption pop 2-3 kata.

## Cerita

Di kota ini, setiap kali seseorang bilang terima kasih, bunga tumbuh di depan rumahnya. Hanya halaman
Pak Tua yang gersang. Ternyata bunga-bunga itu tidak pernah tumbuh sendiri: setiap malam Pak Tua
menanamnya untuk orang yang ia dengar berterima kasih, tapi tidak pernah untuk dirinya sendiri karena
tak ada yang berterima kasih kepadanya. Seluruh kota lalu mengantre berterima kasih, halamannya jadi
taman terbesar di kota, dan setiap musim semi seluruh kota bersin bersamaan.

## Berkas

- `narration.txt` — script voice-over final (133 kata), disetujui user 2026-12-24.
- `audio/narration.wav` — narasi TTS `gemini-3.8-flash-tts` (free tier), suara Puck, 67,34 detik;
  di mix dipercepat tempo 1,12 dan pitch +4 semitone sehingga film ±60,1 detik.
- `audio/words.json` — word timings **estimasi** proporsional di atas segmen bicara hasil
  `ffmpeg silencedetect` (lihat `make_words.py`). Model transkripsi gratis
  (`gemini-transcribe-1`, `gemini-3.5-transcribe`) mengembalikan teks polos tanpa timing, jadi
  timing kata belum presisi per kata; shot dan caption terkunci ke estimasi ini.
- `shots.json` — 14 shot terkunci ke word timings.
- `three/scene.js` — scene three.js film ini (salinan `assets/starter` + scene baru).
- `sound.json` / `audio/soundtrack.wav` — narasi pitch-up + 37 SFX sintetis, master -14 LUFS.
- `captions.json` — caption pop chunk 3 kata, kata kunci kuning.
- `preview/` — video preview resolusi rendah + stills untuk persetujuan user (gerbang 2).
  MP4 final 1080x1920 hanya di-render setelah preview disetujui.

## Catatan jujur

- Suara narasi dan SFX belum didengar manusia; penilaian akhir ada di preview.
- Word timings estimasi, bukan hasil transkripsi bertiming.
- Render preview memakai Chromium headless CPU (SwiftShader) di VM Muse, bukan GPU.
