# Performa dan aksesibilitas gerak

Animasi yang menyebabkan frame drop lebih buruk daripada tanpa animasi.
Dokumen ini soal anggaran, properti yang aman, dan jalan keluar bagi
pengguna yang tidak menginginkan gerak.

## Tiga properti yang aman

Hanya tiga properti yang bisa dianimasikan tanpa memicu layout atau paint:

| Properti | Biaya | Catatan |
|---|---|---|
| `transform` | komposit saja | Paling murah. Semua gerak pakai ini. |
| `opacity` | komposit saja | Murah, tapi buat lapisan baru. |
| `filter` | paint | Mahal. Hindari animasi terus-menerus. |

Semua yang lain memicu salah satu dari:

- **Layout** (reflow): `width`, `height`, `top`, `left`, `margin`, `padding`,
  `font-size`, `border-width`
- **Paint**: `background-color`, `color`, `box-shadow`, `border-radius`,
  `background-position`

Animasi warna sesekali tidak masalah. Animasi `height` setiap frame selalu
masalah.

## Kenapa `transform` murah

`transform` dan `opacity` ditangani **compositor thread**, bukan main thread.
Artinya animasi tetap mulus meski JavaScript sedang sibuk.

Sebaliknya, `width` memaksa peramban menghitung ulang posisi semua elemen di
sekitarnya, setiap frame.

```css
/* mahal */
.panel { transition: width 200ms; }

/* murah */
.panel { transition: transform 200ms; transform-origin: left; }
/* dari scaleX(0) ke scaleX(1) */
```

Perhatikan: `scaleX` mengubah lebar **visual** tanpa mengubah layout. Kalau
konten di dalamnya harus ikut meregang, `scaleX` akan mendistorsi teks — di
situ `width` memang perlu, tapi batasi ke satu elemen dan durasi pendek.

## `will-change`

```css
.animating { will-change: transform; }
```

Aturan:

1. **Jangan permanen.** Setiap `will-change` mengalokasikan lapisan GPU.
   Sepuluh elemen = memori yang tidak perlu.
2. **Pasang sebelum animasi, lepas sesudahnya.**
3. **Jangan di `*` atau kontainer besar.**

```tsx
const [animating, setAnimating] = useState(false);
<m.div
  style={{ willChange: animating ? "transform" : "auto" }}
  onAnimationStart={() => setAnimating(true)}
  onAnimationComplete={() => setAnimating(false)}
/>
```

Sering kali `will-change` tidak diperlukan sama sekali — Motion sudah
mengelolanya untuk `m.*` components.

## LazyMotion: kurangi bundle

Motion penuh sekitar 34KB gzip. Dengan `LazyMotion` + `domAnimation`, turun
ke sekitar 15KB, dan fitur dimuat sesuai kebutuhan.

```tsx
// root
import { LazyMotion, domAnimation } from "motion/react";

<LazyMotion features={domAnimation} strict>
  <App />
</LazyMotion>
```

```tsx
// komponen: m, bukan motion
import { m } from "motion/react";

<m.div animate={{ opacity: 1 }} />
```

Dengan `strict`, memakai `motion.div` akan melempar error — jadi tidak ada
yang diam-diam menarik seluruh fitur.

| Fitur | Isi |
|---|---|
| `domAnimation` | animasi dasar, gesture, tap, hover, variants |
| `domMax` | + drag, layout animation |

Pakai `domAnimation` kecuali benar-benar butuh drag atau `layout`.

## `layout` prop: mahal

`layout` mengukur posisi dan ukuran setiap frame. Pada daftar panjang, ini
menghabiskan main thread.

```tsx
// batasi
<m.li layout={items.length < 30} />
```

Untuk daftar besar, alternatifnya:

- Animasi hanya item yang berubah, bukan seluruh daftar
- Virtualisasi (`@tanstack/react-virtual`), lalu `layout` pada item terlihat
- Hilangkan animasi; daftar panjang lebih penting daripada gerak

## Reduced motion

Ini bukan fitur opsional. Sekitarnya 1 dari 3 pengguna melaporkan sensitivitas
gerak, dan bagi sebagian orang, parallax dan zoom memicu mual, pusing, dan
migrain vestibular.

### Cara mendeteksi

