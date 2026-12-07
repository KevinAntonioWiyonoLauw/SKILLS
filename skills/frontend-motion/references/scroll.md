# Gulir — scroll-linked motion tanpa biaya

Animasi yang terikat posisi gulir terasa mewah kalau mulus, dan rusak kalau
satu frame tertinggal. Dokumen ini soal yang kedua.

## Aturan pertama: jangan membaca `scrollY` di React state

```tsx
// SALAH: re-render 60×/detik
const [y, setY] = useState(0);
useEffect(() => {
  const onScroll = () => setY(window.scrollY);
  window.addEventListener("scroll", onScroll);
  return () => window.removeEventListener("scroll", onScroll);
}, []);
```

```tsx
// BENAR: motion value, tanpa re-render
const { scrollY } = useScroll();
const opacity = useTransform(scrollY, [0, 200], [1, 0]);
```

`useScroll` mengembalikan `MotionValue`, yang diperbarui di luar React. Ini
perbedaan antara 60fps dan 15fps.

## Tiga bentuk `useScroll`

### 1. Gulir halaman

```tsx
const { scrollY, scrollYProgress } = useScroll();
```

`scrollYProgress` bergerak 0 → 1 dari atas ke bawah dokumen. Dipakai untuk
progress bar:

```tsx
<m.div
  className="fixed left-0 top-0 z-20 h-0.5 origin-left bg-[var(--accent)]"
  style={{ scaleX: scrollYProgress }}
/>
```

`origin-left` wajib — tanpa itu, `scaleX` melebar dari tengah.

### 2. Gulir elemen

```tsx
const ref = useRef<HTMLDivElement>(null);
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "end start"],
});
```

`offset` menentukan kapan progres 0 dan 1:

| Offset | Arti |
|---|---|
| `["start end", "end start"]` | Elemen mulai terlihat → elemen keluar dari atas |
| `["start start", "end start"]` | Elemen menempel di atas → elemen keluar |
| `["start end", "end end"]` | Elemen masuk dari bawah → elemen mencapai bawah |

Yang paling sering benar untuk efek masuk: `["start end", "end start"]`.

### 3. Gulir dalam kontainer

```tsx
const { scrollYProgress } = useScroll({ container: containerRef });
```

Untuk panel yang punya `overflow-y: auto` sendiri.

## `useTransform` dengan benar

```tsx
const y = useTransform(scrollYProgress, [0, 1], [0, -120]);
const opacity = useTransform(scrollYProgress, [0, 0.2, 0.8, 1], [0, 1, 1, 0]);
const scale = useTransform(scrollYProgress, [0, 0.5], [0.95, 1], { clamp: true });
```

Aturan:

1. **Input dan output harus sama panjang.** `[0, 1]` → `[0, -120]`.
2. **`clamp: true`** (default) mencegah nilai melampaui rentang. Matikan
   hanya kalau memang ingin overshoot.
3. **Banyak stop untuk kontrol lebih halus** — `[0, 0.2, 0.8, 1]` memberi
   dataran di tengah.

## Spring pada nilai gulir

Nilai gulir mentah mengikuti jari secara harfiah — kaku. Spring membuatnya
terasa punya massa:

```tsx
const smooth = useSpring(scrollYProgress, {
  stiffness: 120,
  damping: 30,
  restDelta: 0.001,
});
```

**Jebakan:** spring pada nilai gulir menambah lag. Kalau lag terasa, naikkan
`stiffness` ke 200-300 atau lepaskan spring untuk elemen yang menempel
(sticky header).

## Efek yang layak

### Progress bar
Lihat di atas. `scaleX` + `origin-left`. Biaya hampir nol.

### Header yang menyusut

```tsx
const height = useTransform(scrollY, [0, 80], [64, 48]);
const borderOpacity = useTransform(scrollY, [0, 80], [0, 1]);

<m.header style={{ height }} className="sticky top-0">
  <m.div style={{ opacity: borderOpacity }} className="absolute inset-x-0 bottom-0 h-px bg-[var(--border)]" />
</m.header>
```

**Jebakan:** menganimasikan `height` memicu layout setiap frame. Kalau
memungkinkan, animasikan `scaleY` atau `padding` pada elemen dalam, dan biarkan
header memakai tinggi tetap.

### Reveal saat masuk viewport

```tsx
<m.div
  initial={{ opacity: 0, y: reduce ? 0 : 16 }}
  whileInView={{ opacity: 1, y: 0 }}
  viewport={{ once: true, amount: 0.3 }}
  transition={spring.base}
/>
```

