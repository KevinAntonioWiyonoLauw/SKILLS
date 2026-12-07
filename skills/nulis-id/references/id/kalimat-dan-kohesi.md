# Kalimat dan Kohesi

Ejaan benar tapi kalimat tetap buruk adalah kondisi paling umum pada naskah
akademik Indonesia. Berkas ini menangani lapisan di atas ejaan.

## 1. Kopula berlebih

`adalah`, `merupakan`, `ialah` adalah kopula — penghubung subjek dan
predikat nominal. Dalam bahasa Indonesia akademik, kopula dipakai untuk
**definisi**, bukan untuk setiap kalimat.

```
✗ Sistem ini merupakan sebuah sistem yang merupakan bagian dari
  arsitektur yang merupakan fondasi utama layanan.

✓ Sistem ini bagian dari arsitektur fondasi layanan.
```

Aturan praktis:

- Maksimal **satu kopula per paragraf** kecuali paragraf itu memang daftar
  definisi.
- `merupakan salah satu` hampir selalu bisa dipangkas jadi `adalah` atau
  dihapus sama sekali.
- Kalimat yang dibuka kopula (`Adalah penting bahwa…`) adalah calque dari
  *It is important that…*. Susun ulang.

Kode: `ID042` (kepadatan), `ID043` (kopula ganda), `ID044` (kopula di awal).

## 2. Nomina yang membungkus verba

Bahasa Indonesia akademik punya kebiasaan buruk mengubah verba jadi nomina
lalu menambahkan verba ringan di depannya. Hasilnya kalimat yang bergerak
tanpa melangkah.

| Membungkus | Langsung |
|---|---|
| melakukan analisis | menganalisis |
| melakukan pengujian | menguji |
| melakukan evaluasi | mengevaluasi |
| melakukan perbandingan | membandingkan |
| melakukan identifikasi | mengidentifikasi |
| melakukan implementasi | mengimplementasikan |
| melakukan pengukuran | mengukur |
| melakukan verifikasi | memverifikasi |
| membuat keputusan | memutuskan |
| membuat kesimpulan | menyimpulkan |
| membuat perbandingan | membandingkan |
| memberikan penjelasan | menjelaskan |
| memberikan kontribusi | berkontribusi |
| mengadakan penelitian | meneliti |

Kode: `ID021`, `ID023`.

## 3. Tumpukan klausa

Bahasa Indonesia menandai klausa bawahan dengan `yang`, `karena`,
`sehingga`, `apabila`, `meskipun`, `sedangkan`. Model cenderung
menumpuknya karena meniru struktur kalimat Inggris yang panjang.

```
✗ Metode yang digunakan dalam penelitian ini yang bertujuan untuk
  menguji hipotesis yang diajukan oleh peneliti sebelumnya yang
  menyatakan bahwa terdapat pengaruh yang signifikan antara variabel
  X dan variabel Y yang diukur menggunakan kuesioner yang disebar
  secara daring.

✓ Penelitian ini menguji hipotesis sebelumnya: terdapat pengaruh
  signifikan antara X dan Y. Kedua variabel diukur lewat kuesioner
  daring.
```

Diagnosis: hitung `yang` dalam satu kalimat. **Lebih dari dua = pecah.**

Kode: `ID040` (panjang), `ID041` (kedalaman klausa).

## 4. Rujukan kabur

`hal ini`, `tersebut`, `hal tersebut di atas` adalah sumber ambiguitas
terbesar dalam naskah akademik Indonesia.

```
✗ Sistem A lebih cepat daripada sistem B. Hal ini disebabkan oleh
  konfigurasi cache. Hal tersebut juga memengaruhi latensi.

✓ Sistem A lebih cepat daripada sistem B karena konfigurasi cache-nya
  lebih agresif. Konfigurasi itu juga menurunkan latensi.
```

Aturan: setiap `hal ini` / `tersebut` harus punya anteseden nominal dalam
**dua kalimat terakhir**. Kalau tidak, sebut ulang nominalnya.

