# Template Prompt Editing Video IDN (Remotion)

Gunakan template prompt berikut saat menjalankan skill `remotion-idn-shorts-editor`:

```text
ingat, subtitle pake dialogue yang sekarang, cek dulu vo sama ga sama subtitle, dan video kali ini itu aga sedih dan gitulah bisa lihat/cek sendiri
Gunakan Remotion untuk mengedit SATU video Indonesia sampai menghasilkan MP4 final yang sudah dirender dan diperiksa. Tambahkan subtitle animatif, SFX, efek visual, dan transisi terpilih mengikuti video referensi yang saya lampirkan.

sfx agak di gedein dikit suaranya

SUMBER DAN OUTPUT
Project root: F:\.AI\IDE
Video utama: F:\.AI\IDE\public\IDN.mp4
Referensi transkrip: F:\.AI\IDE\public\dialogueIDN.txt
Folder SFX: F:\.AI\IDE\public\Sfx,Bgm
Folder output: F:\.AI\IDE\out
Nama output baru: IDN_edited_subtitle_sfx_YYYYMMDD_HHMMSS.mp4

BATAS EDITING
- Pertahankan urutan adegan, titik cut, kecepatan, durasi, gerakan kamera asli, VO, BGM, suara tertanam, dan overlay subscriber manual.
- Jangan menimpa sumber/output lama atau membuka folder Old.

PEMBUKA FLASH DAN JEPRETAN
- Flash putih benar-benar dari frame awal (frame 0), cepat (sekitar 4 frame @ 60 FPS), tidak terlalu lama.
- Suara shutter/flash dikencangkan sedikit agar jelas dan sinkron dengan puncak flash.

SUBTITLE & EFEK
- Ukuran ~68 px (64-72 px), bold rounded, putih outline hitam tanpa box, kata aktif kuning, merah untuk kata dramatis, maks 2 baris (2-5 kata).
- Posisi aman di atas overlay subscriber.
- Gunakan punch-in, shake ringan, red_tint, atau desaturate sesuai suasana cerita.
- Render klip uji terlebih dahulu, lalu render penuh dan verifikasi hasilnya.
```
