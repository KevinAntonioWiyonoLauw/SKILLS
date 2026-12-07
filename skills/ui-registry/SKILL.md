---
name: ui-registry
description: >
  Install real UI components instead of reimplementing them. Use when a task
  needs a specific component or visual effect that already exists in a
  published registry: glass controls, animated blocks, landing sections,
  shadcn primitives. Covers shadcn CLI usage, registry URLs, llms.txt
  machine-readable docs, MIT attribution rules, and a dependency-free CSS
  glass recipe for constrained targets. Triggers on: install komponen,
  pakai shadcn, registry, liquid glass, glassmorphism, obsidian ui, komponen
  siap pakai, jangan bikin dari nol, tombol glass, card glass, blok landing,
  template section, atribusi lisensi, third party notices, komponen pihak
  ketiga. NOT for deciding whether a design direction is good (use
  frontend-taste) and NOT for animation timing (use frontend-motion).
version: 0.1.0
license: MIT
---

# ui-registry

Aturan pertama, dan yang paling sering dilanggar:

> **Kalau komponennya sudah ada di registry, pasang. Jangan tulis ulang.**

Menulis ulang tombol glass dari nol bukan kreativitas — itu kerja ulang yang
lebih buruk dari aslinya, tanpa pemeliharaan, dan tanpa dukungan. Registry
ada supaya kamu tidak melakukan itu.

Aturan kedua:

> **Salin verbatim. Ubah lewat props dan kelas, jangan lewat suntingan
> berkas.**

Registry menulis berkas ke proyekmu. Setelah itu berkas itu milikmu, tapi
memodifikasinya membuat pembaruan berikutnya mustahil dan memutus hubungan
antara kode dan dokumentasinya.

## Alur kerja

1. **Cek apakah komponennya sudah ada.** Lihat `references/`.
2. **Baca dokumentasi mesinnya** (`llms.txt`) sebelum menebak API.
3. **Pasang lewat CLI registry**, jangan salin manual kalau CLI tersedia.
4. **Sesuaikan lewat props dan className**, bukan suntingan berkas.
5. **Catat atribusi** di `THIRD_PARTY_NOTICES.md`. Lihat `references/attribution.md`.
6. **Verifikasi** build dan tampilan setelah pemasangan.

## Registry yang dicakup

| Registry | Isi | Berkas |
|---|---|---|
| Liquid Glass | 20 kontrol React ber-WebGL2: tombol, tab, slider, dialog, toast, accordion | `references/liquid-glass.md` |
| ObsidianUI | Komponen, blok, dan templat landing React + Tailwind | `references/obsidianui.md` |
| shadcn | Primitif dasar, konvensi CLI, `components.json` | `references/shadcn.md` |
| CSS glass | Resep glass tanpa dependensi, untuk target terbatas | `references/glass-css.md` |

Ketiganya MIT. Kewajiban atribusinya di `references/attribution.md`.

## Kapan TIDAK memakai registry

Registry bukan jawaban untuk semua hal. Jangan pasang kalau:

| Situasi | Kenapa |
|---|---|
| Komponennya sepele (tombol biasa, input) | Satu berkas 20 baris tidak butuh dependensi |
| Target tanpa WebGL (perangkat kelas bawah, `prefers-reduced-data`) | Pakai `glass-css.md` |
| Stack bukan React | Registry React tidak bisa dipakai |
| Brief butuh arah visual yang tidak dimiliki registry | Registry memaksa satu bahasa visual |
| Bundle budget ketat | Setiap komponen membawa dependensi |

Aturan: **pasang kalau menghemat lebih banyak kerja daripada biaya
memeliharanya.** Komponen glass WebGL menghemat berhari-hari. Tombol dasar
tidak menghemat apa pun.

## Struktur berkas skill ini

| Berkas | Isi |
|---|---|
| `references/liquid-glass.md` | registry URL, tabel komponen, syarat, aturan verbatim |
| `references/obsidianui.md` | registry per komponen, blok, templat, MCP lokal |
| `references/shadcn.md` | CLI, `components.json`, alias, jebakan |
| `references/glass-css.md` | resep glass CSS-only, tanpa dependensi |
| `references/attribution.md` | kewajiban MIT, format `THIRD_PARTY_NOTICES.md` |

## Kalau hanya satu hal yang diingat

Registry memberi kamu **komponen yang sudah diuji orang lain**. Yang kamu
tambahkan adalah arah, bukan implementasi. Menghabiskan tiga jam menulis
ulang tombol glass adalah tiga jam yang tidak dipakai untuk hal yang tidak
ada di registry.