- **`once: true`** — animasi masuk sekali, bukan setiap kali digulir bolak-balik.
  Yang berulang terasa seperti presentasi.
- **`amount: 0.3`** — mulai saat 30% elemen terlihat. `0.1` terlalu awal
  (animasi selesai sebelum terlihat), `0.9` terlalu lambat.

### Sticky dengan progres

```tsx
const { scrollYProgress } = useScroll({
  target: sectionRef,
  offset: ["start start", "end end"],
});

<m.div style={{ scaleX: scrollYProgress }} />
```

Ini pola untuk bagian yang "dipin" selama beberapa layar.

## Yang tidak layak

| Efek | Kenapa |
|---|---|
| Horizontal scroll untuk konten vertikal | Melawan kebiasaan, dan rusak di trackpad |
| Skew saat menggulir | Terasa seperti bug render, bukan efek |
| Blur yang berubah menurut kecepatan | Mahal, dan membuat teks tak terbaca |
| Parallax pada teks isi | Teks bergerak saat dibaca = tidak terbaca |
| Animasi gulir pada daftar panjang | Setiap item memicu pengukuran |
| Scroll hijacking | Mengambil kendali dari pengguna |

## Performa

### Batasi jumlah elemen terikat

Setiap `useScroll` menambah satu listener. Sepuluh elemen terikat = sepuluh
kali kerja per frame. Kalau butuh banyak, pakai satu `scrollYProgress` induk
dan turunkan nilainya:

```tsx
const { scrollYProgress } = useScroll({ target: sectionRef });
const y1 = useTransform(scrollYProgress, [0, 1], [0, -40]);
const y2 = useTransform(scrollYProgress, [0, 1], [0, -80]);
```

### `will-change` sementara

```tsx
<m.div style={{ y, willChange: "transform" }} />
```

`will-change` permanen pada banyak elemen menghabiskan memori GPU. Kalau
elemen hanya beranimasi sekali, lepas setelah selesai:

```tsx
const [active, setActive] = useState(false);
<m.div style={{ y, willChange: active ? "transform" : "auto" }} />
```

### Hindari layout read di dalam scroll handler

`getBoundingClientRect()` di dalam `onScroll` memaksa sinkronisasi layout.
`useScroll` sudah menanganinya dengan `IntersectionObserver` dan pengukuran
yang di-cache.

### Uji dengan CPU throttling

DevTools → Performance → CPU 4× slowdown. Kalau animasi gulir masih mulus di
4×, aman di perangkat nyata.

## Reduced motion pada gulir

Ini yang paling sering dilupakan. Pengguna dengan `prefers-reduced-motion`
mengalami pusing dan mual dari parallax.

```tsx
const reduce = useReducedMotion();
const y = useTransform(scrollYProgress, [0, 1], [0, reduce ? 0 : -120]);
```

**Jangan mematikan seluruh efek** — progress bar tetap berguna. Yang
dimatikan adalah **gerak**, bukan informasi.

| Efek | Saat reduced motion |
|---|---|
| Parallax | Mati (`y` tetap 0) |
| Reveal | Opacity saja, tanpa `y` |
| Progress bar | Tetap (bukan gerak, tapi indikator) |
| Header menyusut | Tetap, atau langsung tanpa animasi |
| Sticky | Tetap |

## Kesalahan yang paling sering

1. **`onScroll` + `setState`.** Re-render setiap frame.
2. **`useTransform` dengan panjang array berbeda.** Menghasilkan `NaN` dan
   elemen menghilang.
3. **Tanpa `origin-left` pada `scaleX`.** Bar melebar dari tengah.
4. **`whileInView` tanpa `once`.** Animasi berulang setiap gulir balik.
5. **Parallax pada teks isi.** Tidak terbaca.
6. **Lupa reduced motion.** Efek paling mengganggu bagi yang paling
   membutuhkannya.
7. **`useScroll` di 20 komponen.** Satu per bagian, bukan satu per elemen.

## Daftar periksa

- [ ] Tidak ada `scrollY` di React state
- [ ] `useScroll` dipakai per bagian, bukan per elemen
- [ ] `origin-left` pada `scaleX`
- [ ] `whileInView` memakai `once: true`
- [ ] Panjang array `useTransform` cocok
- [ ] Spring hanya kalau lag-nya tidak terasa
- [ ] Ada cabang `useReducedMotion()`
- [ ] Diuji dengan CPU 4× slowdown
- [ ] Tidak ada scroll hijacking
