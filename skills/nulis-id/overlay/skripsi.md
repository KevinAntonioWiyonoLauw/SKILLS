# Overlay: Skripsi / Tesis / Disertasi

Berbeda dari jurnal: ada bab, ada pembimbing, dan **pedoman kampus selalu
menang** atas konvensi umum. Overlay ini hanya dipakai bila pedoman kampus
tidak mengatur hal yang sama.

## Struktur bab

### Skripsi (S1) — 5 bab

```
BAB I    PENDAHULUAN
         1.1 Latar Belakang
         1.2 Rumusan Masalah
         1.3 Tujuan Penelitian
         1.4 Manfaat Penelitian
         1.5 Batasan Penelitian
BAB II   TINJAUAN PUSTAKA
         2.1 Landasan Teori
         2.2 Penelitian Terdahulu
         2.3 Kerangka Pemikiran
         2.4 Hipotesis (bila kuantitatif)
BAB III  METODE PENELITIAN
BAB IV   HASIL DAN PEMBAHASAN
BAB V    SIMPULAN DAN SARAN
```

### Tesis / Disertasi — tambahan

- Bab 2 lebih dalam, dengan subbab per variabel/konsep
- Disertasi: tambahkan bab orisinalitas/kebaruan, atau nyatakan di Bab 1
- Tesis terapan: boleh struktur berbeda (mis. perancangan + pengujian)

## Perbedaan mendasar dari artikel jurnal

| Aspek | Skripsi | Jurnal |
|---|---|---|
| Persona | `Penulis` lebih lazim dari `kami` | `Kami` lazim |
| Panjang | 15.000–60.000 kata | 4.000–8.000 kata |
| Tinjauan pustaka | Bab penuh | Satu-dua paragraf |
| Metode | Detail, dengan lampiran instrumen | Ringkas, cukup untuk replikasi |
| Keterbatasan | Subbab di Bab 4 atau Bab 5 | Subbagian di pembahasan |
| Hasil & pembahasan | Boleh dipisah (4.1 Hasil, 4.2 Pembahasan) | Biasanya digabung |

## Persona

```
✓ Penulis berpendapat bahwa …        (paling lazim di skripsi)
✓ Penelitian ini menunjukkan …        (netral)
~ Kami menemukan …                    (boleh, tapi bukan default)
✗ Saya menemukan …                    (hindari di naskah formal)
```

Jangan campur `penulis` dan `kami` dalam satu bab. Pilih satu.

## Rumusan masalah

Satu kalimat tanya per pertanyaan, dan jumlahnya harus sama dengan tujuan
dan jumlah simpulan. Ketidaksesuaian ini adalah temuan paling sering
penguji.

```
Rumusan:  Apakah cache terdistribusi menurunkan latensi baca?
Tujuan:   Menguji pengaruh cache terdistribusi terhadap latensi baca.
Simpulan: Cache terdistribusi menurunkan latensi persentil ke-95 sebesar
          66,5% pada rasio baca 95%.
```

Tiga kalimat, tiga posisi, satu benang. Kalau simpulan tidak menjawab
rumusan, ada yang hilang di tengah.

## Batasan penelitian

Wajib ada di Bab 1, bukan hanya di akhir. Bentuk yang benar:

```
Penelitian ini dibatasi pada tiga hal: (1) beban uji sintetis dengan
pola baca dominan, (2) klaster tiga node pada satu zona ketersediaan,
dan (3) satu sistem operasi dan satu versi Redis. Hasil di luar batas
tersebut tidak diklaim.
```

Bukan:

```
✗ Penelitian ini dibatasi agar pembahasan tidak terlalu luas.
```

## Konvensi format yang sering diminta

Cek pedoman kampus untuk masing-masing — ini **bervariasi**:

| Item | Varian yang lazim |
|---|---|
| Spasi | 1,5 atau 2,0 |
| Margin | 4-4-3-3 atau 3-3-3-3 (cm) |
| Font | Times New Roman 12 atau Arial 11 |
| Sitasi | APA 7 atau IEEE (tergantung bidang) |
| Penomoran bab | `BAB I` atau `BAB 1` |
| Nomor halaman | bottom center atau top right |
| Daftar pustaka | `DAFTAR PUSTAKA` atau `REFERENSI` |

Jangan menebak. Ambil pedoman dari prodi. Bila tidak ada, APA 7 adalah
pilihan paling aman untuk ilmu sosial, IEEE untuk teknik.

## Yang paling sering disorot penguji

| Sorotan | Perbaikan |
|---|---|
| Rumusan masalah ≠ simpulan | Petakan satu-satu sebelum sidang. |
| Tinjauan pustaka hanya daftar ringkasan | Sintesis: apa yang setuju, apa yang bertentangan. |
| Metode tidak cukup detail | Uji: bisa direplikasi? |
| Hasil tanpa pembahasan | Setiap temuan perlu mekanisme + perbandingan. |
| Simpulan mengulang abstrak | Simpulan menjawab; abstrak meringkas. |
| Tidak ada keterbatasan | Subbab eksplisit. |
| Sitasi tidak ada di daftar pustaka | Cek silang sebelum cetak. |
| Daftar pustaka ada tapi tidak disitasi | Sama seriusnya. |
| Istilah berganti antar bab | Pakai `terminology_ledger.py`. |
| Angka berbeda antar bab | Cek silang angka kunci. |

## Alur kerja yang disarankan

1. **Sebelum menulis bab:** kunci istilah.
   ```bash
   python scripts/terminology_ledger.py --ledger istilah.json scan draf/bab1.docx
   ```
2. **Per bab selesai:** periksa.
   ```bash
   python scripts/manuscript_check.py draf/bab1.docx --stage revise -v
   ```
3. **Sebelum menyerahkan ke pembimbing:** mode final.
   ```bash
   python scripts/manuscript_check.py draf/ --stage final
   ```
4. **Konsistensi lintas bab:** periksa istilah di semua berkas sekaligus.
   ```bash
   python scripts/terminology_ledger.py --ledger istilah.json check draf/bab4.docx
   ```

## Yang tidak bisa diperiksa mesin

- Keselarasan rumusan–tujuan–simpulan (perlu dibaca manusia)
- Kualitas sintesis tinjauan pustaka
- Ketepatan metode dengan pertanyaan penelitian
- Kelayakan pembahasan terhadap teori di Bab 2

Lint hanya menangkap permukaan. Penguji menilai kedalaman.