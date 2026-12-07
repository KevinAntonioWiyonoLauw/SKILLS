# Checklist EYD V

Acuan: **Ejaan Bahasa Indonesia yang Disempurnakan, edisi V** (Keputusan
Kepala Badan Pengembangan dan Pembinaan Bahasa No. 0321/I/BS.00.00/2022).
KBBI Daring untuk kosakata. TBBI edisi 4 (2017) untuk tata bahasa.

Kode `IDxxx` menunjuk aturan otomatis di `lint_id.py`.

## 1. Huruf dan kapital

| Kaidah | Benar | Salah |
|---|---|---|
| Nama orang, termasuk gelar | Wenyu Chiou, Prof. Santoso | — |
| Nama geografis | Jawa Barat, Selat Malaka | jawa barat |
| Nama etnis/suku/bahasa | Suku Baduy, bahasa Jawa | suku baduy |
| Hari, bulan | Senin, Agustus | senin, agustus |
| Nama lembaga (kecuali kata umum) | Universitas Indonesia | universitas indonesia |
| Kata umum dalam nama lembaga | Fakultas Ilmu Komputer | Fakultas Ilmu komputer |
| Judul buku/artikel (gaya Indonesia) | *Metodologi Penelitian Kuantitatif* | metodologi penelitian kuantitatif |

Catatan: gaya kapitalisasi judul **berbeda** dari *Title Case* Inggris.
Dalam bahasa Indonesia, kata penghubung dan kata depan tetap huruf kecil
kecuali di awal: `Pengaruh Kualitas Layanan terhadap Kepuasan Pelanggan`.

## 2. Kata depan "di" dan awalan "di-"

Aturan tunggal yang menyelesaikan 90% kesalahan:

```
"di" + KATA TEMPAT     → terpisah   di rumah, di kampus, di atas, di sini
"di" + KATA KERJA      → serangkai  ditulis, dianalisis, diambil, diuji
```

Uji cepat: kalau `di-` bisa diganti `me-`/`ber-`, itu awalan → serangkai.
`ditulis` ← `menulis` ✓ serangkai. `di rumah` ← `me rumah` ✗ terpisah.

Kesalahan yang paling sering lolos di jurnal terindeks:

| Salah | Benar |
|---|---|
| disini, disana, dirumah, dikampus | di sini, di sana, di rumah, di kampus |
| di analisis, di ambil, di uji, di buat | dianalisis, diambil, diuji, dibuat |
| di luarnya, di dalamnya | di luarnya ✓ (kata tempat + -nya) |

Kode: `ID003` (terpisah dibutuhkan), `ID004` (serangkai dibutuhkan).

## 3. Kata ulang dan tanda hubung

| Bentuk | Penulisan | Contoh |
|---|---|---|
| Reduplikasi murni | tanda hubung | buku-buku, anak-anak, pohon-pohon |
| Reduplikasi berubah bunyi | tanda hubung | sayur-mayur, warna-warni, bolak-balik |
| Reduplikasi berimbuhan | serangkai | berkeliling, menulis-nulis, tarik-menarik* |
| Reduplikasi semu | serangkai | labu-labi, kelap-kelip |

\* `tarik-menarik` memakai tanda hubung karena gabungan dua verba, bukan
reduplikasi murni.

**Tanda hubung ≠ en dash.** Reduplikasi memakai `-` (U+002D), bukan `–`
(U+2013). Kode `ID008`.

Kata ulang **tidak** dipisah spasi (`buku buku` salah). Kode `ID009`.

## 4. Bentuk terikat

Ditulis **serangkai** dengan kata yang mengikutinya:

```
antar-    antarkota, antarnegara
pasca-    pascasarjana, pascapanen
non-      nonformal, nonfiksi, nonprofit
sub-      subbagian, subtopik, subkultur
pra-      prasyarat, prasangka, prakondisi
anti-     antikorupsi, antivirus, antioksidan
multi-    multibahasa, multidimensi, multimoda
semi-     semifinal, semiotomatis
mono-     monorel, monolingual
ekstra-   ekstrakurikuler, ekstraseluler
infra-    infrastruktur, inframerah
ultra-    ultrasonik, ultraviolet
mikro-    mikroservis, mikrokontroler
nano-     nanoteknologi, nanomaterial
```

Pengecualian: bila diikuti huruf kapital atau angka, pakai tanda hubung
(`non-Indonesia`, `pra-1998`).

