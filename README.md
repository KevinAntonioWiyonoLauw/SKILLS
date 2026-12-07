# writing-skills

Perkakas penulisan akademik Bahasa Indonesia untuk agen AI. EYD V, laras
masa kini, dan setiap klaim wajib membawa rujukan.

Bukan generator naskah. Ini pemeriksa dan penjaga: memaksa teks punya isi,
lalu merapikan bahasanya.

## Kenapa ini ada

Teks terasa mesin karena satu sebab: **klaimnya tidak punya rujukan**.
Bukan karena kosakatanya salah. Mengganti klise dengan sinonim tidak
memperbaiki apa pun — hanya menyamarkan.

Karena itu repo ini punya satu gerbang yang paling menentukan:
`specificity_gate.py`. Kalimat dengan superlatif, kausalitas, generalisasi,
atau klaim mutu tanpa angka/sitasi/rujukan ditandai `UNVERIFIED`. Sisa
perkakas adalah lapisan di atas itu.

## Isi

```
writing-skills/
├── skills/
│   ├── nulis-id/            menulis, merevisi, memeriksa
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── id/          laras, EYD, kalimat, per-bagian, katalog slop
│   │   │   └── en/          set terpisah untuk bahasa Inggris
│   │   ├── overlay/         skripsi · jurnal SINTA · jurnal internasional
│   │   └── scripts/         7 skrip, nol dependensi
│   └── review-naskah/       menilai tanpa mengedit
│       └── SKILL.md
├── evals/                   pasangan sebelum/sesudah + skorer
├── tests/                   uji regresi, fixture
└── docs/                    catatan teknis
```

## Pasang ke OpenCode

**Opsi A — junction (disarankan).** Edit di repo, langsung aktif, tanpa
copy yang basi.

```cmd
mklink /J "%USERPROFILE%\.config\opencode\skills\nulis-id" ^
  "G:\Project\SKILLS\writing-skills\skills\nulis-id"

mklink /J "%USERPROFILE%\.config\opencode\skills\review-naskah" ^
  "G:\Project\SKILLS\writing-skills\skills\review-naskah"
```

**Opsi B — project-local.** Hanya aktif saat bekerja di G:\Project. Tidak
bersaing dengan 300+ skill global.

```cmd
mkdir "G:\Project\.opencode\skills"
mklink /J "G:\Project\.opencode\skills\nulis-id" ^
  "G:\Project\SKILLS\writing-skills\skills\nulis-id"
```

**Opsi C — global tanpa simbolik.** Copy folder
`skills/nulis-id` ke `%USERPROFILE%\.config\opencode\skills\`.

## Memanggil skill

Tiga cara:

| Cara | Contoh | Keandalan |
|---|---|---|
| **Eksplisit** | `pakai skill nulis-id, cek bab 1` | paling andal |
| Otomatis | `perbaiki bahasa abstrak ini` | bergantung deskripsi |
| Langsung | `nulis-id: revisi paragraf ini` | andal |

Karena Manuel punya ratusan skill global, **panggilan eksplisit lebih
aman** daripada mengandalkan pencocokan otomatis.

Skill hanya menyuntik instruksi. Untuk menjalankan skrip, agen perlu tool
`bash`. Semua path di `SKILL.md` sudah absolut.

## Pakai langsung tanpa agen

Semua skrip jalan sendiri dari terminal:

```bash
S="G:\Project\SKILLS\writing-skills\skills\nulis-id\scripts"

# diagnosis menyeluruh
python "$S\manuscript_check.py" naskah.docx --stage revise -v

# per aturan
python "$S\lint_id.py" naskah.docx
python "$S\lint_id.py" --list                       # 52 aturan
python "$S\lint_id.py" naskah.md --only ID001,ID030

# gerbang klaim
python "$S\specificity_gate.py" naskah.docx --explain

# skor klise
python "$S\slop_scan.py" naskah.docx

