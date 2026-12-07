# Bagian: Abstrak

Abstrak adalah bagian yang paling banyak dibaca dan paling sering ditulis
buruk. Fungsinya satu: **membuat orang memutuskan membaca atau tidak.**

## Panjang

| Venue | Panjang |
|---|---|
| Jurnal SINTA 1–2 | 200–250 kata |
| Jurnal SINTA 3–6 | 150–250 kata |
| Jurnal internasional | 150–250 kata |
| Skripsi | 200–350 kata |
| Proposal | 250–350 kata |

Ikuti pedoman venue bila ada. Kalau tidak ada, 200–250 kata aman.
**Satu paragraf.** Bukan empat paragraf berlabel Latar Belakang / Metode /
Hasil / Simpulan.

## Anatomi satu paragraf

| Porsi | Isi | Kalimat |
|---|---|---|
| 20% | Konteks + kesenjangan | 1–2 |
| 20% | Tujuan + metode | 1–2 |
| 40% | Hasil dengan angka | 2–3 |
| 20% | Simpulan + implikasi | 1–2 |

Tidak ada sitasi. Tidak ada rujukan tabel. Tidak ada singkatan yang tidak
diurai. Tidak ada kalimat yang bisa dipindah ke abstrak lain.

## Versi buruk, versi baik

**Buruk:**

```
Dalam era digital yang terus berkembang pesat, sistem informasi
memainkan peran penting dalam berbagai aspek kehidupan. Penting untuk
dicatat bahwa optimasi kinerja merupakan salah satu aspek krusial yang
tidak dapat diabaikan. Penelitian ini bertujuan untuk melakukan analisis
mengenai penerapan cache terdistribusi pada sistem mikroservis. Metode
yang digunakan adalah eksperimen. Hasil penelitian menunjukkan bahwa
sistem yang dikembangkan berjalan dengan sangat baik dan memberikan
performa yang memuaskan. Dapat disimpulkan bahwa penerapan cache
terdistribusi memberikan dampak yang signifikan terhadap kinerja sistem.
```

189 kata. Nol angka. Nol informasi.

**Baik:**

```
Layanan inventori mikroservis menghadapi trade-off antara latensi baca
dan konsistensi data, dan perbandingan langsung antara cache lokal dan
cache terdistribusi pada beban terkendali belum tersedia. Penelitian ini
membandingkan kedua strategi pada beban 500 permintaan per detik dengan
rasio baca 95% selama 30 menit di klaster tiga node. Cache terdistribusi
menurunkan latensi persentil ke-95 dari 412 ms menjadi 138 ms (turun
66,5%) dan error rate dari 2,4% menjadi 0,7%, tetapi menambah 18 ms pada
jalur tulis. Cache lokal justru menaikkan error rate ke 3,1% akibat
ketidakcocokan versi antar replika. Keuntungan cache terdistribusi
bertahan hingga rasio tulis 40%; di atas itu penalti invalidasi
menghapusnya. Pemilihan strategi sebaiknya mengikuti rasio baca-tulis
layanan, bukan tren arsitektur.
```

168 kata. Delapan angka. Setiap kalimat membawa informasi.

## Yang harus ada, tanpa kecuali

- [ ] Satu angka hasil dengan satuan
- [ ] Kondisi pengujian (beban, durasi, atau ukuran sampel)
- [ ] Arah temuan, bukan hanya "berpengaruh"
- [ ] Batas keberlakuan
- [ ] Tidak ada sitasi
- [ ] Tidak ada rujukan tabel/gambar
- [ ] Satu paragraf
- [ ] Sesuai batas kata venue

## Kata kunci

Tiga sampai lima. Bukan pengulangan judul. Pilih yang dicari orang di
mesin pencari, bukan yang terdengar penting.

```
✗ Kata kunci: sistem, informasi, kinerja, teknologi, analisis
✓ Kata kunci: cache terdistribusi, mikroservis, latensi, konsistensi data
```

Yang pertama bisa dipakai untuk 10.000 artikel. Yang kedua untuk artikel
ini saja.

## Versi bahasa Inggris

Bila venue mensyaratkan abstrak Inggris, itu **bukan terjemahan mesin**
dari abstrak Indonesia. Tulis ulang dengan aturan bahasa Inggris:

- Kalimat lebih pendek
- Aktif lebih sering (`We compare…`)
- Angka dan satuan sama
- Jangan membawa struktur kalimat Indonesia

Lihat `references/en/` — set aturan terpisah.

## Kesalahan khas abstrak Indonesia

| Kesalahan | Perbaikan |
|---|---|
| Dibuka `Dalam era…` | Buka dengan masalah atau kesenjangan. |
| `Penelitian ini bertujuan untuk melakukan…` | `Penelitian ini membandingkan…` |
| `Hasil menunjukkan sistem berjalan baik` | Sebut angkanya. |
| `memberikan dampak yang signifikan` | Berapa besar, pada apa? |
| Metode tidak disebut | Sebut desain + skala dalam satu klausa. |
| Empat paragraf berlabel | Satu paragraf mengalir. |
| Ada sitasi | Hapus; abstrak berdiri sendiri. |
| Ada `Tabel 1` | Hapus; abstrak tidak merujuk naskah. |
| Angka tanpa satuan | `138 ms`, bukan `138`. |
| Format Inggris | `0,95` bukan `0.95`; `12.500` bukan `12,500`. |

## Uji akhir

Baca abstrak saja, tanpa naskahnya. Empat pertanyaan:

1. Masalah apa yang dijawab? → harus terjawab di kalimat 1–2
2. Bagaimana caranya? → harus terjawab di kalimat 2–3
3. Apa hasilnya, angkanya berapa? → harus terjawab di kalimat 4–5
4. Sampai mana berlaku? → harus terjawab di kalimat terakhir

Bila salah satu tidak terjawab, abstrak belum selesai — berapa pun
panjangnya.

`manuscript_check.py` pada abstrak akan memberi sinyal kasar: skor slop
rendah + klaim PASS adalah kondisi minimum. Abstrak yang lolos gate tapi
tanpa angka tetap buruk; gate hanya menolak yang jelas salah, tidak
memastikan yang baik.