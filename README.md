# Skills

Koleksi skill untuk agen AI. Setiap folder di `skills/` adalah satu skill
mandiri yang bisa dipasang, dipakai, dan diperbarui sendiri-sendiri.

Saat ini berisi perkakas penulisan akademik Bahasa Indonesia.

## Isi

| Skill | Fungsi |
|---|---|
| [`nulis-id`](skills/nulis-id/SKILL.md) | Menulis, merevisi, dan memeriksa prosa akademik Indonesia — EYD V, laras masa kini, gerbang klaim |
| [`review-naskah`](skills/review-naskah/SKILL.md) | Menilai naskah tanpa mengedit — four-pass review dengan temuan berlokasi |

## Pasang

Tiga cara, dari yang paling sederhana.

### 1. Folder lokal

Clone repo di mana saja, lalu tambahkan satu baris ke `opencode.json`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["G:/Project/SKILLS/skills"]
}
```

Semua skill langsung terdaftar. Tidak perlu menyalin per skill, tidak perlu
symlink. Config reload tanpa restart.

### 2. Katalog HTTP — tanpa clone

Repo bisa disajikan lewat GitHub Pages, lalu:

```jsonc
{ "skills": ["https://<user>.github.io/<repo>/skills/"] }
```

OpenCode mengunduh `index.json`, lalu setiap berkas per skill. Versi di
`index.json` berubah otomatis saat isi skill berubah, jadi cache ikut
di-refresh.

### 3. Global — untuk semua proyek

Sama seperti nomor 1, tetapi tulis di
`~/.config/opencode/opencode.json`. Entri `skills` di config global berlaku
untuk setiap sesi.

## Pakai

Panggil dengan `@` diikuti ID skill:

```
@nulis-id cek bab 1 di G:\Project\skripsi\05_Draft_Proposal\bab1.md
```

```
@review-naskah nilai naskah ini seperti reviewer jurnal
```

ID skill = **nama folder**, bukan `name` di frontmatter. Peka huruf
besar-kecil.

Atau sebutkan namanya dalam kalimat biasa — skill dengan `description`
yang jelas akan dicocokkan otomatis.

## Tambah skill baru

```bash
python tools/new_skill.py naskah-inggris
```

Menghasilkan `skills/naskah-inggris/` dengan `SKILL.md` bertemplat dan
subfolder `references/`, `scripts/`. Isi `description`-nya — skill tanpa
description tidak akan diiklankan ke model.

Lalu perbarui indeks:

```bash
python tools/build_index.py
```

## Struktur

```
.
├── skills/
│   ├── index.json          ← katalog HTTP, digenerate
│   ├── nulis-id/
│   │   ├── SKILL.md        ← wajib
│   │   ├── references/
│   │   ├── overlay/
│   │   └── scripts/
│   └── review-naskah/
│       └── SKILL.md
├── tools/
│   ├── build_index.py      ← regenerate index.json
│   └── new_skill.py        ← scaffolder skill baru
├── evals/                  ← pasangan manusia vs mesin
├── tests/                  ← uji regresi
├── docs/DESIGN.md          ← keputusan desain + alasan
├── LICENSE
└── README.md
```

## Aturan penulisan skill

Empat hal yang menentukan apakah skill berguna atau cuma prompt panjang:

**1. `description` adalah satu-satunya bagian yang menentukan pemanggilan
otomatis.** Isi dengan pemicu konkret dalam bahasa yang dipakai pengguna,
bukan ringkasan akademik. Sebut juga kapan skill **tidak** dipakai.

**2. Path di dalam skill relatif terhadap folder `SKILL.md`.** Jangan
menulis path absolut mesin sendiri — skill jadi tidak portabel.

**3. Skill menyuntik instruksi, bukan kemampuan.** Kalau butuh menjalankan
skrip, sebut path-nya dan pastikan host punya shell. Jangan menganggap
skrip jalan sendiri.

**4. Nol dependensi lebih baik.** `nulis-id` hanya memakai pustaka standar
Python. Itu membuatnya jalan di mesin mana pun tanpa `pip install`.

## Aturan yang tidak bisa ditawar

- **Tidak mengarang.** Kalau sumber tidak ada, tandai tidak terverifikasi.
- **Tidak menulis ulang lebih dari yang diminta.** Satu paragraf diminta,
  satu paragraf disentuh.
- **Membedakan temuan dari selera.** Review tanpa nomor baris bukan review.

## Kalau koleksi membesar

Dengan banyak skill, setiap langkah model membaca daftar ID dan deskripsi
semua skill. Puluhan skill mulai memakan konteks dan mengaburkan pemilihan.

Sembunyikan yang jarang dipakai dari daftar otomatis:

```yaml
---
name: Nama Tampilan
description: ...
metadata:
  opencode/autoinvoke: false
---
```

Skill tetap terdaftar dan tetap bisa dipanggil dengan `@id`, hanya tidak
diiklankan ke model. Pakai untuk skill yang dipanggil secara sengaja,
bukan yang perlu ditemukan otomatis.

## Verifikasi setelah mengubah apa pun

```bash
python tools/build_index.py --check     # index.json sinkron?
python -m unittest discover -s tests -p "test_*.py"
python evals/score.py
```

`build_index.py --check` mengembalikan exit 2 kalau ada skill baru atau
berkas berubah tanpa indeks diperbarui. Cocok dipasang sebagai pre-commit.

## Lisensi

MIT. Lihat [LICENSE](LICENSE).