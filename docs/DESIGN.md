# Catatan Desain

Dokumen ini mencatat keputusan yang tidak terlihat dari kode, dan alasan
di baliknya. Tanpa ini, orang berikutnya akan "memperbaiki" hal yang
sengaja dibuat begitu.

## 1. Kenapa gerbang klaim, bukan daftar kata terlarang

Perkakas anti-AI-slop umumnya berupa daftar frasa yang harus dihindari.
Hasilnya: skor turun, teks tetap kosong. Mengganti `delve into` jadi
`explore` tidak menambah satu pun informasi.

Slop adalah gejala. Penyebabnya klaim tanpa rujukan. Karena itu
`specificity_gate.py` adalah inti, dan `slop_scan.py` hanya pengukur
gejala.

Konsekuensi desain: gate ini akan **menolak naskah bagus** yang klaimnya
belum diberi angka. Itu disengaja. Gate yang longgar tidak berguna.

## 2. Skala slop memakai pelicin 300 kata

```
per_1000 = bobot / (kata + 300) * 1000
```

Tanpa pelicin, paragraf 200 kata dengan satu frasa berbobot 1 mendapat
skor 22/100 — tidak masuk akal. Pelicin berfungsi sebagai prior: sampel
pendek tidak cukup untuk menilai densitas.

Akibatnya: dokumen < 300 kata tidak bisa mendapat skor ekstrem kecuali
klisenya benar-benar padat. Itu perilaku yang diinginkan.

## 3. Klaim superlatif tidak boleh meminjam bukti

Aturan umum: kalimat berklaim boleh meminjam bukti dari kalimat tetangga
dalam paragraf yang sama (kalimat sebelumnya: sitasi/rujukan naskah;
kalimat sesudahnya: apa pun).

Pengecualian: `superlatif`, `komparatif`, `kebaruan`. Ketiganya wajib
membawa bukti di kalimatnya sendiri.

Alasan: `Model ini paling akurat.` diikuti `Total 4.500 responden.` bukan
argumen — itu dua pernyataan yang kebetulan berdekatan. Klaim peringkat
butuh pembanding langsung.

## 4. `antar-` sengaja tidak ditandai

EYD V menyatakan bentuk terikat ditulis serangkai: `antarkota`,
`antarnegara`. Tetapi dalam penulisan teknis Indonesia, `antar layanan`
(terpisah) jauh lebih lazim dan lebih terbaca daripada `antarlayanan`.

`lint_id.py` memilih tidak menandai `antar-` sama sekali. Bentuk lain
(`pasca-`, `non-`, `sub-`, `pra-`, `anti-`, `multi-`, `semi-`, `mono-`,
`ekstra-`, `infra-`, `ultra-`, `mikro-`, `makro-`, `nano-`, `tele-`)
tetap ditandai karena tidak diperdebatkan.

Bila pedoman venue Manuel mewajibkan `antar-` serangkai, tambahkan
kembali ke daftar `forms` di `r_terikat`.

## 5. Pasif dilaporkan sebagai INFO, bukan kesalahan

Akademik Indonesia memakai pasif untuk prosedur — kebalikan dari bahasa
Inggris. `ID082` karena itu hanya melaporkan rasio sebagai informasi.

Jangan pernah "memperbaiki" `data dianalisis` menjadi `kami menganalisis`
hanya karena terasa seperti terjemahan. Alasan yang sama berlaku untuk
`references/en/register-and-voice.md` yang justru menyarankan sebaliknya
untuk bahasa Inggris.

## 6. Kalimat tidak boleh melintasi run

`docx_track_changes.py` menolak penggantian yang teksnya terpecah di
beberapa `<w:r>` (misalnya karena sebagian dimiringkan). Alasannya:
merekonstruksi `w:ins`/`w:del` lintas run memerlukan pemetaan properti
per karakter, dan kesalahan di situ menghasilkan `.docx` yang tidak bisa
dibuka Word.

Menolak dengan pesan jelas lebih baik daripada menghasilkan berkas rusak.
Untuk kasus itu: sunting manual di Word, atau normalisasi run dulu.

## 7. Receipt membuktikan provenance, bukan persetujuan

Receipt berisi SHA-256 berkas yang diperiksa. Fungsinya: memastikan
suntingan dihitung terhadap versi berkas yang benar.

Status `PASS` di receipt **tidak** wajib untuk menulis, kecuali
`--require-pass` dipakai. Alasannya praktis: alur revisi normal adalah
periksa → gagal → susun suntingan → terapkan. Mewajibkan PASS akan
membuat rantai ini tidak pernah bisa dipakai.

Yang tetap mengikat: hash wajib cocok. Berkas yang berubah setelah
diperiksa tidak akan pernah ditulis.

## 8. Kalibrasi eval: naskah manusia harus nol WARN

Target yang dipakai saat menetapkan ambang: tiga naskah akademik
Indonesia yang ditulis manusia (abstrak, metode, pembahasan) harus
menghasilkan **nol ERROR dan nol WARN**. Hanya INFO yang boleh tersisa.

Setiap kali aturan ditambah, uji ulang:

```bash
python evals/score.py
```

Cek manual yang lebih ketat:

```bash
python skills/nulis-id/scripts/lint_id.py evals/pairs/*/manusia.md --compact
```

Bila muncul WARN di salah satu berkas `manusia.md`, aturan itu terlalu
longgar dan harus dipertajam atau diturunkan jadi INFO.

## 9. False positive yang sudah dibuang

Dicatat supaya tidak dikembalikan:

| Aturan | Gejala salah | Perbaikan |
|---|---|---|
| `ID008` | `350–900` ditandai reduplikasi | wajib huruf di kedua sisi |
| `ID045` | istilah teknis berulang di abstrak padat | ambang 5 kata, turun ke INFO |
| `ID081` | paragraf metode ditandai tanpa sitasi | hanya penanda argumentatif |
| `ID081` | abstrak satu paragraf ditandai | lewati dokumen ≤ 2 paragraf |
| `ID052` | 2 kemunculan di 200 kata | ambang 3 kemunculan + 8/1000 |
| `ID010` | `antar layanan` ditandai | bentuk `antar-` dibuang |

## 10. Kenapa nol dependensi

`.docx` dibaca lewat `zipfile` + regex pada `word/document.xml`. Tidak
memakai `python-docx`. Alasannya: perkakas ini harus jalan di mesin mana
pun tanpa `pip install`, termasuk di lingkungan yang dikunci.

Konsekuensi: hanya `.docx` OOXML modern yang didukung. `.doc` lama tidak.
Rumus OMML dilewati, dan itu dilaporkan sebagai peringatan saat memuat.

## 11. Kenapa bahasa Indonesia dan Inggris dipisah total

Tiga perbedaan yang membuat terjemahan salah:

| Aspek | Indonesia | Inggris |
|---|---|---|
| Pasif | disukai di metode | dihindari |
| Em dash untuk aposisi | tidak lazim | standar |
| Pronomina penulis | hindari `saya` | `we` normal |

Aturan yang dipakai bersama hanya yang benar-benar netral: kepadatan
klaim, panjang kalimat, penghindaran nomina berbungkus. Sisanya dipisah.

Status bahasa Inggris: referensi saja, belum ada linter. Lihat
`references/en/README.md` untuk batas yang jujur.

## 12. Nomor aturan stabil

`ID001`–`ID082` tidak boleh berubah arti setelah dipakai di eval atau
dikutip di review. Bila aturan dibuang, nomornya **tidak dipakai ulang** —
dibiarkan kosong. Kode yang melompat lebih baik daripada kode yang
berubah arti.