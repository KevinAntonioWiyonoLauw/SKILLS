# Token — sistem, bukan daftar warna

Token adalah alasan sebuah tampilan bisa berubah tanpa dibongkar. Tanpa
token, setiap komponen menyimpan keputusan sendiri, dan keputusan yang
tersebar tidak bisa diubah bersama.

## Tiga lapis token

Jangan lewati lapis. Melewati lapis adalah sebab utama tampilan yang tidak
konsisten setelah enam bulan.

### Lapis 1 — Nilai mentah
Angka dan warna tanpa makna. Tidak dipakai komponen secara langsung.

```css
:root {
  --gray-0:   #ffffff;
  --gray-50:  #f7f8fa;
  --gray-100: #f0f2f5;
  --gray-200: #e4e8ee;
  --gray-300: #cfd5de;
  --gray-400: #a3acb9;
  --gray-500: #7b8595;
  --gray-600: #5c6470;
  --gray-700: #434a55;
  --gray-800: #2c323b;
  --gray-900: #1a1d21;
  --gray-950: #101215;
}
```

Skala 12 langkah dengan lompatan kecerahan yang terasa seragam. Cukup untuk
seluruh aplikasi. Kalau butuh langkah ke-13, biasanya yang salah adalah
pemakaian, bukan skalanya.

### Lapis 2 — Semantik
Nama peran. Ini yang dipakai komponen.

```css
:root {
  --surface:        var(--gray-0);
  --surface-muted:  var(--gray-50);
  --surface-sunken: var(--gray-100);
  --surface-inverse: var(--gray-900);

  --text-strong:    var(--gray-900);
  --text:           var(--gray-800);
  --text-muted:     var(--gray-600);
  --text-subtle:    var(--gray-500);
  --text-inverse:   var(--gray-0);
  --text-disabled:  var(--gray-400);

  --border:         var(--gray-200);
  --border-strong:  var(--gray-300);

  --accent:         var(--brand-600);
  --accent-hover:   var(--brand-700);
  --accent-subtle:  var(--brand-50);
  --on-accent:      var(--gray-0);

  --danger:         var(--red-600);
  --danger-subtle:  var(--red-50);
  --success:        var(--green-600);
  --warning:        var(--amber-600);
}
```

Aturan penamaan:

- **Peran, bukan warna.** `--text-muted`, bukan `--text-gray-500`. Kalau
  namanya menyebut warna, tema gelap akan memaksa nama yang berbohong.
- **Pasangan `X` dan `on-X`.** Setiap permukaan punya warna teks yang
  dijamin di atasnya.
- **`subtle` untuk latar bernada.** Bukan `light` (relatif), bukan `bg2`
  (tanpa makna).

### Lapis 3 — Komponen
Hanya kalau sebuah komponen benar-benar butuh nilai yang tidak dimiliki
lapis 2.

```css
:root {
  --button-height-md: 40px;
  --button-padding-md: 14px;
  --button-radius: var(--radius-md);
  --dialog-shadow: 0 12px 32px -8px oklch(0.2 0 0 / 0.16);
}
```

Kalau lapis 3 tumbuh lebih cepat daripada lapis 2, ada yang salah di
lapis 2.

## Alpha, bukan warna baru

Untuk batas, hover, dan lapisan tipis, jangan menambah langkah abu-abu.
Pakai alpha dari warna yang sudah ada.

```
alpha-24  → 3d  (0.24)   batas tegas, cincin fokus
alpha-16  → 29  (0.16)   batas samar, pemisah
alpha-10  → 1a  (0.10)   latar hover, isian halus
```

Konvensi ini dipakai gaya rumah (`references/house-style.md`) dan
menghemat setengah skala. Dalam Tailwind v4:

```css
--color-gray-alpha-24: oklch(0.6 0 0 / 0.24);
--color-gray-alpha-16: oklch(0.6 0 0 / 0.16);
--color-gray-alpha-10: oklch(0.6 0 0 / 0.10);
```

## Radius

Tiga nilai. Tidak lebih.

```
--radius-sm: 6px     elemen dalam: badge, chip, potongan kode
--radius-md: 10px    kontrol: tombol, input, tab
--radius-lg: 14px    permukaan: kartu, dialog, panel
```

Aturan sarang: **radius anak = radius induk − padding**. Kartu `lg` (14px)
dengan padding 8px memuat tombol ber-radius 6px, bukan 14px. Tanpa ini,
sudut dalam dan luar tidak sejajar dan mata menangkapnya sebagai "agak
melenceng" tanpa tahu kenapa.