```tsx
import { useReducedMotion } from "motion/react";
const reduce = useReducedMotion();
```

Atau CSS:

```css
@media (prefers-reduced-motion: reduce) { … }
```

### Apa yang dimatikan

| Efek | Reduced motion |
|---|---|
| Parallax | Mati total |
| Zoom / scale | Mati |
| Rotasi 3D | Mati |
| Slide (y/x) | Mati atau dikurangi ke 0 |
| Fade (opacity) | **Tetap** — ini bukan gerak |
| Stagger | Dikurangi atau mati |
| Progress bar | Tetap (indikator, bukan gerak) |
| Loading spinner | Tetap, tapi tanpa rotasi cepat |
| Warna berubah | Tetap |

Prinsipnya: **hilangkan gerak, pertahankan umpan balik.** Pengguna tetap
harus tahu sesuatu terjadi.

### Pola yang benar

```tsx
const reduce = useReducedMotion();

<m.div
  initial={{ opacity: 0, y: reduce ? 0 : 12 }}
  animate={{ opacity: 1, y: 0 }}
  transition={reduce ? { duration: 0 } : spring.base}
/>
```

Perhatikan: `y` jadi 0 (tidak bergerak), tapi `opacity` tetap beranimasi
(durasi 0 = instan). Hasilnya: elemen muncul tanpa gerak.

### Kill-switch global

Selain cabang per komponen, pasang jaring pengaman di CSS:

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

Ini menangkap animasi CSS yang lupa diberi cabang. Tidak menggantikan cabang
di komponen — hanya jaring pengaman.

## Anggaran performa

| Metrik | Target |
|---|---|
| Frame time saat animasi | ≤ 16.7ms (60fps) |
| Long task saat transisi | 0 |
| Elemen ber-`will-change` | ≤ 3 bersamaan |
| `useScroll` aktif | ≤ 3 per halaman |
| Bundle Motion | ≤ 16KB gzip |
| Total durasi masuk halaman | ≤ 400ms |

## Cara mengukur

1. **DevTools → Performance**, rekam saat animasi berjalan. Cari frame
   kuning (layout) atau hijau panjang (paint).
2. **DevTools → Rendering → Frame rendering stats**. FPS meter.
3. **CPU throttling 4×**. Kalau mulus di sini, aman di perangkat nyata.
4. **Paint flashing**. Area hijau = repaint. Animasi `transform` seharusnya
   tidak memicu repaint.
5. **Lighthouse** untuk total blocking time.

## Jebakan yang paling mahal

| Pola | Biaya |
|---|---|
| `box-shadow` beranimasi | Paint setiap frame, sangat mahal |
| `filter: blur()` beranimasi | Paling mahal dari semua |
| `backdrop-filter` di elemen bergerak | Komposit + paint setiap frame |
| `layout` pada daftar > 50 item | Main thread penuh |
| `height: auto` beranimasi | Layout setiap frame |
| Banyak elemen dengan `will-change` | Memori GPU habis |
| `onScroll` + `setState` | Re-render 60×/detik |

## Alternatif untuk efek mahal

| Ingin | Jangan | Pakai |
|---|---|---|
| Bayangan berubah | `box-shadow` beranimasi | Dua elemen bertumpuk, animasikan `opacity` |
| Blur berubah | `filter: blur()` beranimasi | `backdrop-filter` statis + `opacity` |
| Tinggi berubah | `height: auto` | `layout` prop, atau ukur lalu animasikan |
| Warna gradien | `background-position` | Dua lapisan + `opacity` |
| Teks muncul | `clip-path` beranimasi | `opacity` + `y` |

## Daftar periksa

- [ ] Hanya `transform`, `opacity`, (kadang) `filter` yang dianimasikan
- [ ] `LazyMotion` + `domAnimation` + `strict` di akar
- [ ] `m`, bukan `motion`
- [ ] `will-change` tidak permanen
- [ ] `layout` dimatikan untuk daftar > 30 item
- [ ] Setiap animasi punya cabang `useReducedMotion()`
- [ ] Kill-switch CSS global terpasang
- [ ] Diuji dengan CPU 4× slowdown
- [ ] Paint flashing bersih saat animasi berjalan
- [ ] Total durasi masuk ≤ 400ms
