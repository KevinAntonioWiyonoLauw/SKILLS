# Bagian: Metode

Kriteria tunggal: **pembaca yang kompeten bisa mengulang penelitian ini
tanpa bertanya apa pun.** Bila ada satu parameter yang hilang, bagian ini
gagal.

## Yang wajib ada

| Kategori | Yang harus disebut |
|---|---|
| Desain | Eksperimen / survei / studi kasus / kuasi-eksperimen |
| Subjek | Jumlah, kriteria inklusi-eksklusi, cara perolehan |
| Alat | Perangkat keras, perangkat lunak, versi persis |
| Prosedur | Urutan langkah, durasi tiap tahap |
| Instrumen | Kuesioner (dengan sumber validitas), sensor, dataset |
| Variabel | Apa diukur, bagaimana dioperasionalkan, skala |
| Analisis | Uji statistik, tingkat signifikansi, alat bantu |
| Etika | Persetujuan, anonimisasi, izin (bila melibatkan manusia) |

## Laras: pasif, lampau, tanpa persona

Metode adalah bagian paling pasif dalam naskah akademik Indonesia. Ini
**bukan** kelemahan — ini konvensi.

```
✓ Pengujian dilakukan pada klaster tiga node.
✓ Data dikumpulkan melalui kuesioner daring selama 14 hari.
✓ Latensi diukur pada persentil ke-50, ke-95, dan ke-99.

~ Kami menguji sistem pada klaster tiga node.        (boleh, lebih jarang)
✗ Saya menguji sistem pada klaster tiga node.        (hindari)
```

Jangan aktifkan pasif hanya karena terasa seperti terjemahan. Aturan
`ID082` melaporkan rasio sebagai informasi, bukan kesalahan.

## Tingkat detail

Uji: apakah pembaca bisa **membeli** perangkat yang sama dan
**menginstal** perangkat lunak versi yang sama dari bagian ini?

```
✗ Pengujian dilakukan menggunakan server berkinerja tinggi dengan
  konfigurasi yang memadai.

✓ Pengujian dilakukan pada 3 node, masing-masing 4 vCPU (Intel Xeon
  E5-2680 v4), RAM 8 GB, SSD NVMe 100 GB, jaringan 1 Gbps. Sistem
  operasi Ubuntu 22.04.3, Docker 24.0.7, Redis 7.2.3.
```

Yang pertama tidak bisa direplikasi. Yang kedua bisa.

**Versi selalu angka persis**, bukan "terbaru" atau "versi stabil
terakhir". Versi berubah; naskah tidak.

## Kalimat yang menyatakan batas

Metode yang jujur menyebut apa yang **tidak** dilakukan. Ini memperkuat,
bukan melemahkan.

```
Beban tulis tidak diuji; seluruh pengujian memakai pola baca dominan
(95% baca, 5% tulis). Hasil untuk pola tulis dominan belum dapat
disimpulkan dari eksperimen ini.
```

Kalimat seperti ini meloloskan `specificity_gate.py` karena membatasi
klaim, bukan memperluasnya.

## Ukuran sampel dan justifikasi

```
✗ Sampel diambil sebanyak mungkin agar hasilnya representatif.

✓ Ukuran sampel dihitung dengan uji daya (effect size 0,35; α = 0,05;
  daya 0,80) menghasilkan minimal 82 responden. Terkumpul 94, dan 7
  dikeluarkan karena data tidak lengkap, menyisakan 87.
```

Sebutkan:
- Dasar penentuan ukuran (rumus, tabel, atau rujukan)
- Jumlah yang terkumpul
- Jumlah yang gugur dan **alasannya**
- Jumlah akhir yang dianalisis

Angka yang tidak berjumlah (94 − 7 ≠ 87) adalah temuan pertama reviewer.

## Analisis

| Hal | Contoh penulisan |
|---|---|
| Uji | `Uji Mann-Whitney digunakan karena distribusi tidak normal (Shapiro-Wilk p < 0,05).` |
| Tingkat signifikansi | `Taraf signifikansi ditetapkan α = 0,05.` |
| Efek | `Effect size dilaporkan sebagai Cohen's d.` |
| Alat | `Analisis dijalankan dengan scikit-learn 1.4.0 dan SciPy 1.12.0.` |
| Koreksi | `Koreksi Bonferroni diterapkan untuk 6 perbandingan.` |

Jangan menulis `data dianalisis secara statistik` tanpa menyebut uji apa.

## Kesalahan khas metode Indonesia

| Kesalahan | Perbaikan |
|---|---|
| `metode yang digunakan adalah metode kuantitatif` | Sebut desain spesifik, bukan payungnya. |
| Tidak ada versi perangkat lunak | Cantumkan versi persis. |
| Populasi dan sampel tertukar | Populasi = keseluruhan; sampel = yang diambil. |
| Teknik sampling tidak disebut | Sebut: acak sederhana, purposif, snowball. |
| Instrumen tanpa validitas | Sebut sumber, atau hasil uji validitas-reliabilitas. |
| Prosedur berbentuk narasi mengalir | Pakai subjudul atau daftar bernomor. |
| Diagram alur tidak ada | Tambahkan bila ada ≥ 3 tahap bercabang. |

## Diagram alur

Bila prosedur punya percabangan atau iterasi, gambar diagramnya. Teks
linear gagal menjelaskan alur bercabang. Rujuk di prosa: `Alur penelitian
ditunjukkan pada Gambar 1.`

Penamaan: `Gambar 1`, `Tabel 1`, `Persamaan 1` — kapital, diikuti angka,
tanpa titik. Rujukan di prosa memakai bentuk sama.

## Yang tidak masuk metode

- Hasil (pindah ke bagian hasil)
- Interpretasi (pindah ke pembahasan)
- Tinjauan pustaka (pindah ke bab tersendiri)
- Justifikasi mengapa metode ini penting (satu kalimat boleh, satu
  paragraf tidak)