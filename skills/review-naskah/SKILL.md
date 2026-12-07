---
name: review-naskah
description: >
  Review an Indonesian academic manuscript without editing it. Use when the
  task is assessment and located findings rather than rewriting: menilai
  naskah, review jurnal, cek kelayakan sidang, reviewer simulation, four-pass
  review, temukan kelemahan naskah, kesiapan submit. Produces line-located
  findings with evidence and consequence. Never modifies files. Triggers on:
  review naskah, nilai naskah, simulasi reviewer, cek kesiapan submit,
  temukan masalah naskah, bedah naskah. NOT for rewriting or revising.
license: MIT
---

# review-naskah

Menilai naskah. **Tidak mengeditnya.** Bila Manuel minta perbaikan, itu
tugas `nulis-id`.

## Aturan mutlak

1. **Jangan menulis ulang.** Kecuali diminta contoh perbaikan satu kalimat.
2. **Jangan menyentuh berkas.** Nol operasi tulis.
3. **Setiap temuan berlokasi.** Baris dan nomor kalimat, bukan "di bagian
   pembahasan ada masalah".
4. **Setiap temuan berakibat.** Apa konsekuensinya bagi pembaca/penguji.
5. **Bedakan temuan dari selera.** `Saya lebih suka kalimat pendek` bukan
   temuan.

## Empat lintasan, berurutan

Jangan melompat. Setiap lintasan punya fokus yang berbeda, dan temuan di
lintasan awal mengubah cara membaca lintasan berikutnya.

### Lintasan 1 — Argumen dan struktur

Pertanyaan: **apakah naskah ini menjawab apa yang diklaimnya jawab?**

- Apakah rumusan masalah, tujuan, dan simpulan saling menjawab satu-satu?
- Apakah setiap paragraf punya satu gagasan?
- Apakah urutan bagian logis, atau ada yang terbalik?
- Apakah kesenjangan di pendahuluan benar-benar diisi di pembahasan?
- Apakah ada bagian yang bisa dihapus tanpa kehilangan apa pun?
- Apakah proporsi antarbagian wajar?

Keluaran: daftar celah struktural dengan lokasi.

### Lintasan 2 — Bukti dan cakupan

Pertanyaan: **apakah setiap klaim punya dasar?**

- Berapa banyak kalimat berklaim yang tidak punya rujukan?
- Apakah superlatif dibandingkan dengan pembanding yang jelas?
- Apakah generalisasi menyebut cakupannya?
- Apakah klaim kausal benar-benar diuji, atau hanya berkorelasi?
- Apakah angka di abstrak, hasil, dan simpulan sama persis?
- Apakah batas keberlakuan disebut, atau klaim berlaku tanpa batas?
- Apakah sitasi mendukung klaim yang diletakkan di sebelahnya?

Lintasan ini paling sering menemukan masalah terbesar.

### Lintasan 3 — Penulisan akademik

Pertanyaan: **apakah kalimatnya bekerja?**

- Kalimat > 40 kata: mana saja, dan bisa dipecah di mana?
- Kopula berlebih, nomina berbungkus verba
- Laras: arkais, kolokial, calque (`di mana`, `yang mana`)
- Rujukan kabur: `hal ini`, `tersebut`
- Pembuka paragraf berulang
- Istilah berganti antar bagian
- Variasi panjang kalimat

### Lintasan 4 — Integritas penyampaian

Pertanyaan: **apakah naskah ini bisa diterima secara teknis?**

- Format angka Indonesia konsisten (`0,95`, `12.500`)?
- EYD: `di` terpisah/serangkai, reduplikasi, bentuk terikat
- Setiap sitasi ada di daftar pustaka, dan sebaliknya
- Tabel dan gambar dirujuk di prosa
- Nomor tabel/gambar berurutan tanpa lompat
- Setiap entri pustaka lengkap (penulis, tahun, judul, venue, DOI)
- Abstrak sesuai batas kata venue
- Akronim diurai pada kemunculan pertama

## Bantuan mesin, bukan pengganti

