# Perspective dan kedalaman

Kedalaman 3D yang terasa benar bukan soal efeknya, tapi soal **sumber
cahaya dan titik pandang yang konsisten**. Kalau dua elemen miring ke arah
berbeda untuk alasan berbeda, hasilnya bukan 3D — hasilnya berantakan.

## Dasar: tiga properti yang harus ada bersamaan

```css
.scene {
  perspective: 1000px;         /* jarak kamera ke bidang */
  perspective-origin: 50% 50%; /* titik pandang */
}
.card {
  transform-style: preserve-3d; /* anak ikut ruang 3D induk */
  transform: rotateX(6deg) rotateY(-8deg);
}
```

Tanpa `preserve-3d`, anak elemen diratakan ke bidang induk dan kedalaman
hilang. Ini penyebab paling umum "sudah pakai rotate tapi tidak terasa 3D".

## Skala perspective

| Nilai | Efek |
|---|---|
| 400-600px | Sangat dramatis, distorsi kuat. Hanya untuk elemen kecil. |
| 800-1000px | Default. Terasa seperti kamera 50mm. |
| 1200-1600px | Halus, hampir ortografis. Untuk panel besar. |
| > 2000px | Nyaris tanpa kedalaman. |

Aturan: **makin besar elemen, makin besar `perspective`.** Kartu 300px dengan
perspective 500px terasa wajar; panel 900px dengan perspective 500px terasa
seperti lensa mata ikan.

## Tilt mengikuti penunjuk

Efek paling sering diminta, dan paling sering berlebihan. Versi yang benar:

```tsx
import { m, useMotionValue, useSpring, useTransform, useReducedMotion } from "motion/react";
import type { PointerEvent } from "react";

export function TiltCard({ children }: { children: React.ReactNode }) {
  const reduce = useReducedMotion();

  const px = useMotionValue(0); // -0.5 … 0.5
  const py = useMotionValue(0);

  const springCfg = { stiffness: 220, damping: 26, mass: 0.6 };
  const rx = useSpring(useTransform(py, [-0.5, 0.5], [6, -6]), springCfg);
  const ry = useSpring(useTransform(px, [-0.5, 0.5], [-8, 8]), springCfg);

  function onMove(e: PointerEvent<HTMLDivElement>) {
    if (reduce) return;
    const r = e.currentTarget.getBoundingClientRect();
    px.set((e.clientX - r.left) / r.width - 0.5);
    py.set((e.clientY - r.top) / r.height - 0.5);
  }

  function onLeave() {
    px.set(0);
    py.set(0);
  }

  return (
    <div className="[perspective:1000px]">
      <m.div
        onPointerMove={onMove}
        onPointerLeave={onLeave}
        style={{ rotateX: reduce ? 0 : rx, rotateY: reduce ? 0 : ry, transformStyle: "preserve-3d" }}
        className="rounded-lg"
      >
        {children}
      </m.div>
    </div>
  );
}
```

Angka yang penting:

- **Maksimum 6-8 derajat.** Di atas 12 derajat, teks jadi sulit dibaca dan
  terasa seperti mainan.
- **`useSpring` di antara `useTransform` dan `style`.** Tanpa spring, gerakan
  mengikuti pointer secara harfiah dan terasa kaku.
- **Kembali ke 0 saat pointer keluar.** Kalau tidak, kartu tertinggal miring.
- **`perspective` di induk, `preserve-3d` di anak.** Bukan sebaliknya.

**Jebakan:** `onPointerMove` pada elemen yang bisa digulir memicu puluhan
event per detik. Spring menyerapnya, tapi tetap batasi ke elemen kecil.

## Parallax berlapis

Kedalaman dari perbedaan kecepatan. Kuncinya: **lapisan jauh bergerak lebih
sedikit**, bukan lebih banyak.

```tsx
import { m, useScroll, useTransform, useReducedMotion } from "motion/react";

export function Hero() {
  const reduce = useReducedMotion();
  const { scrollYProgress } = useScroll();

  const back  = useTransform(scrollYProgress, [0, 1], [0, reduce ? 0 : -40]);
  const mid   = useTransform(scrollYProgress, [0, 1], [0, reduce ? 0 : -90]);
  const front = useTransform(scrollYProgress, [0, 1], [0, reduce ? 0 : -160]);

  return (
    <div className="relative h-[60vh] overflow-hidden">
      <m.div style={{ y: back }}  className="absolute inset-0 bg-[var(--surface-muted)]" />
      <m.div style={{ y: mid }}   className="absolute inset-0 grid place-items-center">
        <h1>…</h1>
      </m.div>
      <m.div style={{ y: front }} className="absolute inset-x-0 bottom-0 h-24 bg-gradient-to-t from-[var(--surface)]" />
    </div>
  );
}
```

