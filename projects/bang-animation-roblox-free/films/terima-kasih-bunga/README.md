# Di Kota Ini, Terima Kasih Menumbuhkan Bunga

Film contoh (*example video*) pertama dari skill
[`bang-animation-roblox-free`](../../README.md), dibuat Muse sebagai eksekutor dengan model
Gemini free tier saja. Vertikal 9:16, target 60 detik, narasi Bahasa Indonesia, caption pop 2-3 kata.

**Video contoh:** [`example/terima-kasih-bunga-berhasil.mp4`](example/terima-kasih-bunga-berhasil.mp4)
— 540×960, 10 fps, 60,2 detik, caption pop terbakar, soundtrack AAC.

[![Preview video Terima Kasih Bunga — klik untuk menonton video penuh](example/preview.gif)](example/terima-kasih-bunga-berhasil.mp4)

<video controls width="270" src="https://raw.githubusercontent.com/luthfikreatv-cyber/luthfi-project/main/projects/bang-animation-roblox-free/films/terima-kasih-bunga/example/terima-kasih-bunga-berhasil.mp4"></video>

Klik GIF preview di atas untuk membuka video penuhnya.
Ini video preview hasil render CPU (360×640 di-upscale, tanpa motion blur/toy-realism penuh),
**bukan** render final 1080×1920 30 fps. Render final hanya dibuat setelah preview disetujui user.
Video berhasil ini menggantikan versi gagal sebelumnya (yang prompt TTS-nya ikut terbaca);
file video lama `example/terima-kasih-bunga.mp4` sudah dihapus dari branch `main` pada 2026-12-24
agar tidak tertukar dengan versi gagal, riwayat commit lama tidak di-rewrite.

## Sinopsis

Di kota ini, setiap kali seseorang bilang terima kasih, bunga tumbuh di depan rumahnya. Hanya halaman
Pak Tua yang gersang, dan semua orang menyebutnya orang paling tidak tahu terima kasih. Ternyata
bunga-bunga itu tidak pernah tumbuh sendiri: setiap malam Pak Tua menanamnya untuk orang yang ia
dengar berterima kasih, tapi tidak pernah untuk dirinya sendiri karena tak ada yang berterima kasih
kepadanya. Seluruh kota lalu mengantre berterima kasih di depan rumahnya, halamannya jadi taman
terbesar di kota, dan setiap musim semi seluruh kota bersin bersamaan.

## Alur produksi dengan skill ini

1. User memberi cerita/tema + durasi (di sini: alur cerita dari user, 60 detik, 9:16).
2. Muse mengirim sinopsis 9 beats + script voice-over → **user menyetujui** (gerbang 1).
3. Muse membuat narasi dengan TTS gratis, mengambil word timings, lalu membangun scene three.js
   (14 shot terkunci word timings), SFX sintetis, dan caption.
4. Muse mengirim video preview → **user menyetujui** atau minta perbaikan (gerbang 2).
5. Setelah preview disetujui, Muse me-render MP4 final 1080×1920 30 fps.

## Stack model gratis yang dipakai

| Peran | Model (free tier) | Catatan |
|---|---|---|
| Script | Muse + `gemini-3.5-flash-lite` (tes jalur) | Script final 133 kata disetujui user |
| Narasi (TTS) | `gemini-3.8-flash-tts`, suara Puck | 57,26 detik, digenerate teks-saja tanpa prompt gaya; di mix tempo 0,9559 + pitch +4 semitone agar film ±60 detik dan terdengar narator anak |
| Transkripsi | `gemini-transcribe-1` | Untuk verifikasi isi audio; timing kata masih estimasi (lihat catatan) |
| Gambar/tekstur | — (digambar di kode) | Model gambar berbayar dikeluarkan dari alur |
| Musik/SFX | Sintetis (numpy) | 37 SFX, master −14 LUFS / −1,5 dBTP |

## Perbaikan TTS: prompt tidak boleh masuk ke audio