Jalankan dulu, baca hasilnya, lalu **verifikasi sendiri**. Lint memberi
lokasi, bukan penilaian.

```bash
S="G:\Project\SKILLS\writing-skills\skills\nulis-id\scripts"

python "$S\manuscript_check.py" "BERKAS" --stage revise -v
python "$S\lint_id.py" "BERKAS" --stage final
python "$S\specificity_gate.py" "BERKAS" --explain
python "$S\slop_scan.py" "BERKAS"
python "$S\terminology_ledger.py" --ledger istilah.json check "BERKAS"
```

Yang **tidak** bisa dinilai mesin dan wajib dibaca sendiri:

- Keselarasan rumusan–tujuan–simpulan
- Kualitas sintesis tinjauan pustaka
- Ketepatan metode terhadap pertanyaan
- Apakah pembahasan benar-benar menjelaskan mekanisme
- Kelayakan kontribusi terhadap bidang

## Format keluaran

```
## Ringkasan
[2–3 kalimat: apa naskah ini, kekuatan utamanya, masalah utamanya]

## Temuan

### Kritis — menghalangi penerimaan
1. **Lokasi** — baris 214, §4.2 paragraf 3
   **Temuan** — klaim "metode ini paling akurat" tanpa pembanding
   **Bukti** — tidak ada angka banding di kalimat itu atau sebelumnya
   **Akibat** — reviewer akan menandai klaim tak berdasar; paling sering
   jadi alasan revisi mayor

### Mayor — perlu diperbaiki
[...]

### Minor — perbaikan kecil
[...]

### Catatan — bukan temuan, hanya pertimbangan
[...]

## Yang sudah baik
[3–5 butir konkret. Bukan pujian; sebut apa yang bekerja dan mengapa]

## Pertanyaan untuk penulis
[3–5 pertanyaan yang belum bisa dijawab dari naskah]
```

Bagian "Yang sudah baik" **wajib**. Review yang hanya berisi cacat tidak
membantu penulis tahu apa yang harus dipertahankan.

## Tingkat keparahan

| Tingkat | Kriteria | Contoh |
|---|---|---|
| **Kritis** | Menghalangi penerimaan. Klaim tanpa dasar, struktur patah, data tidak mendukung. | Simpulan menjawab pertanyaan yang tidak diajukan. |
| **Mayor** | Perlu kerja nyata. Melemahkan tetapi tidak mematikan. | Pembahasan tanpa konfrontasi literatur. |
| **Minor** | Perbaikan lokal, cepat. | Kalimat 52 kata, `di mana` sebagai penghubung. |
| **Catatan** | Selera atau pertimbangan, bukan kesalahan. | Preferensi format tabel. |

## Kalibrasi

**Jangan mengarang temuan.** Kalau lintasan bersih, katakan bersih. Review
yang memaksakan temuan agar terlihat teliti lebih merusak daripada review
pendek yang jujur.

**Jangan menilai di luar bidang.** Bila naskah tentang statistika lanjut
dan Manuel tidak yakin, tulis `perlu verifikasi ahli` — jangan mengarang
kritik metodologis.

**Sitasi temuan ke kode aturan bila ada.** `ID021` lebih mudah ditindak
lanjuti daripada "banyak frasa berlebihan".

**Jangan menyamakan skor dengan mutu.** Skor slop 0 tidak berarti naskah
bagus; hanya berarti tidak ada klise. Naskah kosong juga skor 0.

## Yang tidak dilakukan

- Tidak menulis ulang paragraf (kecuali satu contoh, diminta eksplisit)
- Tidak menghasilkan berkas
- Tidak memanggil `docx_track_changes.py`
- Tidak menyimpulkan "layak/tidak layak terbit" tanpa diminta — itu
  keputusan editor, bukan reviewer

Bila Manuel meminta perbaikan setelah review, arahkan ke `nulis-id`.
Itu pemisahan yang membuat keduanya berguna: penilai tidak boleh punya
kepentingan untuk menulis, dan penulis tidak boleh menilai dirinya sendiri.