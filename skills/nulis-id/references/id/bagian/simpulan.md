# Bagian: Simpulan

Simpulan **bukan** ringkasan. Simpulan adalah jawaban atas pertanyaan
penelitian, dinyatakan dalam kalimat yang bisa dibantah.

## Tiga aturan mutlak

1. **Tidak ada informasi baru.** Semua yang disimpulkan harus sudah
   dibuktikan di hasil.
2. **Tidak ada sitasi.** Simpulan adalah suara penulis tentang data
   sendiri.
3. **Tidak ada angka baru.** Angka yang dipakai harus sudah muncul.

Melanggar salah satunya adalah kesalahan yang paling sering ditandai
reviewer.

## Buka dengan jawaban, bukan dengan pengumuman

```
✗ Dapat disimpulkan bahwa berdasarkan hasil penelitian dan pembahasan
  yang telah diuraikan pada bab sebelumnya, maka dapat ditarik
  kesimpulan sebagai berikut.

✓ Cache terdistribusi menurunkan latensi persentil ke-95 sebesar 66,5%
  dan error rate dari 2,4% ke 0,7% pada rasio baca 95%. Keuntungan itu
  hilang pada beban tulis dominan.
```

Yang pertama: 26 kata, nol informasi, tiga pembungkus. Yang kedua:
langsung menjawab.

Kode `ID060` menangkap `dapat disimpulkan bahwa`.

## Struktur

| Kalimat | Isi |
|---|---|
| 1 | Jawaban utama, dengan angka |
| 2 | Kondisi keberlakuan |
| 3 | Temuan sekunder (bila ada) |
| 4 | Batas yang tidak terjawab |

Empat kalimat untuk satu penelitian sederhana. Tiga paragraf untuk
disertasi dengan beberapa pertanyaan penelitian.

## Format per pertanyaan penelitian

Bila pendahuluan mengajukan tiga pertanyaan, simpulan menjawab tiga-tiganya
dengan urutan sama. Ini bentuk yang paling mudah diperiksa reviewer.

```
Penelitian ini mengajukan tiga pertanyaan. Pertama, apakah cache
terdistribusi menurunkan latensi? Ya, sebesar 66,5% pada persentil
ke-95. Kedua, apakah penurunan itu bertahan pada beban tulis tinggi?
Tidak; penalti invalidasi 18 ms menghapus keuntungan pada rasio tulis
di atas 40%. Ketiga, apakah biaya konsistensinya sebanding? Ya, selama
masa berlaku cache di bawah 120 detik.
```

## Implikasi: satu paragraf, bukan tiga

Implikasi praktis berbeda dari simpulan. Simpulan tentang data; implikasi
tentang dunia.

```
Implikasi praktisnya terbatas: pemilihan strategi cache sebaiknya
mengikuti rasio baca-tulis layanan, bukan mengikuti tren arsitektur.
Untuk layanan inventori dengan pola baca dominan seperti yang diuji,
cache terdistribusi layak dipertimbangkan; untuk layanan transaksi,
tidak.
```

Jangan menulis `hasil penelitian ini diharapkan dapat memberikan
kontribusi bagi perkembangan ilmu pengetahuan`. Itu bukan implikasi, itu
kalimat yang bisa dipakai di naskah apa pun.

## Saran penelitian lanjutan

Singkat, spesifik, dan lahir dari keterbatasan — bukan dari daftar
keinginan.

```
✗ Penelitian selanjutnya diharapkan dapat mengembangkan sistem ini
  lebih lanjut dengan fitur yang lebih lengkap dan melakukan pengujian
  pada skala yang lebih besar.

✓ Dua perluasan yang layak: (a) pengujian pada klaster lintas zona
  untuk mengukur penalti latensi jaringan, dan (b) perbandingan dengan
  cache terdistribusi yang memakai protokol konsistensi lebih lemah
  (mis. eventual) untuk melihat titik henti keuntungannya.
```

Yang pertama berlaku untuk semua penelitian. Yang kedua hanya berlaku
untuk penelitian ini — itu tandanya bekerja.

## Kesalahan khas simpulan Indonesia

| Kesalahan | Kenapa salah |
|---|---|
| `Dapat disimpulkan bahwa…` | Pembungkus kosong. |
| Mengulang abstrak | Simpulan menjawab, abstrak meringkas. |
| Angka baru yang tak ada di hasil | Klaim tanpa dasar. |
| `berhasil membuktikan` | Hipohesis tidak pernah "terbukti", hanya didukung. |
| `sesuai dengan harapan` | Harapan bukan temuan. |
| Saran generik | Tidak lahir dari keterbatasan. |
| Menyebut keterbatasan di simpulan | Punya subbagian sendiri. |
| Panjang > 400 kata untuk jurnal | Biasanya mengulang pembahasan. |

## Panjang

| Naskah | Panjang simpulan |
|---|---|
| Artikel jurnal | 150–300 kata |
| Skripsi | 250–500 kata |
| Tesis | 400–700 kata |
| Disertasi | 600–1.000 kata |

Kalau lebih panjang, kemungkinan besar ada pembahasan yang pindah ke sini.

## Uji akhir

Baca simpulan tanpa membaca naskahnya. Tiga pertanyaan:

1. Bisa tahu apa yang ditemukan? (angka konkret)
2. Bisa tahu pada kondisi apa temuan itu berlaku? (batas)
3. Bisa tahu apa yang **tidak** terjawab? (celah)

Bila ada yang tidak terjawab, simpulan belum selesai.