# Gaya rumah — DNA visual bawaan koleksi ini

Dokumen ini bukan contoh dari proyek lain. Ini **gaya rumah**: keputusan
visual yang sudah dipilih dan dipakai ulang, supaya setiap antarmuka yang
dibangun dengan skill ini punya titik awal yang tegas alih-alih mulai dari
template.

Anggap ini sebagai arah yang sudah ditentukan. Kalau brief menuntut arah
berbeda, `direction.md` menang — tapi berbeda harus disengaja, bukan
kebetulan.

Kutipan token CSS di bawah berasal dari AlignUI (MIT) dan dipakai ulang
sesuai lisensinya; lihat `../../ui-registry/references/attribution.md`.

---

## 1. Token teks gabungan — satu keputusan, bukan empat

Pola paling menentukan di sini. Alih-alih memilih ukuran, line-height,
tracking, dan berat secara terpisah di setiap tempat
(`text-sm leading-5 tracking-tight font-medium`), setiap langkah tipografi
adalah **satu token** yang membawa keempatnya:

```css
/* AlignUI, MIT */
--text-label-sm: 0.875rem;              /* 14px */
--text-label-sm--line-height: 1.25rem;  /* 20px */
--text-label-sm--letter-spacing: -0.006em;
--text-label-sm--font-weight: 500;
```

Pemakaiannya jadi `text-label-sm` — satu kelas, empat nilai, tidak bisa
salah kombinasi.

Tangga lengkapnya:

| Token | Ukuran | Line-height | Tracking | Berat |
|---|---|---|---|---|
| `text-title-h1` | 3.5rem / 56px | 4rem | -0.01em | 500 |
| `text-title-h2` | 3rem / 48px | 3.5rem | -0.01em | 500 |
| `text-title-h3` | 2.5rem / 40px | 3rem | -0.01em | 500 |
| `text-title-h4` | 2rem / 32px | 2.5rem | -0.005em | 500 |
| `text-title-h5` | 1.5rem / 24px | 2rem | 0 | 500 |
| `text-title-h6` | 1.25rem / 20px | 1.75rem | 0 | 500 |
| `text-label-xl` | 1.5rem / 24px | 2rem | -0.015em | 500 |
| `text-label-lg` | 1.125rem / 18px | 1.5rem | -0.015em | 500 |
| `text-label-md` | 1rem / 16px | 1.5rem | -0.011em | 500 |
| `text-label-sm` | 0.875rem / 14px | 1.25rem | -0.006em | 500 |
| `text-label-xs` | 0.75rem / 12px | 1rem | 0 | 500 |
| `text-label-2xs` | 0.6875rem / 11px | 1rem | 0 | 500 |

Empat hal yang bisa dipelajari:

1. **Dua tangga, bukan satu.** `title-*` untuk display (berhenti di h6),
   `label-*` untuk UI. Tidak ada percampuran.
2. **Tracking negatif hanya di atas 16px**, dan makin negatif makin besar.
   Di 11-12px tracking = 0. Ini kebalikan dari kebiasaan template.
3. **Berat 500 di semua langkah.** Penekanan dibangun dari ukuran dan warna,
   bukan dari berat. Karena itu `font-bold` tidak pernah perlu.
4. **Line-height mengecil relatif saat ukuran membesar** (1.14 di h1, 1.33
   di label-sm). Bukan satu angka untuk semua.

Kalau proyek belum punya token gabungan, buatlah. Empat utilitas terpisah di
setiap komponen adalah sumber inkonsistensi yang tidak pernah bisa diaudit.

---

## 2. Penamaan semantik bertingkat — peran + kekuatan + langkah

```
<peran>-<kekuatan>-<langkah>

bg-strong-950     bg-surface-800    bg-weak-50      bg-weak-25
text-strong-950   text-sub-600      text-soft-400   text-disabled-300
```

| Bagian | Arti |
|---|---|
| **peran** | `bg` / `text` / `border` — untuk apa nilainya dipakai |
| **kekuatan** | `strong` / `sub` / `soft` / `weak` / `disabled` — seberapa menonjol |
| **langkah** | `950` / `800` / `600` / `400` / `300` / `50` / `25` — posisi di skala |

Kenapa lebih baik dari `--gray-500`: nama itu **tidak bisa berbohong saat
tema berubah**. Di tema gelap, `bg-weak-50` tetap berarti "permukaan paling
lemah", meski nilainya berubah dari `neutral-50` menjadi `neutral-800`.

Bukti bahwa ini bekerja — blok tema gelap:

```css
/* AlignUI, MIT */
.dark {
  --color-bg-strong-950:  var(--color-neutral-0);   /* putih, di tema gelap */
  --color-bg-surface-800: var(--color-neutral-200);
  --color-bg-soft-200:    var(--color-neutral-700);
  --color-bg-weak-50:     var(--color-neutral-800);
  --color-bg-weak-25:     var(--color-neutral-900);
}
```

