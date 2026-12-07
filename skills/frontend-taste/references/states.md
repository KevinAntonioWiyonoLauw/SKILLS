# State — tujuh yang wajib ada

Komponen yang hanya punya tampilan normal dan hover belum selesai. Bukan
"belum sempat" — belum selesai, dan itu harus ditulis di laporan gerbang.

## Tujuh state

| State | Muncul saat | Yang berubah |
|---|---|---|
| **default** | diam | — |
| **hover** | penunjuk di atas (perangkat presisi saja) | permukaan atau batas, bukan posisi |
| **focus-visible** | dicapai lewat papan ketik | cincin 2px + offset |
| **active** | sedang ditekan | 1-2px turun, atau permukaan lebih gelap |
| **disabled** | tidak bisa dipakai | kontras turun, kursor `not-allowed` |
| **loading** | sedang bekerja | teks diganti, tidak bisa ditekan lagi |
| **error** | masukan tidak sah | batas + pesan, bukan hanya warna |

Tambahan yang sering terlewat: **empty** (belum ada data), **readonly**,
**selected**, **dragging**. Pakai kalau relevan.

## Hover

```css
@media (hover: hover) and (pointer: fine) {
  .btn:hover { background: var(--accent-hover); }
}
```

Media query-nya bukan hiasan: di perangkat sentuh `:hover` menempel setelah
ketukan dan membuat tombol terlihat aktif padahal tidak.

Yang berubah saat hover: **permukaan, batas, atau bayangan**. Bukan ukuran
(FT025), bukan posisi.

## Focus

Cincin fokus tidak boleh hilang. Boleh diganti, tidak boleh dihilangkan
(FT024).

```css
.btn:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
```

- **`:focus-visible`, bukan `:focus`.** `:focus` muncul saat klik tetikus
  dan mengganggu; `:focus-visible` hanya untuk papan ketik.
- **Offset 2px.** Cincin yang menempel ke tepi hilang di latar berwarna.
- **Kontras cincin ≥ 3:1** terhadap latar sekitarnya.
- **Jangan `outline: none` tanpa pengganti.** Kalau desain butuh cincin
  dalam, pakai `box-shadow: inset 0 0 0 2px`.

Untuk komponen ber-`overflow: hidden` (kartu, tab), cincin di dalam lebih
aman:

```css
.tab:focus-visible {
  outline: none;
  box-shadow: inset 0 0 0 2px var(--accent);
}
```

## Active

```css
.btn:active { transform: translateY(1px); }
```

Satu sampai dua piksel. Lebih dari itu terasa rusak. Alternatif tanpa
transform: permukaan satu langkah lebih gelap.

`transform` aman; `margin` atau `top` memicu reflow.

## Disabled

```css
.btn:disabled {
  background: var(--surface-sunken);
  color: var(--text-disabled);
  cursor: not-allowed;
}
```

1. **Kontras teks disabled boleh di bawah 4.5:1** — pengecualian WCAG untuk
   kontrol nonaktif. Tapi jangan di bawah 2.5:1; pengguna mengira teksnya
   rusak.
2. **Pakai `disabled` hanya kalau memang tidak bisa dipakai.** Kalau tombol
   nonaktif karena validasi, lebih baik biarkan aktif lalu tampilkan pesan —
   pengguna tidak bisa menebak apa yang kurang.
3. **Jangan andalkan opacity saja.** `opacity-50` membuat teks dan latar
   sama-sama pudar dan hasilnya sering tak terbaca.

## Loading

```html
<button type="button" aria-busy="true" aria-live="polite">
  <span class="sr-only">Mengirim</span>
  <span aria-hidden="true" class="spinner"></span>
</button>
```

1. **Tidak bisa ditekan lagi** selama proses (`disabled` atau `aria-busy`),
   supaya tidak terkirim dua kali.
2. **Lebar tombol tidak berubah** saat teks diganti. Kunci dengan `min-width`
   atau ganti hanya isinya.
3. **Beri tahu pembaca layar** lewat `aria-live` atau teks tersembunyi.
4. **Jangan `animate-pulse` untuk semuanya** (FT027). Kalau prosesnya
   < 300ms, tidak perlu indikator apa pun.

Skeleton hanya kalau bentuk akhirnya diketahui:

```html
<div class="h-4 w-2/3 rounded bg-[var(--surface-sunken)]"></div>
```

Tanpa denyut. Denyut hanya untuk durasi tak terduga.

## Error

```html
<label for="email">Email</label>
<input
  id="email"
  type="email"
  aria-invalid="true"
  aria-describedby="email-error"
  class="border-[var(--danger)]"
/>
<p id="email-error" class="mt-1.5 text-xs text-[var(--danger)]">
  Alamat email belum lengkap. Contoh: nama@domain.ac.id
</p>
```

1. **Batas berubah warna + pesan muncul.** Warna saja tidak cukup (FT033).
2. **Pesan menyebut apa yang salah dan cara memperbaikinya.** "Input tidak
   valid" bukan pesan; ia hanya mengulang bahwa ada masalah.
3. **`aria-invalid` + `aria-describedby`** menghubungkan pesan dengan
   kolomnya.
4. **Fokus pindah ke kolom pertama yang salah** saat submit gagal.
5. **Error hilang saat diperbaiki**, bukan saat halaman dimuat ulang.

## Empty

Belum ada data bukan kesalahan. Tampilkan:

1. Apa yang akan muncul di sini.
2. Satu tindakan untuk memulainya.

```html
<div class="rounded-lg border border-dashed p-8 text-center">
  <p class="text-sm text-[var(--text-muted)]">
    Belum ada mata kuliah dipilih.
  </p>
  <button type="button" class="mt-3 text-sm font-medium text-[var(--accent)]">
    Pilih mata kuliah
  </button>
</div>
```

Jangan memakai ilustrasi besar untuk keadaan kosong yang akan terisi dalam
beberapa detik.

## Selected dan checked

Jangan hanya mengubah warna latar. Tambahkan penanda bentuk: centang, garis
tepi kiri, atau pergeseran 2px. Pengguna dengan buta warna tetap harus tahu
mana yang terpilih (FT033).

```css
.row[aria-selected="true"] {
  background: var(--accent-subtle);
  box-shadow: inset 2px 0 0 var(--accent); /* penanda bentuk */
}
```

## Matriks state

Tulis matriks ini untuk setiap komponen baru. Sel kosong = belum selesai.

| | default | hover | focus-visible | active | disabled | loading | error |
|---|---|---|---|---|---|---|---|
| Button | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| Input | ✓ | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| Card | ✓ | ✓ | ✓ | ✓ | — | — | — |
| Tab | ✓ | ✓ | ✓ | ✓ | ✓ | — | — |
| Row tabel | ✓ | ✓ | ✓ | ✓ | ✓ | — | — |

## Kesalahan yang paling sering

1. **Hover tanpa focus-visible.** Pemakai papan ketik tidak melihat posisinya
   (FT023).
2. **`outline-none`.** Fokus hilang (FT024).
3. **`transition-all`.** State berubah dengan menganimasikan `width` dan
   `color` sekaligus, memicu layout (FT017).
4. **Error hanya warna merah.** Tidak terbaca oleh buta warna (FT033).
5. **Loading tanpa penguncian.** Form terkirim dua kali.
6. **Disabled karena validasi.** Pengguna tidak tahu apa yang kurang.
