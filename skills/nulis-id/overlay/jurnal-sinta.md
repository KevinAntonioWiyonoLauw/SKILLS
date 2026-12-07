# Overlay: Jurnal Nasional (SINTA)

Konvensi jurnal Indonesia cukup seragam, tetapi **pedoman penulis (author
guidelines)** di halaman jurnal selalu menang. Ambil PDF pedomannya, bukan
mengandalkan ingatan.

## Struktur naskah

```
Judul
Abstrak (ID) + kata kunci
Abstrak (EN) + keywords      ← banyak jurnal mewajibkan
1. Pendahuluan
2. Metode
3. Hasil dan Pembahasan     ← biasanya digabung
4. Simpulan
Ucapan Terima Kasih          ← opsional
Daftar Pustaka
```

Bagian "Tinjauan Pustaka" jarang berdiri sendiri. Literatur disebar di
pendahuluan (untuk membangun kesenjangan) dan di pembahasan (untuk
konfrontasi).

## Panjang

| Item | Rentang lazim |
|---|---|
| Total naskah | 4.000–8.000 kata |
| Abstrak | 150–250 kata |
| Pendahuluan | 600–1.200 kata |
| Metode | 700–1.200 kata |
| Hasil dan Pembahasan | 1.500–3.000 kata |
| Simpulan | 150–300 kata |
| Daftar pustaka | 20–40 entri |

## Abstrak: satu paragraf, bukan empat

Lihat `../references/id/bagian/abstrak.md`. Kesalahan paling sering di
jurnal Indonesia: abstrak berlabel **Latar Belakang / Metode / Hasil /
Simpulan** dalam empat paragraf. Sebagian jurnal masih menerima, tetapi
format satu paragraf adalah standar internasional dan makin banyak
diminta.

## Sitasi

| Gaya | Bidang | Contoh |
|---|---|---|
| APA 7 | Sosial, pendidikan, ekonomi, psikologi | (Santoso, 2024) |
| IEEE | Teknik, informatika | [12] |
| Vancouver | Kedokteran, kesehatan | (1) |

**Konsistensi lebih penting dari pilihan gaya.** Jangan campur APA dan
IEEE dalam satu naskah. Ini kesalahan yang langsung terlihat.

Aturan APA 7 yang sering salah:

```
✓ (Santoso, 2024)              dua penulis: (Santoso & Wijaya, 2024)
✓ Santoso (2024) menyatakan…   tiga+: (Santoso et al., 2024)
✓ (Santoso, 2024, hlm. 45)     kutipan langsung
✗ (Santoso, 2024, p. 45)       "p." itu gaya lain
✗ [Santoso, 2024]              kurung siku untuk APA
```

## Hasil dan Pembahasan digabung

Bentuk yang bekerja di jurnal Indonesia: **subjudul per temuan**, bukan
satu blok besar.

```
3. Hasil dan Pembahasan
   3.1 Latensi pada Beban Baca Dominan
   3.2 Error Rate dan Konsistensi Replika
   3.3 Penalti Jalur Tulis
   3.4 Perbandingan dengan Penelitian Terdahulu
```

Setiap subjudul: satu temuan, satu tabel atau gambar, satu paragraf
mekanisme, satu paragraf konfrontasi literatur.

## Tata letak tabel

- **Three-line table** (booktabs): garis atas, garis header, garis bawah.
  Tanpa garis vertikal.
- Satuan di header kolom: `Latensi (ms)`.
- `N` dan interval kepercayaan eksplisit.
- Catatan di bawah tabel.
- Ukuran font tabel biasanya satu tingkat lebih kecil dari badan.

Di LaTeX:

```latex
\begin{table}[htbp]
\centering
\caption{Latensi pada dua konfigurasi cache}
\label{tab:latensi}
\begin{tabular}{lrr}
\toprule
Konfigurasi & Latensi p95 (ms) & Error rate (\%) \\
\midrule
Cache lokal        & 412 & 2,4 \\
Cache terdistribusi & 138 & 0,7 \\
\bottomrule
\end{tabular}
\end{table}
```

## Gambar

- Format vektor (`.pdf`, `.eps`) untuk LaTeX; `.png` 300 dpi untuk Word.
- Tanpa judul di dalam gambar.
- Sumbu berlabel dengan satuan.
- Legenda di luar area plot bila memungkinkan.
- Rujuk di prosa: `(Gambar 1)` atau `Gambar 1 menunjukkan…`

## Daftar pustaka

- Minimal 80% terbitan **10 tahun terakhir** untuk bidang cepat berubah
  (informatika, teknologi). Bidang lain lebih longgar.
- Minimal 30% artikel jurnal, bukan semua buku.
- Hindari sitasi ke blog tanpa penulis jelas.
- Setiap entri **wajib** disitasi di badan naskah, dan sebaliknya.
- DOI dicantumkan bila ada.

Kesalahan yang langsung terlihat reviewer: daftar pustaka 45 entri, tetapi
hanya 28 yang disitasi.

## Etika dan pelaporan

| Item | Wajib |
|---|---|
| Konflik kepentingan | Pernyataan eksplisit, meski "tidak ada" |
| Sumber dana | Sebut nomor hibah bila ada |
| Persetujuan etik | Untuk penelitian melibatkan manusia/hewan |
| Ketersediaan data | Sebut repositori atau alasan tidak tersedia |
| Kontribusi penulis | Untuk jurnal yang mensyaratkan |
| Similarity check | Biasanya < 20–25%; ikuti aturan jurnal |

## Alur kerja

```bash
# periksa naskah sebelum submit
python scripts/manuscript_check.py naskah.docx --stage final -v

# terbitkan receipt, lalu tulis balik koreksi sebagai Track Changes
python scripts/manuscript_check.py naskah.docx --receipt-out receipt.json
python scripts/docx_track_changes.py --docx naskah.docx \
    --edits edits.json --receipt receipt.json
```

Untuk `.tex`, lint bekerja langsung pada berkas sumber:

```bash
python scripts/lint_id.py naskah.tex --stage final
```

Blok `tabular`, `figure`, `lstlisting`, dan matematika otomatis dilewati
oleh ekstraktor.

## Sebelum submit: daftar periksa

- [ ] Sesuai batas kata jurnal
- [ ] Abstrak ID dan EN, keduanya dengan kata kunci
- [ ] Gaya sitasi seragam di seluruh naskah
- [ ] Setiap entri daftar pustaka disitasi, dan sebaliknya
- [ ] Tabel three-line, satuan di header
- [ ] Gambar vektor atau 300 dpi
- [ ] Format angka Indonesia (`0,95`, `12.500`)
- [ ] Nama penulis, afiliasi, email sesuai template
- [ ] Pernyataan konflik kepentingan
- [ ] Similarity check di bawah ambang jurnal
- [ ] `manuscript_check.py --stage final` bersih