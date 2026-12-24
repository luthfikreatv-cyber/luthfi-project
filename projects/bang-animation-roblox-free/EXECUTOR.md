# EXECUTOR.md — Muse sebagai eksekutor

Dokumen ini adalah instruksi kerja untuk Muse saat menjalankan project ini. User cukup memberi tema;
Muse yang mengeksekusi seluruh alur dengan model gratis saja.

## Prinsip

- **Eksekutor: Muse.** Bukan Claude Code, bukan plugin. Muse menulis/mengedit kode scene, menjalankan
  script, membuka preview, dan me-render MP4 di workspace-nya.
- **Model gratis saja.** Semua panggilan model memakai Gemini free tier sesuai `models.free.json`.
  Bila kuota gratis habis: turun ke fallback gratis berikutnya, tunggu reset, atau minta rekaman/file
  dari user. Jangan pernah pindah ke model/konektor berbayar tanpa persetujuan eksplisit user.
- **Dua gerbang persetujuan user:** (1) sinopsis, (2) preview sebelum render MP4. Di luar itu Muse
  jalan sendiri dan melaporkan hasil.
- **Originalitas:** karakter, cerita, dan premis selalu baru. Tanpa nama, logo, UI, suara, atau aset
  Roblox; "blocky" hanya soal proporsi avatar. Jangan meniru video/channel lain.

## Alur eksekusi

| # | Siapa | Langkah | Output |
|---|---|---|---|
| 1 | User | Memberi tema + durasi (mis. "anak yang bisa menghentikan waktu, 40 detik") | — |
| 2 | Muse | Sinopsis singkat: judul, format, 9 beats, karakter, set, estimasi durasi. Boleh dibantu `gemini_free.py script`, hasil akhir tanggung jawab Muse (`references/script.md`) | Sinopsis |
| 3 | User | **Persetujuan 1:** OK atau minta perubahan sinopsis | — |
| 4 | Muse | Script voice-over (hanya kata yang diucapkan), lalu narasi via TTS gratis: `python assets/scripts/gemini_free.py tts --text-file narration.txt --out audio/narration.wav` | `narration.txt`, `audio/narration.wav` |
| 5 | Muse | Word timings: `python assets/scripts/gemini_free.py transcribe --audio audio/narration.wav --out audio/words.json` (fallback lokal `word_times.py`) | `audio/words.json` |
| 6 | Muse | Bangun film: shot list terkunci ke word timings, cast lineup, set + lampu, animasi per shot, SFX sintetis + mix, caption (`SKILL.md`, `references/`) | `three/scene.js`, `shots.json`, `sound.json`, `captions.json` |
| 7 | Muse | Preview HTML player dan kirim link ke user | Link preview |
| 8 | User | **Persetujuan 2:** OK, atau minta perbaikan per bab/detik | — |
| 9 | Muse | Render MP4 (GPU bila ada, fallback CPU; sebutkan yang dipakai), kirim hasilnya | `render/film.mp4` |

Perubahan setelah preview kembali ke langkah 6 untuk bab yang terdampak saja, lalu preview baru.
MP4 tidak pernah di-render sebelum preview disetujui.

## Model gratis per peran

Lihat `models.free.json`. Ringkasnya:

- Script: `gemini-3.8-flash` (fallback `gemini-3.6-flash`, `gemini-3.5-flash-lite`)
- TTS: `gemini-3.8-flash-tts` (fallback `gemini-2.5-flash-preview-tts`, atau rekaman user)
- Transkripsi/word timings: `gemini-transcribe-1` (fallback `gemini-3.5-transcribe`, atau whisper lokal)
- Gambar: tidak ada model gambar (Nano Banana berbayar) — tekstur digambar di kode.
- Musik: tidak ada model musik (Lyria berbayar) — file user atau bed sintetis.

## Aturan teknis

Ikuti hard rules di `SKILL.md` (proporsi avatar tetap, wajah sticker 8 ekspresi, frame 1 = 0.00 s,
shot terkunci word timings, koordinat set, cek still sebelum preview, caption Bangers, master -14 LUFS,
toy-realism look). Referensi detail ada di folder `references/`.

## Keamanan key

API key Gemini tidak pernah ditulis ke repo/file. Di Muse, panggilan memakai koneksi Gemini yang
sudah terhubung; untuk pemakaian lokal, `gemini_free.py` membaca `GEMINI_API_KEY` dari environment.
