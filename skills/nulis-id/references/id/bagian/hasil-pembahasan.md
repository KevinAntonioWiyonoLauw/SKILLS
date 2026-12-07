# Bagian: Hasil dan Pembahasan

Dua bagian yang sering digabung di jurnal Indonesia (`Hasil dan Pembahasan`)
dan dipisah di skripsi. Aturan isinya sama: **hasil adalah angka, pembahasan
adalah makna.**

## Pemisahan yang harus dijaga

| Hasil | Pembahasan |
|---|---|
| Apa yang terukur | Kenapa itu terjadi |
| Angka + satuan | Perbandingan dengan literatur |
| Tabel, gambar, statistik | Mekanisme, batas keberlakuan |
| Tanpa interpretasi | Tanpa angka baru |

Kalimat `Hasil ini menunjukkan bahwa metode kami lebih baik` adalah
pembahasan yang salah tempat bila ditaruh di bagian hasil.

## Hasil: setiap angka harus punya rumah

Struktur paragraf hasil yang bekerja:

```
1. Apa yang diukur (satu kalimat)
2. Angkanya (satu kalimat, dengan satuan)
3. Arah dan besarnya perubahan (satu kalimat)
4. Rujukan ke tabel/gambar bila ada
```

```
✓ Latensi persentil ke-95 diukur pada kedua konfigurasi. Cache
  terdistribusi mencatat 138 ms, sedangkan cache lokal 412 ms.
  Selisihnya 274 ms atau turun 66,5% (Tabel 3).
```

Yang gagal:

```
✗ Hasil pengujian menunjukkan bahwa sistem yang dikembangkan telah
  berjalan dengan sangat baik dan memberikan performa yang memuaskan
  sesuai dengan yang diharapkan.
```

Empat belas kata, nol angka.

## Aturan angka

- **Selalu satuan.** `138` tanpa `ms` tidak berarti apa pun.
- **Selalu pembanding.** `138 ms` tanpa konfigurasi lain tidak
  menunjukkan apa-apa selain bahwa angkanya ada.
- **Desimal konsisten.** Satu desimal di seluruh tabel, bukan campur.
- **Format Indonesia.** `0,95` bukan `0.95`. `12.500` bukan `12,500`.
- **Jumlah digit bermakna.** Jangan laporkan `138,427 ms` bila pengukuran
  hanya presisi sampai milidetik.

Kode `ID005` dan `ID070` menangkap pelanggaran format.

## Pembahasan: pola yang bekerja

### Pola 1 — temuan, mekanisme, batas

```
Temuan:  Cache terdistribusi menurunkan latensi 66,5%.
Mekanisme: karena permintaan tidak lagi melakukan round-trip ke basis
         data untuk setiap pembacaan.
Batas:   Berlaku pada rasio baca ≥ 90%. Pada beban tulis dominan,
         penalti invalidasi menghapus keuntungan ini (§4.3).
```

Tiga bagian. Tanpa ketiganya, pembahasan menggantung.

### Pola 2 — konfrontasi literatur

```
Saputra (2024) melaporkan penurunan 40% pada konfigurasi serupa,
lebih rendah dari 66,5% yang kami catat. Perbedaan ini konsisten
dengan ukuran klaster yang lebih besar (5 vs 3 node) dan masa
berlaku cache yang lebih panjang (120 vs 60 detik).
```

Yang penting: **jelaskan perbedaannya**, jangan hanya menyebut bahwa
berbeda. Reviewer menandai paragraf yang melaporkan selisih tanpa
menjelaskan sumbernya.

### Pola 3 — hasil negatif

Hasil yang tidak mendukung hipotesis wajib dilaporkan. Menyembunyikannya
adalah pelanggaran, bukan strategi.

```
Cache lokal tidak menurunkan error rate; angkanya justru naik dari
2,4% ke 3,1%. Kenaikan ini berasal dari ketidakcocokan versi antar
replika, yang tidak muncul pada cache terdistribusi.
```

## Tabel dan gambar

### Tabel

- **Three-line table**: garis atas, garis bawah header, garis bawah isi.
  Tanpa garis vertikal, tanpa garis dalam.
- Setiap kolom punya satuan di header: `Latensi (ms)`, bukan `Latensi`.
- `N` dan `95% CI` eksplisit bila melaporkan statistik.
- Catatan tabel di bawah tabel, bukan di dalam sel.
- Prosa tidak mengulang isi tabel. Rujuk, lalu bahas yang penting.

```
✗ Tabel 3 menunjukkan latensi 412 ms pada cache lokal dan 138 ms
  pada cache terdistribusi, dengan error 2,4% dan 0,7%, dan
  throughput 1.200 dan 4.100 rps. (membaca ulang tabel)

✓ Cache terdistribusi memangkas latensi dua pertiga dan menurunkan
  error rate tiga kali lipat (Tabel 3). Yang paling menonjol adalah
  throughput: naik 3,4×, jauh di atas perkiraan dari penurunan latensi.
```

### Gambar

- Tanpa judul di dalam gambar. Judul di caption.
- Tanpa keterangan di dalam gambar. Keterangan di caption atau prosa.
- Legenda di luar area plot bila memungkinkan.
- Sumbu berlabel dengan satuan.
- Untuk >10 kategori: boxplot + jitter, bukan bar chart bertumpuk.

### Penomoran dan rujukan

```
Gambar 1, Gambar 2          bukan Gambar 1.1 (kecuali per bab)
Tabel 3                     bukan tabel 3
(lihat Tabel 3)             rujukan di prosa
```

Rujukan naskah seperti ini **meloloskan** `specificity_gate.py` sebagai
bukti. Itu sebabnya penting.

## Kesalahan khas hasil-pembahasan Indonesia

| Kesalahan | Perbaikan |
|---|---|
| Paragraf hasil tanpa satu angka pun | Tambahkan angka, atau pindahkan ke pembahasan. |
| `sangat baik`, `memuaskan`, `sesuai harapan` | Ganti dengan ukuran. |
| Angka tanpa satuan | Tambahkan satuan. |
| Membaca ulang tabel di prosa | Rujuk, lalu interpretasi. |
| Tidak ada perbandingan dengan literatur | Satu paragraf konfrontasi minimum. |
| Keterbatasan disembunyikan | Subbagian keterbatasan eksplisit. |
| Grafik bar untuk data kontinu | Pakai garis atau boxplot. |
| Satuan campur (detik dan ms) | Seragamkan. |

## Keterbatasan

Wajib ada, satu subbagian, tiga sampai lima butir. Bukan formalitas.

Bentuk yang benar:

```
Pengujian ini terbatas pada tiga hal. Pertama, beban uji dibangkitkan
secara sintetis dengan pola baca dominan; pola akses dunia nyata lebih
bervariasi. Kedua, klaster hanya tiga node, sehingga perilaku pada
skala puluhan node belum tercakup. Ketiga, seluruh node berada di satu
zona ketersediaan, sehingga penalti latensi lintas zona tidak terukur.
```

Bentuk yang salah:

```
✗ Penelitian ini memiliki keterbatasan, namun demikian hasilnya tetap
  dapat diandalkan dan memberikan kontribusi yang signifikan.
```

Yang kedua mengumumkan keterbatasan tanpa menyebut satu pun.

## Proporsi

Hasil dan pembahasan: **35–45%** dari total naskah jurnal. Bagian terbesar.
Kalau kurang dari 30%, biasanya pendahuluan atau tinjauan pustaka terlalu
gemuk. Kalau lebih dari 55%, biasanya pembahasan mengulang.`