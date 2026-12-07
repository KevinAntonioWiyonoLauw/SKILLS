---
name: nulis-id
description: >
  Academic and formal writing in Indonesian with EYD V compliance and
  modern academic register. Use when writing, revising, reviewing, or
  checking Indonesian prose: skripsi, tesis, disertasi, artikel jurnal
  SINTA, proposal, laporan, abstrak. Also use when English output must not
  read as AI-generated, or when text needs specificity enforcement so
  claims carry evidence. Triggers on: nulis, tulis abstrak, revisi bab,
  perbaiki bahasa, cek EYD, cek PUEBI, anti AI-slop, terlalu AI, kaku,
  nggak natural, tata bahasa Indonesia, konsistensi istilah, lint naskah,
  tulis pendahuluan, tulis metode, tulis pembahasan, tulis simpulan.
  NOT for casual chat, code comments, or English-only marketing copy.
version: 1.0.0
license: MIT
---

# nulis-id

Naskah akademik Bahasa Indonesia yang patuh EYD V, berlaras masa kini, dan
setiap klaimnya membawa rujukan.

## Prinsip yang tidak bisa ditawar

Teks terasa mesin karena satu sebab: **klaimnya tidak punya rujukan**.
Bukan karena kosakatanya. Mengganti "delve into" jadi "explore" tidak
memperbaiki apa pun. Yang memperbaiki adalah menambahkan angka, sitasi,
nama metode, atau batas klaim.

Urutan kerja karena itu:

1. **Spesifik dulu.** Isi rujukan. Baru rapikan bahasa.
2. **Laras masa kini.** Formal, langsung. Bukan bahasa surat dinas 1990-an.
3. **EYD V.** Ejaan, tanda hubung, angka, serapan.
4. **Baru gaya.** Kalimat, kohesi, variasi.

Jangan pernah membalik urutan ini. Merapikan kalimat kosong hanya
menghasilkan kalimat kosong yang rapi.

## Lokasi script

Semua perintah dijalankan **dari folder yang memuat `SKILL.md` ini**. Path di
bawah relatif terhadap folder itu — jangan pakai path absolut, skill ini
harus jalan di mesin mana pun.

Kalau folder kerja saat ini bukan folder skill, `cd` dulu ke base directory
skill ini sebelum menjalankan perintah.

| Berkas | Fungsi |
|---|---|
| `scripts/lint_id.py` | 52 aturan EYD + laras + kalimat |
| `scripts/slop_scan.py` | skor densitas klise 0–100 |
| `scripts/specificity_gate.py` | klaim tanpa rujukan → UNVERIFIED |
| `scripts/manuscript_check.py` | orkestrator + receipt SHA-256 |
| `scripts/terminology_ledger.py` | buku istilah terkunci |
| `scripts/docx_track_changes.py` | tulis balik .docx dengan Track Changes |
| `scripts/textio.py`, `engine.py`, `rules_id.py` | mesin internal |

Butuh Python 3.11+. Tidak ada dependensi luar — hanya pustaka standar.

## Alur kerja

### 1. Diagnosis — selalu mulai dari sini

```bash
python scripts/manuscript_check.py "BERKAS" --stage revise -v
```

Keluaran memberi tiga angka: lint (error/warn/info), skor slop, dan jumlah
klaim tanpa rujukan. **Baca yang ketiga lebih dulu.** Kalau tinggi, jangan
sentuh gaya — isi rujukannya.

Stage: `draft` (longgar) · `revise` (sedang, default) · `final` (ketat).

### 2. Rinci per aturan

```bash
python scripts/lint_id.py "BERKAS" --stage revise
python scripts/lint_id.py --list                      # daftar 52 aturan
python scripts/lint_id.py "BERKAS" --only ID001,ID030 # sasaran tertentu
python scripts/lint_id.py "BERKAS" --json
```

### 3. Gerbang klaim

```bash
python scripts/specificity_gate.py "BERKAS" --explain
```

Setiap kalimat ditandai bila memuat superlatif, komparatif, kausal,
kebaruan, generalisasi, atau klaim mutu **tanpa** angka + satuan, sitasi,
rujukan tabel/gambar, atau penanda `[penulis]`/`[asumsi]`.

Klaim peringkat (`paling`, `ter-`) wajib membawa bukti di kalimatnya
sendiri — tidak boleh meminjam dari kalimat tetangga.