Tidak ada satu pun nama yang berubah. Yang berubah hanya pemetaan di lapis 2
— inilah yang dimaksud "tema gelap bukan pembalikan nilai" di `tokens.md`,
terbukti dengan angka.

Perhatikan juga arahnya: `weak-50` → `neutral-800` (lebih terang),
`weak-25` → `neutral-900` (lebih gelap). Urutan kekuatan **dibalik** di tema
gelap, karena di latar gelap permukaan yang lebih terang terasa lebih dekat.

---

## 3. Alpha sebagai tiga langkah tetap

```css
/* AlignUI, MIT */
--color-gray-alpha-24: #a3a3a33d;  /* 0.24 */
--color-gray-alpha-16: #a3a3a329;  /* 0.16 */
--color-gray-alpha-10: #a3a3a31a;  /* 0.10 */
```

| Alpha | Dipakai untuk |
|---|---|
| 24 (0.24) | cincin fokus, batas tegas |
| 16 (0.16) | batas samar, pemisah |
| 10 (0.10) | latar hover, isian halus |

Tidak ada alpha keempat. Kalau butuh lebih samar, yang salah adalah pemilihan
konteks, bukan skalanya.

---

## 4. Radius hanya dua

```css
/* AlignUI, MIT */
--radius-10: 0.625rem;  /* 10px */
--radius-20: 1.25rem;   /* 20px */
```

Dua nilai untuk seluruh aplikasi, ditambah `rounded-lg` bawaan untuk elemen
kecil. Ini lebih sedikit dari tiga yang disarankan `tokens.md`, dan justru
itu buktinya: **skala kecil yang dipatuhi mengalahkan skala besar yang
dilanggar.**

Nama token menyebut nilainya (`radius-10`), bukan perannya. Itu berbeda dari
saran `tokens.md` (`sm/md/lg`) dan sah selama radius tidak berubah menurut
tema — radius memang tidak berubah menurut tema.

---

## 5. Bayangan: sangat rendah, dua lapis

```css
/* AlignUI, MIT */
--shadow-regular-xs: 0 1px 2px 0 #0a0d1408;        /* alpha 0.03 */
--shadow-regular-sm: 0 2px 4px #1b1c1d0a;          /* alpha 0.04 */
--shadow-regular-md: 0 16px 32px -12px #0e121b1a;  /* alpha 0.10 */
```

Angka yang penting: **alpha 3-10%**, bukan 25%. Offset kecil, spread negatif
pada lapis terbesar (`-12px`), sehingga bayangan mengumpul di bawah objek
alih-alih menyebar sebagai kabut.

Bandingkan `shadow-2xl` bawaan Tailwind: `0 25px 50px -12px rgb(0 0 0 /
0.25)` — delapan kali lebih pekat. Itu sebabnya `shadow-2xl` pada kartu
terbaca sebagai buatan mesin (FT007): tidak ada sumber cahaya yang
menghasilkan bayangan sepekat itu pada objek yang menempel di permukaan.

---

## 6. Varian sebagai matriks, bukan string kelas

```tsx
// AlignUI, MIT
export const buttonVariants = tv({
  base: [
    "group relative inline-flex items-center justify-center whitespace-nowrap outline-none",
    "transition duration-200 ease-out focus:outline-none",
    "disabled:pointer-events-none disabled:bg-bg-weak-50 disabled:text-text-disabled-300",
  ],
  variants: {
    variant: { primary: "", neutral: "", "neutral-inverse": "", error: "" },
    mode: { filled: "", stroke: "ring-1 ring-inset", lighter: "", ghost: "" },
    size: {
      medium:  "h-10 gap-3 rounded-10 px-3.5 text-label-sm",
      small:   "h-9 gap-3 rounded-lg px-3 text-label-sm",
      xsmall:  "h-8 gap-2.5 rounded-lg px-2.5 text-label-sm",
      xxsmall: "h-7 gap-2.5 rounded-lg px-2 text-label-sm",
    },
  },
  compoundVariants: [
    {
      variant: "primary", mode: "filled",
      class: "bg-primary-base text-static-white hover:bg-primary-darker focus-visible:shadow-button-primary-focus",
    },
    // …kombinasi lain ditulis eksplisit
  ],
});
```

1. **Tiga sumbu** — `variant` (makna), `mode` (bobot visual), `size`
   (ukuran). Setiap sumbu punya pekerjaan sendiri; tidak ada tumpang tindih.
2. **`compoundVariants` ditulis eksplisit.** Kombinasi `primary + filled`
   punya kelas sendiri, bukan hasil penggabungan otomatis. Ini yang membuat
   setiap kombinasi benar-benar diputuskan.