## Elevasi

Empat tingkat, masing-masing dua lapis (batas + bayangan). Satu lapis saja
selalu terlihat datar; tiga lapis selalu terlihat kotor.

```css
--elev-0: none;
--elev-1: 0 0 0 1px oklch(0.2 0 0 / 0.06),
          0 1px 2px   oklch(0.2 0 0 / 0.04);   /* kartu diam */
--elev-2: 0 0 0 1px oklch(0.2 0 0 / 0.08),
          0 4px 12px -2px oklch(0.2 0 0 / 0.08); /* kartu terangkat */
--elev-3: 0 0 0 1px oklch(0.2 0 0 / 0.10),
          0 12px 32px -8px oklch(0.2 0 0 / 0.16); /* dropdown, popover */
--elev-4: 0 0 0 1px oklch(0.2 0 0 / 0.12),
          0 24px 56px -12px oklch(0.2 0 0 / 0.20); /* dialog */
```

Yang menentukan elevasi adalah **jarak dari permukaan**, bukan
"seberapa penting". Dialog di atas dialog tidak naik ke `elev-5`; ia
memakai `elev-4` dengan latar lebih gelap.

## Spasi

Satu skala, kelipatan 4. Berhenti di 64.

```
4  8  12  16  24  32  48  64
```

Aturan yang membuat ritme terasa disengaja:

1. **Jarak antar grup > jarak dalam grup.** Selalu. Kalau tidak, mata
   mengelompokkan hal yang salah.
2. **Jangan pakai dua nilai yang bersebelahan untuk hal setara.** `gap-3`
   di satu baris dan `gap-4` di baris setara adalah kecelakaan.
3. **Padding lebih kecil dari margin.** Elemen terasa milik kelompoknya.

## Z-index

Skala bernama. Angka besar adalah tanda konflik yang belum diselesaikan.

```
--z-base: 0
--z-raised: 10
--z-sticky: 20
--z-overlay: 30
--z-modal: 40
--z-toast: 50
```

## Gerak

Durasi dan easing adalah token juga.

```css
--ease-out: cubic-bezier(0.22, 1, 0.36, 1);   /* masuk, jawab input */
--ease-in-out: cubic-bezier(0.65, 0, 0.35, 1); /* berpindah tempat */
--dur-fast: 120ms;   /* hover, tekan */
--dur-base: 200ms;   /* buka/tutup kecil */
--dur-slow: 320ms;   /* panel, dialog */
```

Di atas 400ms terasa lambat untuk interaksi langsung. Detail di
`frontend-motion/references/springs.md`.

## Tema gelap

Tema gelap **bukan** pembalikan nilai. Yang berubah:

| | Terang | Gelap |
|---|---|---|
| Permukaan dasar | `gray-0` | `gray-950` |
| Permukaan terangkat | makin putih | **makin terang**, bukan makin gelap |
| Batas | `gray-200` | `gray-800` (lebih samar dari yang diduga) |
| Bayangan | bekerja | hampir tidak bekerja — ganti dengan batas |
| Aksen | lebih gelap 1 langkah | lebih terang 1 langkah |

Di tema gelap, kedalaman dibangun dari **kecerahan permukaan**, bukan
bayangan. Bayangan hitam di atas hitam tidak terlihat.

```css
.dark {
  --surface:        var(--gray-950);
  --surface-muted:  var(--gray-900);
  --surface-sunken: #0b0d10;
  --text-strong:    var(--gray-0);
  --text:           #e6e9ee;
  --text-muted:     var(--gray-400);
  --border:         var(--gray-800);
  --elev-1: 0 0 0 1px oklch(1 0 0 / 0.06);
}
```

## Kesalahan yang paling sering

1. **Token semantik yang menyebut warna.** `--purple-button` bertahan
   sampai tema berubah jadi hijau.
2. **Lapis 3 untuk semua hal.** Setiap komponen punya token sendiri, lalu
   tidak ada lagi sistem.
3. **Token didefinisikan tapi tidak dipakai.** Cari nilai heksadesimal di
   luar berkas token — pemindai menandainya sebagai FT003.
4. **Radius anak tidak dikurangi padding.** Sudut tidak sejajar.
5. **Skala abu-abu 20 langkah.** Tidak ada yang bisa membedakan langkah 11
   dan 12; yang terjadi hanyalah inkonsistensi.
