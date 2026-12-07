# Tipografi

Tipografi adalah tempat paling cepat terlihat apakah sebuah antarmuka
diputuskan atau dirakit. Satu skala yang dipatuhi mengalahkan lima font yang
dipilih satu per satu.

## Dua keluarga, tidak lebih

| Peran | Keluarga | Kenapa |
|---|---|---|
| UI dan isi | Sans dengan tinggi-x besar | Terbaca di 13-16px. Inter, Geist, Public Sans, Source Sans 3 |
| Kode dan angka teknis | Mono | Keselarasan digit. JetBrains Mono, Geist Mono, IBM Plex Mono |

Font display terpisah sah dipakai, tapi itu sudah **dua** keluarga plus mono
= tiga, dan tiga adalah batas keras. Gaya rumah memakai Inter untuk UI dan
Geist untuk display, keduanya variable, dimuat dari paket lokal
(`@fontsource-variable/…`), bukan dari CDN pihak ketiga.

Kalau ragu: satu keluarga. Hierarki dari ukuran dan berat, bukan dari
kepribadian font.

## Skala

Rasio 1.2 untuk UI padat, 1.25 untuk halaman baca, 1.333 untuk pemasaran.
Enam sampai delapan langkah cukup untuk seluruh aplikasi.

```css
/* UI padat, base 14px, rasio ~1.2 */
--text-2xs: 11px;   /* badge, penanda — bukan untuk dibaca lama */
--text-xs:  12px;   /* label, keterangan tabel */
--text-sm:  13px;   /* isi tabel, teks sekunder */
--text-md:  14px;   /* isi utama aplikasi */
--text-lg:  16px;   /* isi utama halaman baca */
--text-xl:  20px;   /* judul bagian */
--text-2xl: 24px;   /* judul halaman */
--text-3xl: 32px;   /* display */
```

Jangan menambahkan 15px dan 17px. Kalau terasa "agak kecil", yang salah
adalah measure atau line-height, bukan ukurannya.

## Satu keputusan, bukan empat

Cara paling rapi: setiap langkah tipografi adalah **satu token gabungan**
yang membawa ukuran, line-height, tracking, dan berat sekaligus.

```css
--text-body-sm: 0.8125rem;
--text-body-sm--line-height: 1.25rem;
--text-body-sm--letter-spacing: 0em;
--text-body-sm--font-weight: 400;
```

Lalu pemakaiannya satu kelas: `text-body-sm`. Tidak ada kesempatan salah
kombinasi, dan tidak ada empat utilitas yang bisa tidak sinkron.

Bandingkan dengan gaya template:

```html
<!-- empat keputusan terpisah, mudah tidak konsisten -->
<p class="text-sm leading-5 tracking-tight font-medium">
```

Detail lengkap pola ini, dengan angka nyata: `house-style.md` bagian 1.

## Line-height menurut peran, bukan menurut ukuran

| Peran | Line-height | Alasan |
|---|---|---|
| Display ≥ 32px | 1.05-1.15 | Baris panjang di teks besar melemahkan bentuk judul |
| Judul 20-32px | 1.2-1.3 | Cukup untuk dua baris tanpa terlihat renggang |
| Isi | 1.5-1.65 | Rentang nyaman untuk paragraf |
| Label satu baris | 1.2 | Tidak ada baris kedua untuk diatur |
| Tabel | 1.35 | Padat tapi tidak menempel |

`leading-none` pada paragraf adalah temuan (FT014).

## Measure

Baris yang bisa dibaca berisi **60-75 karakter**. Di bawah 45 mata melompat
terlalu sering; di atas 90 mata kehilangan tempat saat pindah baris.

```css
.prose { max-width: 65ch; }
```

`ch` mengikuti lebar karakter "0" pada font yang dipakai, jadi measure tetap
benar meski font berganti.

Untuk UI padat (tabel, panel) measure bukan patokan — kolom sempit justru
lebih baik.

## Berat

Tiga berat: 400 (isi), 500 (penekanan dan label), 600 (judul).

