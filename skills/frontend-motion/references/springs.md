# Spring — penggerak bawaan

Spring bukan "easing yang lebih halus". Ia model fisika: massa, kekakuan,
redaman. Hasilnya bergerak seperti benda, dan itu sebabnya terasa benar
tanpa perlu disetel per kasus.

## Tiga parameter

| Parameter | Arti | Naikkan berarti |
|---|---|---|
| `stiffness` | kekakuan pegas | lebih cepat, lebih agresif |
| `damping` | redaman | lebih sedikit memantul |
| `mass` | massa | lebih berat, lebih lambat |

Aturan praktis: **atur `stiffness` dan `damping`, biarkan `mass` = 1.**
Menambah massa adalah cara termahal membuat sesuatu terasa berat — dan
biasanya yang diinginkan sebenarnya `stiffness` lebih rendah.

## Preset

Lima preset, cukup untuk seluruh aplikasi. Simpan sebagai konstanta, jangan
diketik ulang di setiap komponen.

```ts
// motion/presets.ts
export const spring = {
  /** Umpan balik langsung: tekan, hover, toggle. Hampir tanpa memantul. */
  snappy: { type: "spring", stiffness: 520, damping: 34, mass: 0.7 },

  /** Default untuk sebagian besar transisi UI. Sedikit memantul. */
  base: { type: "spring", stiffness: 320, damping: 30 },

  /** Panel, sheet, dialog. Terasa berat dan tenang. */
  soft: { type: "spring", stiffness: 220, damping: 26 },

  /** Elemen besar: hero, halaman penuh. Sangat tenang. */
  heavy: { type: "spring", stiffness: 150, damping: 22, mass: 1.2 },

  /** Hanya untuk mainan visual. Jangan di UI fungsional. */
  bouncy: { type: "spring", stiffness: 400, damping: 14 },
} as const;
```

### Cara memilih

| Situasi | Preset |
|---|---|
| Tombol ditekan, sakelar digeser, tab berpindah | `snappy` |
| Kartu muncul, dropdown terbuka, tooltip | `base` |
| Panel samping, dialog, sheet dari bawah | `soft` |
| Transisi halaman, elemen selebar layar | `heavy` |
| Elemen dekoratif yang memang lucu | `bouncy` |

Kalau ragu: `base`. Kalau masih terasa lambat, naikkan `stiffness` 60 poin.
Kalau terasa kaku, turunkan `damping` 4 poin.

## Spring atau durasi?

| Pakai spring | Pakai durasi |
|---|---|
| Dipicu input pengguna (klik, hover, drag) | Dipicu waktu (loading, denyut, rotasi terus-menerus) |
| Elemen masuk atau keluar | Animasi dekoratif berulang |
| Perubahan layout | Transisi warna sederhana |
| Apa pun yang bisa terputus di tengah jalan | Animasi yang harus selesai tepat waktu |

Alasannya: spring **bisa diinterupsi**. Kalau pengguna mengklik lagi saat
animasi berjalan, spring melanjutkan dari posisi dan kecepatan saat itu.
Durasi linear harus memulai ulang atau melompat — keduanya terasa rusak.

Untuk durasi, pakai token:

```ts
export const duration = {
  fast: 0.12,  // hover, tekan
  base: 0.2,   // buka/tutup kecil
  slow: 0.32,  // panel, dialog
};
```

Di atas 0.4 detik terasa lambat untuk interaksi langsung.

## Easing untuk durasi

```ts
export const ease = {
  /** Masuk: cepat di awal, melambat di akhir. Default untuk enter. */
  out: [0.22, 1, 0.36, 1],
  /** Keluar: lambat di awal, cepat di akhir. Default untuk exit. */
  in: [0.65, 0, 0.35, 1],
  /** Berpindah tempat. */
  inOut: [0.65, 0, 0.35, 1],
};
```

Jangan pakai `linear` untuk apa pun yang terlihat. Kecuali: rotasi
terus-menerus, progress bar indeterminate, dan marquee.

## Memantul yang benar

Memantul bukan dosa. Memantul yang salah adalah:

1. **Memantul pada elemen yang tidak punya alasan fisik.** Tombol tidak
   memantul; benda kenyal memantul.
2. **Memantul lebih dari dua kali.** `damping` di bawah 15 menghasilkan
   getaran yang tak berujung.
3. **Memantul pada gerakan besar.** Elemen selebar layar yang memantul
   terasa seperti kesalahan render.

Memantul yang benar: `damping` 26-30 pada `stiffness` 300-400, satu overshoot
kecil, selesai di bawah 500ms.

## Overshoot pada sumbu yang tepat

Untuk elemen yang bergerak ke kanan, overshoot di sumbu X terasa wajar.
Overshoot di sumbu Y pada elemen yang sama terasa goyah. Kalau butuh
memantul, batasi ke satu sumbu:

```tsx
<m.div
  animate={{ x: 0 }}
  transition={{ type: "spring", stiffness: 400, damping: 26 }}
  style={{ y: 0 }}  // y tidak dianimasikan
/>
```

## Menghentikan spring dengan benar

Jangan `duration: 0` untuk "mematikan" animasi. Itu memotong, bukan
menghentikan. Untuk berhenti di tempat:

```tsx
const controls = useAnimationControls();
controls.stop();
```

Untuk lompat ke nilai akhir tanpa animasi (mis. saat reduced motion):

```tsx
transition={{ duration: 0 }}
```

Ini sah **hanya** di cabang reduced-motion, bukan sebagai cara membuat
animasi "lebih cepat".

## Spring dan layout

`layout` prop memakai spring sendiri secara default. Untuk mengendalikannya:

```tsx
<m.div layout transition={spring.base} />
```

Perhatikan: `layout` mengukur ulang posisi setiap frame. Pada daftar panjang,
ini mahal. Lihat `perf.md`.

## Anggaran waktu

| Aksi | Target selesai |
|---|---|
| Umpan balik tekan | ≤ 120ms |
| Hover masuk | ≤ 150ms |
| Dropdown / tooltip | ≤ 200ms |
| Panel samping | ≤ 300ms |
| Dialog | ≤ 320ms |
| Transisi halaman | ≤ 400ms |

Kalau animasi melewati anggaran ini, pengguna merasa antarmuka lambat —
meskipun tidak ada satu frame pun yang terlewat. Persepsi waktu lebih
menentukan daripada performa sebenarnya.

## Kesalahan yang paling sering

1. **`duration: 0.3` untuk semua hal.** Satu durasi untuk semua gerakan
   membuat yang kecil terasa lambat dan yang besar terasa terburu-buru.
2. **`ease: "easeInOut"` pada semua.** Easing bawaan CSS terlalu lemah;
   gerakan terlihat ragu di awal.
3. **Spring dengan `stiffness` 1000.** Bukan spring lagi, hanya lompatan
   dengan satu frame interpolasi.
4. **`mass` dinaikkan untuk membuat "berat"** padahal yang diinginkan adalah
   `stiffness` lebih rendah.
5. **Animasi tanpa cabang reduced motion.** Lihat `perf.md`.
6. **Menganimasikan `height: auto`.** Selalu memicu layout; pakai
   `layout` prop atau ukur tingginya.
