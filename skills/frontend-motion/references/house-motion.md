# Gerak rumah — bawaan koleksi ini

Gerak punya bahasa, sama seperti warna dan tipografi. Dokumen ini menetapkan
bahasa itu, supaya animasi di proyek berbeda terasa berasal dari satu tangan.

Tidak ada rujukan ke proyek lain di sini. Semua keputusan berdiri sendiri dan
bisa dipakai di mana saja.

---

## 1. Preset, bukan angka yang diketik ulang

```ts
// motion/presets.ts
export const spring = {
  snappy: { type: "spring", stiffness: 520, damping: 34, mass: 0.7 },
  base:   { type: "spring", stiffness: 320, damping: 30 },
  soft:   { type: "spring", stiffness: 220, damping: 26 },
  heavy:  { type: "spring", stiffness: 150, damping: 22, mass: 1.2 },
  bouncy: { type: "spring", stiffness: 400, damping: 14 },
} as const;

export const duration = { fast: 0.12, base: 0.2, slow: 0.32 } as const;

export const ease = {
  out:   [0.22, 1, 0.36, 1],
  in:    [0.65, 0, 0.35, 1],
  inOut: [0.65, 0, 0.35, 1],
} as const;
```

Empat preset untuk seluruh aplikasi. Kalau sebuah komponen butuh angka baru,
itu tanda ada yang salah di pemetaan — bukan tanda butuh preset keenam.

---

## 2. Pemetaan per interaksi

| Interaksi | Preset | Alasan |
|---|---|---|
| Tombol ditekan | `snappy` | Umpan balik harus terasa seketika |
| Hover kartu | `snappy` | Sama; gerak 2px tidak butuh waktu |
| Tab berpindah | `snappy` | Indikator harus terasa menempel ke jari |
| Dropdown, tooltip, popover | `base` | Cukup untuk terlihat datang dari pemicunya |
| Kartu masuk | `base` | Sedikit memantul terasa hidup |
| Toast | `base` | Cepat, tidak menuntut perhatian |
| Panel samping, sheet | `soft` | Benda besar bergerak lebih tenang |
| Dialog | `soft` | Sama; dialog tidak boleh terburu-buru |
| Transisi halaman | `heavy` | Seluruh layar; harus tenang |
| Elemen dekoratif | `bouncy` | Hanya di sini memantul kuat sah |

---

## 3. Arah gerak

Arah bukan selera. Ia menjelaskan asal elemen.

| Elemen | Arah masuk | Arah keluar |
|---|---|---|
| Dropdown dari tombol | `y: -6` (dari atas tombol) | `y: -4` |
| Tooltip di atas | `y: +4` (dari bawah) | `y: +2` |
| Toast | `x: +12` dari kanan | `x: +12` kembali |
| Panel samping kanan | `x: +100%` | `x: +100%` |
| Sheet bawah | `y: +100%` | `y: +100%` |
| Dialog | `scale: 0.96` + `y: 8` | `scale: 0.98` |
| Halaman baru | `y: 6` | `y: -4` |

Aturan: **elemen keluar lewat jalur yang sama dengan ia masuk.** Kalau masuk
dari atas, keluar ke atas. Kalau masuk dari kanan, keluar ke kanan. Ini yang
membuat antarmuka terasa punya ruang, bukan sekadar fade.

Pengecualian: elemen yang dihapus permanen (baris tabel dihapus) boleh keluar
dengan `opacity` + `scale: 0.98` saja, karena "menghilang" lebih tepat
daripada "pergi ke suatu arah".

---

## 4. Angka yang dipakai

Supaya tidak perlu memutuskan ulang setiap kali:

| Nilai | Angka | Kenapa |
|---|---|---|
| Geser masuk kecil | 4-6px | Terlihat, tidak mengganggu |
| Geser masuk sedang | 8-12px | Untuk panel dan kartu |
| Geser masuk besar | 16-24px | Hanya untuk elemen besar |
| Scale masuk | 0.96-0.98 | Di bawah 0.94 terasa "zoom out" |
| Scale tekan | 0.97 | Di bawah 0.95 terasa rusak |
| Hover naik | 2px | 4px sudah terlalu banyak |
| Rotasi 3D maksimum | 6-8° | Di atas 12° teks sulit dibaca |
| Parallax maksimum | 1 : 2 : 4 | Rasio antar lapisan |
| Stagger | 0.03-0.05s | Di atas 0.08s terasa lambat |

---

## 5. Struktur berkas

```
src/motion/
├── presets.ts        spring, duration, ease
├── variants.ts       varian bersama: fadeUp, fadeIn, scaleIn, listItem
└── components/       pembungkus yang sudah sadar reduced-motion
```

```ts
// variants.ts
export const fadeUp = (reduce: boolean) => ({
  hidden: { opacity: 0, y: reduce ? 0 : 8 },
  show:   { opacity: 1, y: 0, transition: spring.base },
});

export const listItem = (reduce: boolean) => ({
  hidden: { opacity: 0, y: reduce ? 0 : 6 },
  show:   { opacity: 1, y: 0, transition: spring.base },
});

export const listContainer = {
  hidden: {},
  show: { transition: { staggerChildren: 0.04 } },
};
```

Varian menerima `reduce` sebagai argumen, bukan membaca hook di dalamnya —
supaya bisa dipakai di mana saja tanpa aturan hook.

---

## 6. Root aplikasi

```tsx
import { LazyMotion, domAnimation } from "motion/react";

export function Root({ children }: { children: React.ReactNode }) {
  return (
    <LazyMotion features={domAnimation} strict>
      {children}
    </LazyMotion>
  );
}
```

`strict` bukan hiasan: ia membuat `motion.div` melempar error, sehingga tidak
ada komponen yang diam-diam menarik seluruh fitur Motion ke bundle.

---

## 7. Jaring pengaman CSS

Selalu pasang, meski setiap komponen sudah punya cabang reduced-motion:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

Ini menangkap animasi CSS yang lupa diberi cabang — termasuk animasi dari
pustaka pihak ketiga.

---

## 8. Tiga aturan yang menutup 90% kasus

1. **Spring untuk semua yang dipicu pengguna; durasi hanya untuk yang
   dipicu waktu.**
2. **Masuk dan keluar lewat jalur yang sama.**
3. **Reduced motion bukan pilihan.** Hilangkan gerak, pertahankan umpan balik.

---

## 9. Yang tidak ada di sini

| Tidak ada | Alasan |
|---|---|
| Animasi spesifik per komponen | Itu resep; lihat `recipes.md` |
| Angka untuk library selain Motion | Prinsipnya sama, API-nya berbeda |
| Efek dekoratif tanpa fungsi | Bukan urusan dokumen ini |
| Animasi Lottie / video | Di luar cakupan gerak antarmuka |

Kalau butuh efek yang tidak ada di `recipes.md`, tanyakan dulu: **apa yang
dijelaskan efek ini?** Kalau tidak ada jawaban, jangan dibuat.