Kode: `ID051`, `ID052`.

## 5. Kohesi antarparagraf

Paragraf yang baik punya satu gagasan dan satu penanda transisi. Yang
terjadi pada teks mesin: setiap paragraf dibuka `Selain itu`.

```
✗ Selain itu, …          (paragraf 3)
  Selain itu, …          (paragraf 4)
  Selain itu, …          (paragraf 5)
```

Variasinya bukan sekadar ganti kata. Yang lebih baik: **hubungkan isi**,
bukan menempelkan penanda.

```
✓ Pola ini konsisten pada beban rendah. Pada beban tinggi, gambarannya
  berubah.
✓ Hasil di atas berlaku untuk rasio baca dominan. Untuk beban tulis,
  kesimpulannya berbeda.
```

Kode: `ID050`.

## 6. Kalimat topik

Setiap paragraf akademik sebaiknya dibuka kalimat topik yang **berisi
klaim**, bukan kalimat yang mengumumkan akan membahas sesuatu.

```
✗ Pada bagian ini akan dibahas mengenai hasil pengujian yang telah
  dilakukan oleh peneliti.

✓ Throughput tertinggi dicapai pada 8 thread, lalu menurun setelahnya.
```

Yang pertama mengumumkan. Yang kedua menyatakan. Pembaca akademik membaca
untuk yang kedua.

## 7. Variasi panjang kalimat

Teks yang semua kalimatnya 25 kata terasa monoton meski tidak ada yang
salah. Teks yang semua kalimatnya 12 kata terasa dangkal.

Target distribusi untuk naskah akademik Indonesia:

- 20% kalimat pendek (8–15 kata) — untuk klaim pokok
- 60% kalimat sedang (16–28 kata) — untuk penjelasan
- 20% kalimat panjang (29–40 kata) — untuk rantai penalaran

Di atas 40 kata: pecah, hampir selalu.

## 8. Kata yang bisa dihapus tanpa kehilangan makna

Daftar ini bisa dipangkas 90% dari naskah akademik tanpa mengubah isi:

```
sangat, amat, begitu, cukup, agak, sedikit, hampir
sebenarnya, sesungguhnya, pada dasarnya, pada hakikatnya
tentu saja, sudah barang tentu, tidak diragukan lagi
berbagai, bermacam, pelbagai
dalam hal ini, dalam konteks ini, berkaitan dengan hal tersebut
perlu dicatat, penting untuk diketahui, patut diingat
secara umum, secara garis besar, secara keseluruhan
```

Tes: hapus, baca ulang. Kalau makna tidak berubah, jangan kembalikan.

## 9. Tiga pola kalimat yang layak dicoba

Ketika kalimat terasa kaku, bukan karena salah, tapi karena datar:

**Klaim dulu, alasan kemudian.**
```
Latensi turun 66% karena cache terdistribusi menghilangkan round-trip
ke basis data.
```

**Angka sebagai subjek.**
```
Sebanyak 412 ms menjadi 138 ms — penurunan terbesar terjadi pada
persentil ke-95.
```

**Kontras eksplisit.**
```
Cache lokal memang lebih murah, tetapi menaikkan error rate dari 2,4%
ke 3,1%.
```

Ketiganya memaksa penulis menyebut sesuatu yang konkret. Itu sebabnya
mereka bekerja.

## 10. Urutan revisi yang benar

1. **Isi rujukan** — angka, sitasi, nama. (`specificity_gate.py`)
2. **Pecah kalimat panjang.** (`ID040`, `ID041`)
3. **Bongkar nomina berbungkus.** (`ID021`)
4. **Rapikan rujukan kabur.** (`ID051`)
5. **Variasikan pembuka paragraf.** (`ID050`)
6. **Pangkas kata pengisi.**
7. **Terakhir: ejaan.** (`lint_id.py` lapisan ejaan)

Membalik urutan ini — merapikan ejaan dulu — adalah cara paling umum
menghabiskan waktu tanpa memperbaiki naskah.