Pada preview pertama, prompt/instruksi gaya TTS ikut terbaca dengan suara di awal narasi.
Penyebabnya: helper TTS menambahkan instruksi gaya di depan teks narasi, padahal
**Gemini 3.8 TTS membaca field teks secara verbatim** — semua yang ada di teks akan diucapkan.

Cara mencegahnya (sudah diterapkan di helper dan script project):

- Teks yang dikirim ke TTS **hanya** kata-kata yang harus diucapkan, tanpa prompt/instruksi apa pun.
- **Narasi final film ini digenerate teks-saja, tanpa prompt/anotasi gaya apa pun.**
  Setelah user masih mendengar prompt di preview perbaikan pertama, dibuat tes audio satu kalimat
  ("Di kota ini, setiap kali kamu bilang terima kasih, bunga tumbuh di depan rumahmu.", 4,9 detik,
  tanpa `--style`) yang didengar dan disetujui bersih oleh user pada 2026-12-24; narasi penuh lalu
  digenerate ulang dengan cara yang sama persis. Anotasi `speech_metadata` tidak dipakai lagi
  untuk film ini agar tidak ada risiko prompt masuk ke audio render.
- Setelah generate, **verifikasi audio dengan transkripsi** sebelum di-mix/render: transkrip harus
  mulai dari kata pertama script. Narasi film ini terverifikasi mulai dengan
  *"Di kota ini, setiap kali kamu bilang terima kasih, bunga tumbuh di depan rumahmu…"*
  tanpa instruksi apa pun.

## Cara mereproduksi

Lewat Muse: minta film dengan skill `bang-animation-roblox-free`, Muse menjalankan alurnya.

Lokal (butuh `GEMINI_API_KEY` free tier dari <https://aistudio.google.com/apikey>):

```bash
cd projects/bang-animation-roblox-free/films/terima-kasih-bunga

# 1. Narasi TTS gratis (teks saja, tanpa prompt gaya di dalam teks)
python ../../assets/scripts/gemini_free.py tts \
  --text-file narration.txt --voice Puck --out audio/narration.wav

# 2. Word timings (estimasi proporsional; lihat make_words.py)
python make_words.py

# 3. Soundtrack: narasi pitch-up + SFX sintetis, master -14 LUFS
python ../../assets/scripts/soundtrack.py sound.json --out audio/soundtrack.wav

# 4. Preview 540x960 (render CPU 360x640, step 3 frame = 10 fps)
python preview_render.py --step 3
```

Kebutuhan: Python 3 + numpy, ffmpeg, Chrome/Edge/Chromium. Render final 1080×1920 memakai
`../../assets/scripts/render.py` setelah preview disetujui; di CPU tanpa GPU prosesnya jauh lebih lama.

## Berkas

- `narration.txt` — script voice-over final (133 kata), disetujui user 2026-12-24.
- `example/terima-kasih-bunga-berhasil.mp4` — video contoh hasil skill ini (preview 540×960, 10 fps, 60,2 detik).
- `audio/narration.wav` / `audio/soundtrack.wav` — narasi TTS dan soundtrack final mix
  (file audio besar tidak di-commit ke GitHub).
- `audio/words.json` — word timings **estimasi** proporsional di atas segmen bicara hasil
  `ffmpeg silencedetect` (lihat `make_words.py`). Model transkripsi gratis mengembalikan teks
  polos tanpa timing kata, jadi sinkron caption/shot per kata belum presisi.
- `shots.json` — 14 shot terkunci ke word timings.
- `three/scene.js` — scene three.js film ini.
- `sound.json` — konfigurasi soundtrack (tempo, pitch, 37 SFX).
- `captions.json` — caption pop chunk 3 kata, kata kunci kuning.
- `preview/` — video preview + stills untuk persetujuan user.

## Catatan jujur

- Video contoh adalah preview CPU 540×960 10 fps, bukan render final 1080×1920 30 fps.
- Word timings estimasi, bukan hasil transkripsi bertiming.
- Suara narasi dan SFX belum didengar manusia selain user saat menonton preview.