3. **`transition duration-200 ease-out`**, bukan `transition-all` (FT017).
4. **`disabled:` didefinisikan di `base`**, jadi tidak mungkin lupa di satu
   varian.
5. **Ukuran memasukkan tinggi, gap, radius, padding, dan token teks
   sekaligus.** Satu kelas `size`, bukan lima utilitas yang bisa tidak
   sinkron.

Kalau proyek memakai `cn()` untuk menggabungkan kelas secara ad hoc,
komponennya akan punya matriks varian yang tidak pernah lengkap. Matriks
eksplisit membuat sel kosong terlihat.

---

## 7. Detail yang membedakan

Enam hal kecil yang masing-masing menghilangkan satu tanda "template".

### `:active` menurunkan opacity, bukan menggeser

```css
:is(button, a[href], [role="button"], [role="tab"], [role="menuitem"],
   [role="option"]):not(:disabled):not([aria-disabled="true"]):not([data-disabled]):active {
  opacity: 0.7;
}
```

Satu aturan untuk semua kontrol, dengan pengecualian yang benar. Tidak ada
`transform: scale(0.98)` di 30 komponen.

### Input 16px di perangkat sentuh

```css
@media (any-pointer: coarse) {
  input, textarea, select { font-size: max(16px, 1em); }
}
```

Mencegah Safari iOS memperbesar halaman saat kolom difokus.

### `prefers-reduced-motion` sebagai kill-switch global

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
    animation-duration: 0.01ms !important;
  }
}
```

Ditulis sekali di akar, bukan diulang di setiap komponen.

### Escape hatch untuk perangkat lemah

```css
html[data-no-blur] .backdrop-blur-\[10px\] { backdrop-filter: none; }
```

Satu atribut di `<html>` mematikan seluruh efek blur. Cara memberi jalan
keluar tanpa menulis ulang komponen.

### `hover` hanya untuk perangkat presisi

```css
@custom-variant hover {
  @media (hover: hover) and (pointer: fine) {
    &:hover { @slot; }
  }
}
```

Seluruh `hover:` di proyek otomatis mati di perangkat sentuh. Satu tempat,
berlaku global.

### Cursor sebagai preferensi, bukan bawaan

```css
:root { --interactive-cursor: default; }
```

Kursor bisa diganti dari satu variabel. Default-nya `default`, bukan
`pointer` — pilihan yang disengaja dan bisa dibantah, tapi setidaknya
diputuskan.

---

## 8. Disiplin provenance

Berkas yang bukan tulisan sendiri membawa header di **baris pertama**:

```tsx
// Adapted from AlignUI Button v1.2. MIT. See THIRD_PARTY_NOTICES.md.
```

Dan ada tiga berkas yang menjaganya:

| Berkas | Isi |
|---|---|
| `THIRD_PARTY_NOTICES.md` | daftar lisensi pihak ketiga, versi, tautan |
| `LICENSE` | lisensi proyek sendiri |
| `docs/adr/` (opsional) | kenapa pustaka itu dipilih, apa yang diubah |

Aturan yang bisa langsung dipakai: **asal-usul ditulis di berkasnya, bukan di
commit message.** Commit hilang saat repo berpindah tangan; header berkas
tidak.

Bentuk lengkapnya: `../../ui-registry/references/attribution.md`.

---

## 9. Batas dokumen ini

Yang ada di sini adalah **keputusan**, dalam bentuk yang bisa diterapkan ke
proyek apa pun dengan merek apa pun. Yang tidak ada:

| Tidak ada | Alasan |
|---|---|
| Berkas komponen utuh | Terikat stack tertentu; yang berguna adalah polanya |
| Palet merek lengkap | Warna merek bukan prinsip |
| Skema routing, state graph, fitur produk | Bukan urusan desain |
| Path absolut | Melanggar portabilitas skill |

Kalau butuh palet, turunkan dari sumbu di `direction.md`. Kalau butuh
komponen, pasang dari registry (`ui-registry`) atau bangun dengan matriks
varian di atas.

---

## Ringkasan yang bisa dipakai besok

1. Token teks gabungan: satu kelas membawa ukuran + line-height + tracking +
   berat.
2. Nama semantik tiga bagian: `peran-kekuatan-langkah`.
3. Alpha tiga langkah: 24 / 16 / 10.
4. Radius dua nilai, dipatuhi.
5. Bayangan alpha 3-10%, dua lapis, spread negatif.
6. Varian sebagai matriks eksplisit dengan `compoundVariants`.
7. `:active` lewat opacity, `hover` hanya di perangkat presisi,
   `prefers-reduced-motion` global, escape hatch `data-no-blur`.
8. Provenance di baris pertama setiap berkas turunan.
