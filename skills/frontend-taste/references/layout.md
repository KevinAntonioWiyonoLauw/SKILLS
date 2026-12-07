# Tata letak dan ritme

Tata letak yang terasa disengaja punya satu ciri: **jarak membentuk
kelompok yang benar**. Bukan grid yang rapi. Grid rapi dengan pengelompokan
salah tetap terasa acak.

## Skala spasi

Satu skala, kelipatan 4, berhenti di 64.

```
4  8  12  16  24  32  48  64
```

Semua jarak berasal dari sini. Kalau butuh 20px, pilih 16 atau 24 dan
perbaiki penyebabnya — biasanya padding di dalam yang terlalu besar.

## Hukum pengelompokan

> Jarak antar kelompok **selalu** lebih besar daripada jarak di dalam
> kelompok.

Ini satu-satunya aturan tata letak yang kalau dilanggar membuat segalanya
terasa salah tanpa bisa ditunjuk.

```html
<!-- salah: judul dan isinya berjarak sama dengan blok berikutnya -->
<h2 class="mb-4">Metode</h2>
<p class="mb-4">Eksperimen memakai data 18 bulan…</p>
<h2 class="mb-4">Hasil</h2>

<!-- benar: 12 di dalam, 32 antar kelompok -->
<h2 class="mb-3">Metode</h2>
<p class="mb-8">Eksperimen memakai data 18 bulan…</p>
<h2 class="mb-3">Hasil</h2>
```

## Ritme vertikal

Ritme seragam di semua bagian adalah monotoni, bukan konsistensi (FT018).
Variasikan menurut kepadatan isi:

| Isi bagian | Padding vertikal |
|---|---|
| Satu kalimat, satu tombol | 48-64px |
| Dua kolom teks | 64-96px |
| Tabel atau daftar panjang | 32-48px |
| Pemisah atau kutipan | 24-32px |

Bagian yang paling penting boleh mendapat ruang paling banyak. Itu bukan
ketidakkonsistenan — itu hierarki.

## Lebar kontainer

Tiga lebar, dipilih menurut isi:

```
--w-prose:   65ch        teks yang dibaca berurutan
--w-content: 1024px      formulir, pengaturan, artikel bergambar
--w-wide:    1280px      dasbor, tabel, galeri
```

Jangan satu lebar untuk semuanya. Teks selebar 1280px tidak terbaca; tabel
selebar 65ch tidak muat.

## Grid

```css
.grid-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 16px;
}
```

1. **`auto-fill` vs `auto-fit`** — `auto-fill` mempertahankan kolom kosong
   (kartu tetap selebar kartu), `auto-fit` meregangkan yang tersisa. Untuk
   daftar yang bisa berisi satu item, `auto-fit` membuat satu kartu selebar
   layar — biasanya bukan yang diinginkan.
2. **`minmax()` menentukan kapan kartu turun baris.** 260px adalah titik di
   mana judul dua baris dan satu tombol masih muat.
3. **`gap` sama di kedua sumbu.** Gap berbeda sumbu membuat grid terasa
   goyah.

## Kepadatan

Kepadatan adalah keputusan, bukan hasil samping.

| Mode | Tinggi baris | Padding sel | Font |
|---|---|---|---|
| Renggang | 48-56px | 16px | 14px |
| Normal | 40px | 12px | 14px |
| Padat | 32px | 8px | 13px |
| Sangat padat | 28px | 6px | 12px |

Alat kerja yang dipakai berjam-jam cenderung padat. Onboarding dan pemasaran
cenderung renggang. Satu aplikasi boleh punya dua mode kalau penggunanya
berbeda — tabel padat, halaman pengaturan renggang.

## Target sentuh

Minimum **44×44px** untuk apa pun yang bisa disentuh.

Kalau ikonnya 20px, jangan perbesar ikonnya — perbesar area tangkapnya:

```html
<button type="button" class="inline-flex h-11 w-11 items-center justify-center rounded-md">
  <svg class="h-5 w-5" aria-hidden="true">…</svg>
</button>
```

Untuk baris tabel yang bisa diklik, seluruh baris adalah target.

## Reflow

Urutan yang benar: **isi dulu, lalu kolom, lalu ukuran**.

```css
/* 1. isi menyesuaikan lebih dulu */
.panel { container-type: inline-size; }

/* 2. kolom mengikuti lebar wadah, bukan layar */
@container (min-width: 520px) {
  .panel-body { grid-template-columns: 1fr 1fr; }
}

/* 3. ukuran teks terakhir */
@media (min-width: 768px) {
  .hero-title { font-size: 32px; }
}
```

Media query pada lebar layar mengabaikan panel samping: panel 400px di layar
1440px mendapat tata letak lebar penuh yang tidak muat. Container query
memperbaikinya.

## Tinggi penuh

```css
/* salah */
.hero { height: 100vh; }

/* benar */
.hero { min-height: 100dvh; }
```

`100vh` di peramban seluler lebih tinggi dari area terlihat (bilah alamat
ikut dihitung), sehingga isi terpotong (FT020). `dvh` mengikuti viewport
dinamis.

Untuk panel yang harus pas tanpa gulir:

```css
.panel {
  height: 100dvh;
  display: grid;
  grid-template-rows: auto 1fr auto; /* header, isi, footer */
  overflow: hidden;
}
.panel-body { overflow-y: auto; }
```

## Posisi absolut

Absolut hanya untuk lapisan yang memang lepas dari alur:

- tooltip, popover, dropdown
- badge penanda pada ikon
- elemen dekoratif yang tidak membawa isi
- lapisan drag

Untuk menyusun elemen berurutan — judul di atas gambar, tombol di bawah teks
— pakai flex atau grid (FT021). Absolut pecah saat teks bertambah panjang
atau bahasa berganti.

## Z-index

Skala bernama saja:

```
base 0 · raised 10 · sticky 20 · overlay 30 · modal 40 · toast 50
```

`z-[9999]` adalah tanda konflik yang belum diselesaikan (FT022).

## Pemisahan tanpa garis

Garis adalah cara termudah dan paling sering berlebihan. Alternatifnya:

1. **Ruang** — cukup untuk memisahkan tanpa garis sama sekali.
2. **Latar bergantian** — `even:bg-[var(--surface-muted)]` pada baris tabel.
3. **Batas satu sisi** — garis atas pada header tabel, bukan seluruh sel.
4. **Berat huruf** — judul bagian lebih berat dari isinya.
5. **Indentasi** — isi masuk 16px dari judulnya.

Kalau tetap butuh garis, pakai 1px `--border` (alpha-16). Garis 2px solid
abu-abu gelap di antara dua blok putih hampir selalu terlalu banyak.

## Daftar periksa

- [ ] Semua jarak dari skala 4/8/12/16/24/32/48/64
- [ ] Jarak antar kelompok > jarak dalam kelompok, di setiap bagian
- [ ] Lebar kontainer sesuai isi (prose / content / wide)
- [ ] Target sentuh ≥ 44px
- [ ] Tidak ada `h-screen`; `min-h-dvh` bila butuh tinggi penuh
- [ ] Tidak ada absolut untuk elemen berurutan
- [ ] z-index dari skala bernama
- [ ] Diuji di 360px, 768px, 1440px
- [ ] Diuji dengan teks 200%
