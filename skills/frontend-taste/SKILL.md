---
name: frontend-taste
description: >
  Stop AI-generated looking UI. Use when building, reviewing, or fixing any
  web interface: landing page, dashboard, form, component library, design
  system, marketing page, admin panel, mobile reflow. Covers design
  direction, design tokens, typography scale, spacing rhythm, interaction
  states, contrast and keyboard access, and microcopy. Ships a numbered
  slop catalog (FT001-FT040) and a scanner that scores a repo. Triggers on:
  bikin UI, tampilan AI banget, kelihatan AI generated, desain biar ga
  template, perbaiki tampilan, rapikan UI, design system, token warna,
  tipografi, spacing, kontras, aksesibilitas, tombol, form, kartu, hero,
  landing page, dashboard, terlalu generik, ga punya karakter, gaya
  visual, arah desain. NOT for animation timing (use frontend-motion) and
  NOT for installing third-party components (use ui-registry).
version: 0.1.0
license: MIT
---

# frontend-taste

UI yang terlihat dibuat mesin gagal karena satu sebab: **tidak ada
keputusan**. Bukan karena warnanya jelek. Template punya semua elemen yang
benar — grid, tombol, kartu — dan tidak satu pun dipilih untuk alasan
tertentu. Yang membedakan karya manusia adalah adanya jejak pilihan yang
bisa dipertanggungjawabkan.

Urutan kerja karena itu:

1. **Arah dulu.** Dari brief, bukan dari template. Lihat `references/direction.md`.
2. **Token.** Warna, radius, elevasi, spasi sebagai sistem. `references/tokens.md`.
3. **Tipografi dan ritme.** `references/type.md`, `references/layout.md`.
4. **State.** Hover, focus, active, disabled, loading, empty, error. `references/states.md`.
5. **Akses.** Kontras, keyboard, reduced motion. `references/a11y.md`.
6. **Kata.** Microcopy yang tidak berbunyi seperti brosur. `references/copy.md`.
7. **Gerbang.** Laporan PASS/FAIL wajib. `references/gate.md`.

Jangan pernah membalik urutan ini. Memperbaiki gradien sebelum ada arah
hanya menghasilkan gradien yang rapi di halaman tanpa maksud.

## Aturan mutlak

1. **Satu arah per halaman.** Dua bahasa visual di satu layar bukan
   "kontras", itu kecelakaan.
2. **Token, bukan warna mentah.** Tidak ada `#7c3aed` yang tersebar di 14
   berkas. Lihat `references/tokens.md`.
3. **Setiap state ada.** Komponen tanpa `:focus-visible` belum selesai,
   bukan "belum sempat".
4. **Kontras ≥ 4.5:1** untuk teks normal, ≥ 3:1 untuk teks besar dan
   batas kontrol. Diukur, bukan dikira.
5. **Jangan mengarang isi.** "Lorem ipsum", "Coming soon", dan angka palsu
   ("99.9% uptime", "10x faster") adalah temuan, bukan placeholder.
6. **Jangan menyalin arah orang lain.** Referensi dipakai untuk memahami
   prinsip, bukan untuk ditempel. Lihat `references/direction.md`.

## Katalog slop

`references/banned.md` memuat 40 pola bernomor. Formatnya selalu tiga
bagian: **pola → kenapa terbaca mesin → pengganti konkret**. Nomor itu
dipakai di laporan gerbang, jadi temuan bisa dirujuk, dibantah, dan diuji.

Bacakan seluruhnya sebelum menyentuh kode. Katalog ini bukan larangan
selera — setiap baris bisa dipertahankan kalau ada alasan yang lebih kuat
daripada alasan larangannya.

## Pemindai

`scripts/slop_scan.py` mengukur kepadatan pola terlarang pada repo. Bukan
detektor AI; ini penghitung keputusan yang tidak diambil.

```bash
python scripts/slop_scan.py ../path/ke/proyek
python scripts/slop_scan.py src --json
python scripts/slop_scan.py src --top 5
python scripts/slop_scan.py src --fail-over 20
```

Skor 0-100. Ambang yang dipakai repo ini: **< 15 bersih**, **15-35
ringan**, **35-60 sedang**, **> 60 berarti tampilan perlu diarahkan ulang,
bukan ditambal**.

Pemindai hanya melihat yang bisa dilihat mesin: kelas Tailwind, tag HTML,
atribut aksesibilitas, pasangan warna yang dikenal. Sisanya — arah,
hierarki, ritme — tetap tugasmu. Skor rendah bukan izin berhenti berpikir.

## Lokasi berkas

Semua perintah dijalankan **dari folder yang memuat `SKILL.md` ini**. Path
di bawah relatif terhadap folder itu. Jangan pakai path absolut; skill ini
harus jalan di mesin mana pun.

| Berkas | Isi |
|---|---|
| `references/banned.md` | FT001-FT040, katalog pola terlarang |
| `references/direction.md` | menurunkan arah dari brief |
| `references/tokens.md` | arsitektur token: skala, alpha, radius, elevasi |
| `references/type.md` | skala tipografi, measure, pasangan font |
| `references/layout.md` | ritme spasi, grid, kepadatan, reflow |
| `references/states.md` | tujuh state wajib per komponen |
| `references/a11y.md` | kontras, focus, keyboard, reduced motion |
| `references/copy.md` | microcopy tanpa irama brosur |
| `references/house-style.md` | DNA visual bawaan koleksi + kutipan token |
| `references/gate.md` | format laporan PASS/FAIL |
| `scripts/slop_scan.py` | pemindai + skor |
| `scripts/rules_ui.py` | data aturan yang dipakai pemindai |

Butuh Python 3.11+. Tidak ada dependensi luar — hanya pustaka standar.

## Kalau hanya satu hal yang diingat

Template memilih warna karena ada di palet. Kamu memilih warna karena ada
yang harus dibedakan. Kalau tidak ada yang harus dibedakan, jangan pilih —
pakai netral dan biarkan tipografi yang bekerja.
