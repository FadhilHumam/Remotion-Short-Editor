---
name: remotion-idn-shorts-editor
description: >-
  Edit video vertical Shorts Indonesia (1080x1920 @ 60 FPS) menggunakan Remotion
  dengan subtitle word-level alignment (Whisper + dialogueIDN.txt), flash pembuka
  cepat dari frame 0, SFX sinkron, transisi cut, dan color grading kontekstual.
---

# Remotion IDN Shorts Editor

Skill ini merangkum workflow standar produksi video vertical Shorts Indonesia (`IDN.mp4`) di Remotion tanpa mengubah struktur cerita, durasi, titik cut asli, audio asli, maupun overlay `SUBSCRIBER` manual.

Lihat [prompt-template.md](./references/prompt-template.md) untuk template prompt lengkap.

## Sumber & Output Wajib
- **Video utama**: `F:\.AI\IDE\public\IDN.mp4`
- **Transkrip referensi**: `F:\.AI\IDE\public\dialogueIDN.txt`
- **Folder SFX lokal**: `F:\.AI\IDE\public\Sfx,Bgm` (koma adalah bagian nama folder; di PowerShell wajib di-quote)
- **Output final**: `F:\.AI\IDE\out\IDN_edited_subtitle_sfx_YYYYMMDD_HHMMSS.mp4`
- **Larangan**: Jangan menimpa video sumber atau output lama; jangan membuka/memindai/mengubah folder `Old`.

## Alur Kerja (5 Tahap)

### 1. Verifikasi Sumber & Dialog
- Cek `IDN.mp4` (`Get-Item` + `ffprobe`) untuk resolusi (`1080x1920`), FPS (`60/1`), `nb_frames`, dan `duration`.
- Baca `dialogueIDN.txt` penuh. Jangan mengasumsikan isi cerita dari proyek sebelumnya.

### 2. Deteksi Cut, Transkripsi VO & Ekstrak Frame
- Jalankan `python F:\.AI\IDE\scripts\detect_idn_cuts.py` untuk mendeteksi cut (`gt(scene,0.3)`).
- Jalankan `python F:\.AI\IDE\scripts\transcribe_new_idn.py` (`faster_whisper`, `medium`, `id`, `word_timestamps=True`).
- Ekstrak contact sheet ke folder kerja `scratch\idn_inspect_*\`:
  - `storyboard_all.jpg`: gambaran alur visual dari awal sampai akhir.
  - `open_sub_check.jpg`: frame `0..4` + `300, 450, 600, 750, 900` untuk memeriksa posisi overlay `SUBSCRIBER`.

### 3. Analisis Alignment, Mood & Celah Audio
- Jalankan `python F:\.AI\IDE\scratch\inspect_idn_1129.py` untuk membandingkan `dialogueIDN.txt` vs hasil Whisper.
  - **Aturan kebenaran**: Audio VO adalah sumber kebenaran jika ada kata tambahan/kurang, tetapi pertahankan ejaan `dialogueIDN.txt` bila ucapan cocok (mis. `gw` vs `gue`, `nggak` vs `gak`, kata berulang bertanda hubung).
- Baca `storyboard_all.jpg` dan `open_sub_check.jpg`:
  - Pastikan tidak ada subtitle tertanam di sumber.
  - Pastikan `subtitleTop` (default `1300`) berada aman di atas overlay `SUBSCRIBER` (`25K/50K`).
- Identifikasi suasana cerita:
  - Adegan sedih/ragu/kecewa -> tambahkan `desaturate` lembut (`saturation: 0.80`).
  - Adegan blush/kaget/ancaman -> tambahkan `red_tint` opacity rendah (`maxOpacity: 0.05–0.06`).
- Pilih cue SFX dari `Sfx,Bgm` (bukan musik BGM) hanya pada cut/jeda hening (`rms <= 0.11`) di luar window `SUBSCRIBER` (`[300, 900)`).

### 4. Generate Manifest & Render Uji
- Update `durationInFrames` pada `IDN-Subtitle-SFX-Transition` dan `SubtitleIDN-FX` di `src/Root.tsx` agar persis sama dengan `nb_frames` sumber.
- Update & jalankan `scripts/build_current_idn_subtitles.py`:
  - Font bold rounded `~68 px` (64–72 px), putih + outline hitam + shadow, tanpa box, kata aktif kuning, merah untuk kata dramatis, maks 2 baris / 2–5 kata, margin horizontal >= 90 px.
- Update & jalankan `scripts/generate_current_idn_fx.py`:
  - **Flash pembuka**: mulai benar-benar dari frame awal (`start: 0, peak: 0, end: 4, max: 0.96`), cepat (tidak terlalu lama), sinkron dengan `camera_snap.mp3` yang cukup kencang (`volume: 1.55`, `trimBeforeFrames: 7`).
  - **Transisi**: `directional_slide` dan `zoom_blur` singkat (`8` frame @ 60 FPS) pada 5–6 cut terpilih tanpa black frame atau geser waktu.
  - **SFX**: `whoosh.mp3`, `quick_ting.mp3`, `vine_boom.mp3`, `dramatic_whoosh.mp3`, `pop.mp3` dengan fade masuk/keluar pendek agar tidak klik.
- Render 3 klip uji (`opening + subscriber`, `mid/mood`, `climax/ending`) dan periksa contact sheet-nya secara visual.

### 5. Render Final & Verifikasi
- Render penuh: `npx remotion render IDN-Subtitle-SFX-Transition <output.mp4> --overwrite`
- Jalankan `python F:\.AI\IDE\scripts\verify_rendered_video.py <output.mp4> <duration> <frames>` (harus `PASS`, `0` black frame, `0` freeze).
- Ekstrak `final_beats_grid.jpg` pada frame-frame kunci dan baca visualnya.
- Sajikan ringkasan `HASIL AKHIR`: lokasi absolut MP4, metadata aktual, ringkasan transisi/efek/SFX, hasil pemeriksaan, serta keterbatasan (mis. jika video referensi tidak terlampir atau audio final belum didengarkan langsung).
