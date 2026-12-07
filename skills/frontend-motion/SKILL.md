---
name: frontend-motion
description: >
  Motion that feels designed, not decorative. Use when adding, fixing, or
  reviewing animation and interaction movement on the web: page transitions,
  enter and exit, stagger, layout and shared-element moves, hover and press
  feedback, scroll-linked effects, 3D tilt and perspective, parallax, drag.
  Built on Motion (motion.dev / motion/react) v12+, with spring presets,
  performance rules, and reduced-motion handling. Triggers on: animasi,
  bikin animasi, animasi halus, gerakan, transisi, page transition, parallax,
  3D, perspective, tilt, miring, depth, masuk akal ga kaku, framer motion,
  motion.dev, spring, easing, stagger, scroll animation, drag, gesture,
  animasi kaku, animasi norak, animasi berlebihan. NOT for static layout or
  colour decisions (use frontend-taste) and NOT for installing components
  (use ui-registry).
version: 0.1.0
license: MIT
---

# frontend-motion

Gerak yang terasa dibuat punya satu ciri: **ia menjelaskan sesuatu**. Dari
mana elemen datang, ke mana ia pergi, apa yang berubah karena tindakan
pengguna. Gerak yang tidak menjelaskan apa pun hanya membuat halaman terasa
lambat.

Urutan kerja:

1. **Tanya dulu: apakah gerak ini perlu?** Kalau tidak ada yang berubah,
   tidak ada yang perlu dianimasikan.
2. **Pilih penggerak.** Spring untuk hampir semua hal. `references/springs.md`.
3. **Pilih resep.** Enter, exit, stagger, layout, shared element, scroll.
   `references/recipes.md`.
4. **Kalau butuh ruang:** perspective dan tilt. `references/perspective.md`.
5. **Kalau butuh gulir:** `references/scroll.md`.
6. **Periksa biaya.** Hanya `transform` dan `opacity`. `references/perf.md`.
7. **Hormati reduced motion.** Bukan opsional. `references/perf.md`.

## Aturan mutlak

1. **Setiap animasi punya cabang `useReducedMotion()`.** Tanpa itu, komponen
   belum selesai.
2. **Hanya `transform` dan `opacity`** yang boleh dianimasikan terus-menerus.
   Properti lain memicu layout atau paint.
3. **`m`, bukan `motion`.** Pakai `LazyMotion` + `domAnimation` di akar.
4. **Spring, bukan durasi linear**, untuk apa pun yang berhubungan dengan
   input pengguna.
5. **Jangan animasikan sesuatu yang tidak berubah.** Re-render bukan alasan
   untuk animasi.
6. **`will-change` dilepas** setelah animasi selesai. Ia bukan deklarasi
   permanen.
7. **Tidak ada animasi yang menghalangi.** Total durasi masuk halaman ≤ 400ms
   sebelum konten bisa dipakai.

## Pemakaian dasar

```tsx
import { m, useReducedMotion } from "motion/react";

export function Panel({ open }: { open: boolean }) {
  const reduce = useReducedMotion();
  return (
    <m.div
      initial={{ opacity: 0, y: reduce ? 0 : 8 }}
      animate={{ opacity: open ? 1 : 0, y: open || reduce ? 0 : 8 }}
      transition={{ type: "spring", stiffness: 320, damping: 30 }}
    >
      …
    </m.div>
  );
}
```

Akar aplikasi:

```tsx
import { LazyMotion, domAnimation } from "motion/react";

<LazyMotion features={domAnimation} strict>
  <App />
</LazyMotion>
```

`strict` membuat `motion.div` melempar error, sehingga tidak ada yang
menarik seluruh fitur ke bundle tanpa sengaja.

## Lokasi berkas

Semua perintah dijalankan dari folder yang memuat `SKILL.md` ini. Path di
bawah relatif terhadap folder itu.

| Berkas | Isi |
|---|---|
| `references/springs.md` | preset spring, spring vs durasi, kapan memakai apa |
| `references/recipes.md` | resep siap pakai: enter/exit, stagger, layout, shared element |
| `references/perspective.md` | tilt 3D, preserve-3d, parallax berlapis, mouse-track |
| `references/scroll.md` | `useScroll` + `useTransform` tanpa layout thrash |
| `references/perf.md` | anggaran performa, reduced motion, LazyMotion |
| `references/house-motion.md` | gerak bawaan koleksi ini |

## Kalau hanya satu hal yang diingat

Animasi yang bagus terasa seperti **benda yang punya massa**. Ia tidak
berhenti mendadak, tidak mulai dengan kecepatan penuh, dan tidak bergetar.
Spring memberi itu secara gratis. Durasi linear tidak pernah.