Catatan praktis: **`antar-` sering diperdebatkan.** Dalam penulisan teknis
Indonesia, `antar layanan` (terpisah) lebih lazim dan lebih terbaca
daripada `antarlayanan`. `lint_id.py` sengaja tidak menandai bentuk ini.
Ikuti pedoman venue bila ada.

Kode: `ID010`.

## 5. Sufiks "-pun" dan "-nya"

**Serangkai** (bentuk baku yang sudah luluh):
`adapun, andaipun, ataupun, bagaimanapun, biarpun, kalaupun, kendatipun,
maupun, meskipun, sekalipun, sungguhpun, walaupun`

**Terpisah** (bermakna "juga", berdiri sebagai partikel):
`apa pun, siapa pun, kapan pun, di mana pun, bagaimanapun juga → bagaimana pun juga`*

Pedoman aman: bentuk di daftar pertama selalu serangkai. Selain itu,
`pun` terpisah.

Kode: `ID011`.

## 6. Angka dan bilangan

| Kaidah | Benar | Salah |
|---|---|---|
| Desimal | koma: `0,95` | `0.95` |
| Ribuan | titik: `12.500` | `12,500` atau `12500` |
| Persen | tanpa spasi: `45%` | `45 %` |
| Rentang | en dash: `2020–2024` | `2020-2024` |
| Mata uang | `Rp12.500` atau `Rp 12.500` (ikuti venue) | `Rp. 12.500` |
| Bilangan di awal kalimat | ditulis huruf: `Lima responden …` | `5 responden …` |
| Bilangan < 10 di prosa | huruf: `tiga metode` | `3 metode` |
| Bilangan ≥ 10 | angka: `25 responden` | `dua puluh lima responden` |
| Satuan | spasi: `5 kg`, `20 °C` | `5kg`, `20°C` |

Kode: `ID005` (desimal), `ID070` (ribuan), `ID012` (persen),
`ID014` (rentang).

**Jebakan:** dokumen berbahasa Indonesia yang dihasilkan model hampir selalu
memakai format Inggris (`0.95`, `12,500`). Ini kesalahan sistematis, bukan
acak.

## 7. Tanda baca

| Kaidah | Benar |
|---|---|
| Spasi setelah, bukan sebelum | `satu, dua` bukan `satu , dua` |
| Titik dua | `sebagai berikut:` |
| Titik koma memisah klausa setara | `… menurun; … meningkat.` |
| Elipsis | `…` (satu karakter U+2026) atau `...` — konsisten |
| Tanda kutip | `"…"` untuk petikan langsung |
| Petikan dalam petikan | `"… '…' …"` |
| Istilah asing dimiringkan | *machine learning* |

Kode: `ID006` (spasi sebelum tanda), `ID007` (spasi ganda),
`ID013` (kutip lurus).

## 8. Serapan dan istilah asing

- Istilah asing yang **belum ada** di KBBI: miringkan, konsisten.
  *cache*, *throughput*, *framework*, *stakeholder*
- Istilah yang **sudah ada** di KBBI: pakai bentuk Indonesia, tegak.
  `algoritme` (bukan algoritma*), `analisis`, `sistem`, `data`, `metode`,
  `efektif`, `efisien`, `standar`, `kualitas`, `kuantitas`
- Bentuk yang sering salah: `analisa` → `analisis`, `sistim` → `sistem`,
  `metoda` → `metode`, `praktek` → `praktik`, `obyek` → `objek`,
  `resiko` → `risiko`, `jaman` → `zaman`

\* `algoritma` diterima sebagai varian, tetapi `algoritme` adalah bentuk
baku KBBI.

## 9. Akronim dan singkatan

- Kemunculan **pertama** wajib diurai:
  `Large Language Model (LLM)`, bukan `LLM` langsung.
- Akronim yang dieja sebagai kata, tanpa titik: `UI`, `API`, `SINTA`
- Singkatan dengan titik: `dll.`, `dsb.`, `hlm.`, `No.`, `vol.`
- Dalam prosa formal, uraikan: `dan lain-lain` lebih baik daripada `dll.`

Kode: `ID080` (akronim tanpa kepanjangan), `ID015` (singkatan di prosa).

## 10. Yang tidak bisa dicek mesin

Lint menangkap pola, bukan makna. Tetap periksa manual:

- Apakah subjek dan predikat cocok?
- Apakah rujukan `hal ini` / `tersebut` jelas antesedennya?
- Apakah relasi sebab-akibat benar, bukan hanya ada kata `sehingga`?
- Apakah istilah dipakai konsisten lintas bab? (`terminology_ledger.py`)
- Apakah klaim sesuai data? (`specificity_gate.py` menandai, tidak menilai)