- **Jangan 700 untuk isi.** Terlalu berat di layar, dan menghapus ruang
  untuk penekanan.
- **Jangan 300 di bawah 18px.** Garis huruf hilang di layar non-retina.
- **`font-medium` adalah penekanan default**, bukan `font-semibold`. Kalau
  semua penekanan memakai 600, judul kehilangan keunggulan.

## Spasi huruf

| Kasus | Tracking |
|---|---|
| Display ≥ 40px | `-0.02em` sampai `-0.03em` |
| Judul 24-32px | `-0.01em` |
| Isi | `0` |
| Label kecil huruf kapital | `+0.04em` sampai `+0.06em` |
| Angka dalam tabel | `tabular-nums` (bukan tracking) |

`tracking-tight` pada teks di bawah 32px adalah temuan (FT013).

## Angka

Angka yang berjajar dalam kolom wajib `tabular-nums`. Tanpa itu digit "1"
lebih sempit dari "8" dan kolom bergoyang setiap nilai berubah.

```css
.tabular { font-variant-numeric: tabular-nums; }
```

Untuk nilai yang berubah cepat (timer, penghitung) ini bukan pilihan.

## Huruf kapital

- **Jangan mengapitalkan seluruh kalimat.** Kapital menghapus bentuk kata,
  dan pembaca berpengalaman membaca bentuk kata.
- **Kapital hanya untuk label pendek** (≤ 3 kata) dengan tracking positif.
- **Satu kicker kapital per halaman.** Lebih dari itu kehilangan fungsi
  pembeda (FT012).

## Fallback dan pemuatan

```css
--font-sans: "Inter Variable", ui-sans-serif, system-ui, -apple-system,
             "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
--font-mono: "Geist Mono", ui-monospace, "SF Mono", "Cascadia Code",
             Consolas, monospace;
```

1. **`font-display: swap`** untuk isi, `optional` untuk display.
2. **Maksimal dua berkas.** Setiap berkas menunda render pertama.
3. **Jangan CDN font pihak ketiga** kalau paket lokal tersedia.
4. **Sesuaikan metrik fallback** supaya tidak ada lompatan layout:

```css
@font-face {
  font-family: "Inter Variable";
  src: url("./inter.woff2") format("woff2-variations");
  font-weight: 100 900;
  font-display: swap;
  size-adjust: 100%;
  ascent-override: 90%;
  descent-override: 22%;
}
```

## Hierarki tanpa warna

1. **Ukuran** — lompatan minimal 1.2× untuk terlihat sebagai tingkat baru.
2. **Berat** — 400 vs 500 vs 600.
3. **Warna teks** — `--text-strong` → `--text` → `--text-muted`. Jangan turun
   ke `--text-subtle` untuk teks yang harus dibaca (FT005).
4. **Ruang** — jarak di atas judul lebih besar daripada jarak di bawahnya.
   Ini yang paling sering dilewatkan dan paling berpengaruh.
5. **Kapital dan tracking** — terakhir, dan hanya sekali per layar.

Empat yang pertama cukup untuk hampir semua kasus. Kalau masih butuh yang
kelima, hierarkinya belum terbentuk.

## Contoh penerapan

```html
<article class="max-w-[65ch]">
  <p class="text-xs font-medium uppercase tracking-[0.05em] text-[var(--text-muted)]">
    Catatan rilis
  </p>
  <h1 class="mt-3 text-3xl font-semibold leading-[1.1] tracking-[-0.02em] text-[var(--text-strong)]">
    Kurikulum 2026 sudah bisa dipetakan
  </h1>
  <p class="mt-4 text-lg leading-[1.6] text-[var(--text)]">
    Peta prasyarat untuk dua versi kurikulum, dengan pilihan target selesai
    tujuh atau delapan semester.
  </p>
</article>
```

Satu kicker, judul dengan tracking negatif, isi 1.6, measure 65ch, dan
hierarki dari ukuran + ruang — bukan dari warna.