# istilah
python "$S\terminology_ledger.py" --ledger istilah.json scan naskah.docx
```

Format didukung: `.txt` `.md` `.tex` `.docx`. `.docx` dibaca sebagai
ZIP+XML — **tidak perlu** python-docx atau Word terpasang.

## Tulis balik ke .docx

Rantai tiga langkah, gagal-tertutup:

```bash
# 1. periksa, terbitkan receipt ber-hash
python "$S\manuscript_check.py" naskah.docx --receipt-out receipt.json

# 2. susun rencana suntingan
#    {"author":"nulis-id","edits":[{"find":"di analisis","replace":"dianalisis"}]}

# 3. terapkan sebagai Track Changes
python "$S\docx_track_changes.py" --docx naskah.docx --edits edits.json \
    --receipt receipt.json --out naskah.revised.docx
```

Pengaman berlapis:

- Receipt wajib ada
- SHA-256 berkas wajib cocok dengan yang tercatat
- Penggantian wajib utuh dalam satu run (tidak melintasi hyperlink/field)
- Berkas asli tidak pernah ditulis; keluaran selalu `*.revised.docx`

Tanpa semua itu, tidak ada berkas dihasilkan. Pilih `--require-pass` untuk
menolak naskah yang masih punya temuan.

## Skrip

| Berkas | Baris | Fungsi |
|---|---|---|
| `lint_id.py` | 150 | CLI 52 aturan |
| `engine.py` | 330 | registry, Context, Finding, pelaporan |
| `rules_id.py` | 900 | 52 aturan (ID001–ID082) |
| `textio.py` | 330 | ekstraksi .docx/.tex/.md, pemecah kalimat |
| `slop_scan.py` | 260 | skor densitas klise |
| `specificity_gate.py` | 250 | gerbang klaim |
| `manuscript_check.py` | 250 | orkestrator + receipt |
| `terminology_ledger.py` | 250 | buku istilah |
| `docx_track_changes.py` | 320 | OOXML Track Changes |

Total sekitar 3.000 baris Python, **nol dependensi eksternal**. Hanya
pustaka standar.

## Aturan

52 aturan dalam 8 kategori:

| Rentang | Kategori | Contoh |
|---|---|---|
| ID001–ID015 | Ejaan & tipografi | `di mana` calque, desimal koma, reduplikasi |
| ID020–ID026 | Calque & frasa kaku | `melakukan analisis` → `menganalisis` |
| ID030–ID037 | Laras | kolokial, arkais, konjungsi di awal kalimat |
| ID040–ID047 | Kalimat | panjang, kedalaman klausa, kopula |
| ID050–ID052 | Kohesi | pembuka paragraf berulang, rujukan kabur |
| ID060–ID067 | Slop AI | hedge, hype, superlatif tanpa bukti |
| ID070–ID071 | Angka | ribuan titik, persen |
| ID080–ID082 | Akademik | akronim, paragraf tanpa sitasi, rasio pasif |

```bash
python "$S\lint_id.py" --list
```

## Kalibrasi

Katalog slop ada di
`skills/nulis-id/references/id/slop-katalog.json` — **data, bukan kode**.
Ubah bobot atau tambah frasa tanpa menyentuh Python.

Setelah mengubah aturan atau katalog, jalankan eval:

```bash
python evals/score.py
```

## Yang tidak dilakukan

- **Bukan alat bypass detektor AI.** Yang diperbaiki adalah logika, sitasi,
  dan akurasi angka. Prosa hasil LLM tetap bisa terdeteksi.
- **Tidak mengarang.** Angka dan sitasi yang tidak ada di sumber tetap
  ditandai `UNVERIFIED`, tidak diisi tebakan.
- **Tidak menggantikan penilaian.** Lint menangkap pola, bukan makna.
  Keselarasan rumusan–tujuan–simpulan harus dibaca manusia.
- **Bahasa Inggris masih terbatas.** Lihat `references/en/README.md`.

## Lisensi

MIT.