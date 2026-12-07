# Bagian: Pendahuluan

Pendahuluan menjawab tiga pertanyaan dengan urutan tetap: **apa yang sudah
diketahui**, **apa yang belum**, **apa yang penelitian ini lakukan**.
Bila urutannya kacau, pembaca tidak tahu kenapa penelitian ini ada.

## Struktur

| Paragraf | Fungsi | Isi wajib |
|---|---|---|
| 1–2 | Konteks | Fakta lapangan/industri dengan angka atau sitasi |
| 3 | Kesenjangan | Apa yang belum terjawab, dan kenapa itu penting |
| 4 | Tujuan | Kalimat tujuan, satu kalimat, satu verba |
| 5 | Kontribusi (opsional) | Apa yang berubah setelah penelitian ini |

Total lazim: 600–1.200 kata untuk jurnal, 2.000–4.000 untuk bab skripsi.

## Paragraf 1: konteks tanpa klise

```
✗ Dalam era digital yang terus berkembang pesat, teknologi informasi
  memainkan peran penting dalam berbagai aspek kehidupan. Penting untuk
  dicatat bahwa sistem informasi merupakan salah satu aspek krusial
  yang tidak dapat diabaikan.

✓ Layanan inventori pada ritel daring menerima rata-rata 1.200
  permintaan per detik pada jam sibuk (Saputra, 2024). Setiap
  permintaan menyentuh sedikitnya tiga layanan, sehingga satu
  kegagalan propagasi dapat menurunkan ketersediaan seluruh katalog.
```

Yang pertama tidak menyebut apa pun. Yang kedua menyebut angka, sumber,
dan mekanisme masalah.

**Cek:** apakah paragraf pertama bisa dipakai di topik lain tanpa diubah?
Kalau ya, itu bukan konteks — itu pembukaan generik.

## Paragraf 3: kesenjangan

Kesenjangan **bukan** "belum ada yang meneliti". Itu klaim kebaruan yang
lemah dan sering salah. Kesenjangan yang benar berbentuk salah satu dari:

1. **Kontradiksi** — `A melaporkan X, B melaporkan kebalikannya.`
2. **Batas cakupan** — `Metode yang ada hanya diuji pada beban <100 rps.`
3. **Asumsi tak teruji** — `Model mengasumsikan latensi jaringan konstan.`
4. **Biaya yang belum diukur** — `Manfaatnya dilaporkan, biayanya tidak.`

```
✗ Belum ada penelitian yang meneliti topik ini secara mendalam.

✓ Saputra (2024) melaporkan penurunan latensi 40% dengan cache
  terdistribusi, sedangkan Handoko (2023) menemukan penalti invalidasi
  yang menghapus keuntungan itu. Keduanya memakai beban uji berbeda,
  sehingga perbandingan langsung belum ada.
```

Kode `ID067` menandai klaim kebaruan tanpa rujukan di kalimat yang sama.

## Paragraf 4: tujuan

Satu kalimat. Satu verba utama. Tanpa `di mana`, tanpa `yang mana`.

Pola yang bekerja:

```
Penelitian ini menguji [X] pada [kondisi] untuk menentukan [Y].
Penelitian ini membandingkan [A] dan [B] pada [batasan].
Penelitian ini mengukur [besaran] sebagai fungsi [variabel].
```

Pola yang gagal:

```
✗ Tujuan dari penelitian ini adalah untuk melakukan analisis
  mengenai permasalahan yang berkaitan dengan optimalisasi sistem.
  (tiga pembungkus nomina, nol informasi)
```

## Kesalahan khas pendahuluan Indonesia

| Kesalahan | Perbaikan |
|---|---|
| Pembuka era/zaman | Hapus. Mulai dari masalah konkret. |
| "Menurut para ahli…" tanpa nama | Sebut nama + tahun, atau hapus. |
| Landasan teori panjang di pendahuluan | Pindah ke bab tinjauan pustaka. |
| Tujuan berbentuk daftar 5 butir | Ringkas jadi satu kalimat; rinci di metode. |
| Klaim "pertama kali" tanpa pemeriksaan | Ganti jadi batas cakupan. |
| Sitasi hanya di akhir paragraf | Sebar di setiap klaim spesifik. |
| Definisi istilah di tengah argumen | Onboard di kemunculan pertama, sekali. |

## Onboarding istilah

Istilah teknis dijelaskan **sekali**, di kemunculan pertama, dengan
penjelasan satu klausa — bukan satu paragraf.

```
✓ Zero-shot prompting (memberi model tugas tanpa contoh latih)
  memungkinkan pengujian tanpa data berlabel.

✗ Zero-shot prompting. Zero-shot prompting adalah teknik dalam
  kecerdasan buatan yang mana model diberikan tugas tanpa contoh
  latih. Teknik ini merupakan salah satu teknik yang penting.
```

Pengulangan definisi yang sama di bab berbeda adalah tanda draf disusun
dari beberapa sumber tanpa disatukan. `terminology_ledger.py` menangkap
gejala ini sebagai inkonsistensi istilah.

## Panjang dan proporsi

Pendahuluan jurnal yang sehat: **15–20%** dari total naskah.
Skripsi bab 1: **10–15%** dari total.

Kalau pendahuluan lebih dari 25%, biasanya ada tinjauan pustaka yang
salah tempat. Kalau kurang dari 8%, biasanya kesenjangan belum dijelaskan.