### 4. Skor klise

```bash
python scripts/slop_scan.py "BERKAS"
```

Katalog ada di `references/id/slop-katalog.json` — data, bukan kode.
Kalibrasi sendiri bila ada frasa yang menurut Manuel wajar.

Pita skor: `<15` bersih · `<35` ringan · `<60` sedang · `<85` berat · `≥85` fatal.

### 5. Tulis balik ke .docx

Rantai tiga langkah, gagal-tertutup:

```bash
# a. periksa dan terbitkan receipt
python scripts/manuscript_check.py "naskah.docx" --receipt-out "receipt.json"

# b. susun rencana suntingan (JSON)
#    {"author":"nulis-id","edits":[{"find":"di analisis","replace":"dianalisis"}]}

# c. terapkan sebagai Track Changes
python scripts/docx_track_changes.py --docx "naskah.docx" --edits "edits.json" \
    --receipt "receipt.json" --out "naskah.revised.docx"
```

Pengaman: receipt wajib ada, SHA-256 wajib cocok, penggantian wajib utuh
dalam satu run. Bila salah satu gagal, **tidak ada berkas ditulis**.
Berkas asli tidak pernah disentuh — keluaran selalu `*.revised.docx`.

Tambahkan `--require-pass` bila hanya naskah yang sudah bersih boleh ditulis.

### 6. Istilah

```bash
python scripts/terminology_ledger.py --ledger istilah.json init
python scripts/terminology_ledger.py --ledger istilah.json scan "BERKAS"
python scripts/terminology_ledger.py --ledger istilah.json add \
    --term "cache" --variant "memori singgahan" --forbidden "cache memory"
python scripts/terminology_ledger.py --ledger istilah.json check "BERKAS"
```

## Referensi

Muat hanya yang relevan. Jangan semuanya.

| Kebutuhan | Berkas |
|---|---|
| Laras: modern vs arkais vs kolokial | `references/id/laras-masa-kini.md` |
| EYD V mekanis | `references/id/eyd-checklist.md` |
| Kalimat, kopula, kohesi | `references/id/kalimat-dan-kohesi.md` |
| Katalog klise (data) | `references/id/slop-katalog.json` |
| Pendahuluan | `references/id/bagian/pendahuluan.md` |
| Metode | `references/id/bagian/metode.md` |
| Hasil dan pembahasan | `references/id/bagian/hasil-pembahasan.md` |
| Simpulan | `references/id/bagian/simpulan.md` |
| Abstrak | `references/id/bagian/abstrak.md` |
| Skripsi/tesis/disertasi | `overlay/skripsi.md` |
| Jurnal SINTA | `overlay/jurnal-sinta.md` |
| Jurnal internasional | `overlay/jurnal-intl.md` |
| Bahasa Inggris | `references/en/` — set terpisah, **bukan terjemahan** |

## Aturan kerja

**Jangan mengarang.** Angka, sitasi, dan nama yang tidak ada di sumber
Manuel tetap `UNVERIFIED`. Tidak pernah diisi tebakan.

**Jangan menulis ulang lebih dari yang diminta.** Satu paragraf diminta,
satu paragraf disentuh. Jangan sentuh tetangganya tanpa alasan.

**Pertahankan istilah penulis.** Istilah teknis yang sudah dipakai konsisten
bukan kesalahan. Cek `terminology_ledger.py` sebelum mengubah apa pun.

**Akademik Indonesia memakai pasif.** `data dianalisis` lebih lazim daripada
`kami menganalisis`. Kebalikan dari saran bahasa Inggris — jangan tertukar.
Aturan `ID082` melaporkan ini sebagai informasi, bukan kesalahan.

**Tanda `[penulis]` itu sah.** Bila Manuel menandai klaim sebagai pendapat
pribadi, hormati. Jangan paksa jadi sitasi.

## Keluaran yang diharapkan agen

Saat diminta merevisi, kembalikan:

1. Temuan yang jadi dasar (kode aturan + baris)
2. Teks hasil revisi
3. Rujukan yang masih hilang, ditandai eksplisit
4. Satu baris apa yang **tidak** diubah dan mengapa

Jangan menyerahkan teks revisi tanpa nomor 1 dan 3. Itu yang membedakan
revisi dari tulisan ulang sembarangan.