**Aturan:**

1. **Rasio kecepatan 1 : 2 : 4** antar lapisan. Selisih lebih kecil tidak
   terasa; lebih besar terasa rusak.
2. **Lapisan terdepan bergerak paling banyak**, tapi tidak lebih dari tinggi
   wadahnya.
3. **`overflow: hidden` wajib** di wadah, atau lapisan keluar dari batas.
4. **Jangan parallax pada teks isi.** Hanya untuk latar dan elemen dekoratif.

## Kedalaman tanpa 3D

Kadang yang dibutuhkan bukan rotasi, tapi kesan jarak. Tiga cara yang lebih
murah dan lebih tahan lama:

### 1. Skala bertingkat
Elemen jauh lebih kecil dan lebih pudar:

```tsx
<m.div style={{ scale: 0.92, opacity: 0.7, filter: "blur(1px)" }} />
```

### 2. Bayangan berlapis
Objek dekat punya bayangan lebih lebar dan lebih lembut (lihat
`frontend-taste/references/tokens.md`, bagian elevasi).

### 3. Pergeseran saat pointer
Elemen dekat bergeser lebih banyak dari elemen jauh — sama seperti parallax,
tapi horizontal:

```tsx
const x = useSpring(useTransform(pointerX, [-0.5, 0.5], [-6, 6]), springCfg);
```

## Rotasi masuk (enter dengan 3D)

Untuk kartu yang muncul dengan sedikit rotasi:

```tsx
<m.div
  initial={{ opacity: 0, rotateX: reduce ? 0 : -8, y: reduce ? 0 : 12 }}
  animate={{ opacity: 1, rotateX: 0, y: 0 }}
  transition={spring.soft}
  style={{ transformPerspective: 900 }}
/>
```

`transformPerspective` di elemen itu sendiri (bukan induk) cukup untuk satu
elemen yang berotasi. Ini lebih murah daripada membuat scene 3D penuh.

**Jebakan:** `rotateX` pada elemen dengan teks membuat teks buram selama
animasi di sebagian peramban. Untuk teks, pakai `y` + `opacity`.

## Flip card

```tsx
<div className="[perspective:1200px]">
  <m.div
    animate={{ rotateY: flipped ? 180 : 0 }}
    transition={spring.soft}
    style={{ transformStyle: "preserve-3d" }}
  >
    <div style={{ backfaceVisibility: "hidden" }}>depan</div>
    <div style={{ backfaceVisibility: "hidden", transform: "rotateY(180deg)" }}
         className="absolute inset-0">belakang</div>
  </m.div>
</div>
```

**Jebakan:** `backfaceVisibility` butuh `-webkit-` di Safari lama. Dan kedua
sisi harus punya tinggi yang sama, atau wadah melompat saat berputar.

## Kapan 3D salah

| Situasi | Kenapa salah |
|---|---|
| Teks isi yang harus dibaca | Rotasi mengubah bentuk huruf, memperlambat membaca |
| Formulir | Mengganggu fokus, dan label miring sulit dipindai |
| Tabel | Kolom miring menghilangkan fungsi perbandingan |
| Halaman yang dibuka berulang | Efek yang menarik sekali, melelahkan seratus kali |
| Perangkat kelas bawah | `preserve-3d` + `filter` = komposit mahal |

Aturan: **3D untuk satu elemen per layar.** Kalau tiga kartu semuanya miring,
tidak ada yang istimewa.

## Performa

- `transform-style: preserve-3d` memaksa lapisan komposit baru. Jangan
  dipasang di `<body>` atau kontainer besar.
- `filter: blur()` di dalam scene 3D sangat mahal. Hindari kombinasi.
- `will-change: transform` hanya selama animasi berjalan, lalu lepas.
- Uji dengan DevTools → Rendering → Paint flashing.

Detail di `perf.md`.

## Daftar periksa

- [ ] `perspective` di induk, `preserve-3d` di anak
- [ ] Rotasi ≤ 8 derajat untuk elemen yang memuat teks
- [ ] Spring di antara transform dan style, bukan nilai mentah
- [ ] Kembali ke posisi netral saat pointer keluar
- [ ] Maksimum satu elemen 3D per layar
- [ ] Ada cabang `useReducedMotion()`
- [ ] Diuji di perangkat sentuh (tidak ada pointer, jadi tilt mati)
- [ ] Tidak ada `blur()` di dalam scene 3D
