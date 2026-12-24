# Bang Animation Roblox Free

Animasi 3D kids shorts gaya blocky avatar (vertikal 9:16, 30–90 detik) yang dibangun dari kode di
three.js, **dirombak agar Muse menjadi eksekutornya dan semua model AI yang dipakai adalah model
gratis (Gemini free tier)**.

> Hasil rombakan dari [bangtutorial/bang-animation-roblox](https://github.com/bangtutorial/bang-animation-roblox)
> karya Bang Tutorial, lisensi MIT (lihat `LICENSE`). Engine three.js, starter scene, dan referensi
> animasi berasal dari repo upstream tersebut; alur kerja, stack model, dan eksekutornya diubah di sini.

## Apa yang dirombak

| Bagian | Upstream | Versi ini |
|---|---|---|
| Eksekutor | Skill/plugin Claude Code | **Muse** end-to-end (lihat `EXECUTOR.md`) |
| Sinopsis & script | Agent host | Muse dibantu `gemini-3.8-flash` (free tier) |
| Narasi (TTS) | User generate di ElevenLabs/TTS sendiri lalu kirim audio | Muse generate via `gemini-3.8-flash-tts` (free tier); rekaman user tetap bisa |
| Word timings | `openai-whisper` lokal | `gemini-transcribe-1` (free tier); whisper lokal jadi fallback |
| Gambar/tekstur | Digambar di kode, image model opsional via konektor | Tetap digambar di kode; model gambar dikeluarkan (Nano Banana berbayar) |
| Musik | File user / konektor opsional | File user atau bed sintetis; model musik dikeluarkan (Lyria berbayar) |
| Konektor berbayar | Higgsfield/ElevenLabs opsional | **Dikeluarkan dari alur** |

## Stack model gratis

Konfigurasi lengkap ada di [`models.free.json`](models.free.json). Ringkasnya:

- **Script:** `gemini-3.8-flash` → fallback `gemini-3.6-flash`, `gemini-3.5-flash-lite`
- **TTS:** `gemini-3.8-flash-tts` → fallback `gemini-2.5-flash-preview-tts`
- **Transkripsi:** `gemini-transcribe-1` → fallback `gemini-3.5-transcribe`

Status free tier dicek dari halaman harga resmi Gemini API
(<https://ai.google.dev/gemini-api/docs/pricing>) pada 24 Desember 2026. Kuota free tier terbatas;
bila habis, alurnya turun ke fallback gratis berikutnya atau menunggu reset — tidak pindah ke berbayar
tanpa persetujuan. Perlu diingat: pada free tier, konten dapat digunakan Google untuk meningkatkan
produknya, jadi jangan kirim data sensitif lewat jalur ini.

## Alur kerja

1. User memberi tema + durasi ke Muse.
2. Muse mengirim sinopsis singkat → **user menyetujui**.
3. Muse menulis script voice-over dan membuat narasi dengan TTS gratis.
4. Muse mengambil word timings, membangun scene, animasi, SFX, dan caption.
5. Muse mengirim link preview HTML → **user menyetujui** atau minta perbaikan.
6. Muse me-render MP4 dan mengirim hasilnya.

Detail instruksi eksekutor: [`EXECUTOR.md`](EXECUTOR.md). Aturan animasi: [`SKILL.md`](SKILL.md)
dan folder `references/`.

## Cara pakai

Lewat Muse (utama): cukup minta, misalnya *"Buatkan animasi blocky 60 detik tentang kota yang
bayangannya pergi ke sekolah."* Muse menjalankan alur di atas memakai koneksi Gemini yang sudah
terhubung.

Lokal (opsional): script model gratisnya stdlib-only dan membaca key dari environment:

```bash
export GEMINI_API_KEY=...   # key free tier dari https://aistudio.google.com/apikey
python assets/scripts/gemini_free.py script --theme "kota yang bayangannya pergi ke sekolah" --seconds 60
python assets/scripts/gemini_free.py tts --text-file narration.txt --out audio/narration.wav
python assets/scripts/gemini_free.py transcribe --audio audio/narration.wav --out audio/words.json
python assets/scripts/gemini_free.py script --theme "tes" --dry-run   # tanpa key, tanpa panggilan API
```

Preview dan render memakai starter three.js di `assets/starter/` dan script di `assets/scripts/`
(`serve.py`, `render.py`, `soundtrack.py`, `captions.py`, `sfx.py`). Kebutuhan: Python 3 + numpy,
ffmpeg, Chrome/Edge/Chromium. GPU membuat render jauh lebih cepat; tanpa GPU otomatis fallback CPU.

## Video contoh

Film pertama hasil skill ini: **"Di Kota Ini, Terima Kasih Menumbuhkan Bunga"** (60 detik, 9:16,
narasi Bahasa Indonesia). Video contoh dan dokumentasi produksinya ada di
[`films/terima-kasih-bunga/`](films/terima-kasih-bunga/), videonya di
[`films/terima-kasih-bunga/example/terima-kasih-bunga-berhasil.mp4`](films/terima-kasih-bunga/example/terima-kasih-bunga-berhasil.mp4)
(preview 540×960, 10 fps; render final 1080×1920 setelah preview disetujui user).

[![Preview video Terima Kasih Bunga — klik untuk menonton video penuh](films/terima-kasih-bunga/example/preview.gif)](films/terima-kasih-bunga/example/terima-kasih-bunga-berhasil.mp4)

<video controls width="270" src="https://raw.githubusercontent.com/luthfikreatv-cyber/luthfi-project/main/projects/bang-animation-roblox-free/films/terima-kasih-bunga/example/terima-kasih-bunga-berhasil.mp4"></video>

Klik GIF preview di atas untuk membuka video penuhnya.
Pada 2026-12-24 tekstur film contoh ini ditingkatkan atas permintaan user: generator
tekstur kode baru (rumput, tanah kering, aspal, paving, stucco, kelopak/daun, topi
jerami, karung goni), resolusi tekstur karakter naik, dan lapisan toy-realism cinematic
(relief, refleksi langit, gloss, depth of field, haze) + GTAO ringan kini aktif di
preview (render internal 450×800 → 540×960 10 fps, audio/caption tidak diubah).
Detail dan still perbandingan sebelum/sesudah ada di README film tersebut.

Catatan penting dari produksi film ini: Gemini 3.8 TTS membaca teks secara verbatim, jadi
prompt/instruksi gaya tidak boleh ikut terkirim — narasi final film contoh ini digenerate
**teks-saja tanpa prompt gaya apa pun** (setelah tes audio satu kalimat didengar dan disetujui
bersih oleh user pada 2026-12-24), dan audio hasil generate diverifikasi dengan transkripsi
sebelum di-render. Detailnya di README film tersebut.

## Struktur

```
EXECUTOR.md        instruksi Muse sebagai eksekutor
SKILL.md           aturan animasi (dirombak dari upstream)
models.free.json   konfigurasi model Gemini free tier
references/        script, karakter, set & lighting, animasi, sound, render
assets/starter/    proyek three.js (player, scene contoh, lib)
assets/scripts/    gemini_free.py + render/soundtrack/captions/sfx/word_times
LICENSE            MIT, atribusi upstream dipertahankan
```

## Bukan afiliasi

"Roblox" pada nama hanya menggambarkan gaya avatar blocky. Project ini tidak berafiliasi dengan
Roblox Corporation dan tidak memakai aset, nama, logo, atau suara Roblox. Karakter dan cerita yang
dibuat harus original.

## Lisensi

MIT. © 2026 Bang Tutorial untuk kode upstream; rombakan di folder ini mengikuti lisensi yang sama.
three.js disertakan dengan lisensi MIT-nya sendiri, font Bangers dengan SIL OFL 1.1.
