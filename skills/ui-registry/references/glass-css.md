# Glass CSS-only — resep tanpa dependensi

Jalan keluar saat WebGL tidak boleh dipakai: perangkat kelas bawah, GPU
lemah, `prefers-reduced-data`, bundle ketat, atau browser tanpa WebGL2.

Ini **bukan** pengganti Liquid Glass. Efeknya berbeda: tidak ada pembiasan
lensa, tidak ada fisika spring per piksel. Yang ada: lapisan buram, batas
tipis, dan sorotan tepi — cukup untuk terasa seperti satu bahan.

Semua CSS di bawah ditulis untuk skill ini, tanpa menyalin kode pihak ketiga.

## 1. Lapisan dasar

```css
.glass {
  --glass-bg: oklch(1 0 0 / 0.62);
  --glass-border: oklch(1 0 0 / 0.55);
  --glass-shadow: 0 8px 24px -12px oklch(0.2 0 0 / 0.24);

  background: var(--glass-bg);
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-lg, 14px);
  box-shadow: var(--glass-shadow);
  backdrop-filter: blur(12px) saturate(140%);
  -webkit-backdrop-filter: blur(12px) saturate(140%);
}
```

Tiga hal yang membuatnya bekerja:

1. **`saturate(140%)`** — tanpa ini, blur menghasilkan abu-abu mati. Saturasi
   mengembalikan warna latar yang hilang karena pemburaman.
2. **Batas putih semi-transparan** — meniru tepi kaca yang menangkap cahaya.
3. **Bayangan berlapis satu** — bukan tiga. Lihat
   `frontend-taste/references/tokens.md`, bagian elevasi.

## 2. Sorotan tepi

Batas 1px saja terasa datar. Tambahkan sorotan atas:

```css
.glass--lit {
  position: relative;
  overflow: hidden;
}
.glass--lit::before {
  content: "";
  position: absolute;
  inset: 0 0 auto 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent,
    oklch(1 0 0 / 0.75) 30%,
    oklch(1 0 0 / 0.75) 70%,
    transparent
  );
  pointer-events: none;
}
```

Sorotan hanya di tepi atas, memudar di ujung. Ini yang meniru cahaya datang
dari atas.

## 3. Tema gelap

Glass di latar gelap bukan glass terang yang digelapkan. Ia memakai lapisan
**putih rendah alpha** di atas latar gelap:

```css
.dark .glass {
  --glass-bg: oklch(1 0 0 / 0.06);
  --glass-border: oklch(1 0 0 / 0.12);
  --glass-shadow: 0 12px 32px -16px oklch(0 0 0 / 0.6);
  backdrop-filter: blur(16px) saturate(120%);
}
```

Perhatikan: blur naik (12 → 16px) dan saturasi turun (140% → 120%). Di latar
gelap, blur lebih besar terasa lebih dalam, dan saturasi tinggi terlihat
norak.

## 4. Varian material

```css
.glass--clear {
  --glass-bg: oklch(1 0 0 / 0.28);
  backdrop-filter: blur(20px) saturate(160%);
}

.glass--tinted {
  --glass-bg: oklch(0.62 0.14 250 / 0.42);
  --glass-border: oklch(1 0 0 / 0.32);
}

.glass--solid {
  --glass-bg: oklch(1 0 0 / 0.88);
  backdrop-filter: blur(8px);
}
```

| Varian | Kapan |
|---|---|
| `clear` | Di atas gambar atau warna kuat, butuh tembus pandang tinggi |
| `tinted` | Butuh identitas warna; teks tetap terbaca |
| `solid` | Butuh keterbacaan maksimum; blur hanya aksen |

## 5. Keterbacaan

Ini bagian yang paling sering gagal. Glass di atas latar ramai membuat teks
tak terbaca.

```css
.glass--readable {
  --glass-bg: oklch(1 0 0 / 0.82);
  backdrop-filter: blur(16px) saturate(140%);
  text-shadow: 0 1px 0 oklch(1 0 0 / 0.35);
}
```

Aturan:

1. **Alpha latar ≥ 0.78** kalau di atasnya ada teks isi.
2. **Uji kontras pada latar terburuk**, bukan latar rata-rata. Taruh glass
   di atas bagian paling gelap dari gambar latar, lalu ukur.
3. **`text-shadow` tipis** membantu di tepi, tapi tidak menggantikan kontras
   yang cukup.

Lihat `frontend-taste/references/a11y.md` untuk rumus kontras.

## 6. Gerak

Glass tanpa gerak terasa seperti kotak plastik. Satu gerakan kecil sudah
cukup:

```css
.glass--pressable {
  transition: transform 120ms cubic-bezier(0.22, 1, 0.36, 1),
              box-shadow 120ms cubic-bezier(0.22, 1, 0.36, 1);
}
.glass--pressable:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 28px -14px oklch(0.2 0 0 / 0.28);
}
.glass--pressable:active {
  transform: translateY(0);
}
```

Hanya `transform` dan `box-shadow` pada hover (dua properti, bukan
`transition-all`). Detail: `frontend-motion/references/perf.md`.

## 7. Jalan keluar untuk perangkat lemah

`backdrop-filter` mahal. Sediakan cara mematikannya:

```css
@media (prefers-reduced-transparency: reduce) {
  .glass {
    --glass-bg: oklch(1 0 0 / 0.96);
    backdrop-filter: none;
  }
  .dark .glass {
    --glass-bg: oklch(0.24 0 0 / 0.96);
  }
}
```

Dan escape hatch manual:

```css
html[data-no-blur] .glass {
  backdrop-filter: none;
  -webkit-backdrop-filter: none;
  --glass-bg: oklch(1 0 0 / 0.96);
}
```

Satu atribut di `<html>` mematikan seluruh blur. Ini yang membuat glass
aman dipakai di aplikasi nyata.

## 8. Batas pemakaian

| Situasi | Pakai glass CSS? |
|---|---|
| Toolbar mengapung di atas konten | ya |
| Kartu di atas gambar | ya |
| Header sticky | ya |
| Tabel data | tidak — pemburaman mengganggu pemindaian |
| Formulir panjang | tidak — label sulit dibaca |
| Halaman dengan banyak teks | tidak |
| Perangkat kelas bawah | hanya dengan `data-no-blur` |

Aturan: **glass untuk satu sampai tiga elemen per layar.** Kalau semuanya
glass, tidak ada yang terlihat seperti kaca — semuanya hanya terlihat buram.

## 9. Migrasi ke Liquid Glass

Kalau nanti boleh memakai WebGL:

1. Pasang lewat CLI (`liquid-glass.md`).
2. Ganti `.glass` pada elemen interaktif dengan komponen registry.
3. Biarkan `.glass` untuk permukaan statis yang tidak butuh pembiasan.
4. Pertahankan `data-no-blur` sebagai jalan keluar.

Keduanya bisa hidup bersama: registry untuk kontrol, CSS untuk latar.

## Daftar periksa

- [ ] `saturate()` disertakan bersama `blur()`
- [ ] Batas semi-transparan, bukan abu-abu solid
- [ ] Alpha ≥ 0.78 untuk permukaan berteks
- [ ] Kontras diuji pada latar terburuk
- [ ] Tema gelap memakai alpha putih rendah, bukan pembalikan
- [ ] Hanya `transform` dan `box-shadow` yang dianimasikan
- [ ] `prefers-reduced-transparency` dihormati
- [ ] Escape hatch `data-no-blur` tersedia
- [ ] Maksimum tiga elemen glass per layar
- [ ] Diuji di perangkat tanpa dukungan `backdrop-filter`
