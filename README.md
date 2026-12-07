<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://github.com/KevinAntonioWiyonoLauw/SKILLS/raw/main/assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://github.com/KevinAntonioWiyonoLauw/SKILLS/raw/main/assets/banner-light.svg">
    <img src="https://github.com/KevinAntonioWiyonoLauw/SKILLS/raw/main/assets/banner-light.svg" alt="Skills — perkakas penulisan akademik Indonesia untuk agen AI" width="100%" />
  </picture>
</p>

<div align="center">

# Skills

<code>irm https://kevinantoniowiyonolauw.github.io/SKILLS/tools/install.ps1 | iex</code>

[Katalog](https://kevinantoniowiyonolauw.github.io/SKILLS/skills/index.json) · [Pasang](#pasang) · [Pakai](#pakai) · [Kelola](#kelola-pemasangan) · [Versi](#versi) · [Eval](#eval) · [FAQ](#faq)

[![pages](https://img.shields.io/github/actions/workflow/status/KevinAntonioWiyonoLauw/SKILLS/pages.yml?style=flat-square&label=pages&color=2ea043)](https://github.com/KevinAntonioWiyonoLauw/SKILLS/actions/workflows/pages.yml)
[![tes](https://img.shields.io/badge/tes-124%20OK-2ea043?style=flat-square)](tests/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](tools/)
[![skill](https://img.shields.io/badge/skill-5-2563eb?style=flat-square)](skills/)
[![MIT](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](LICENSE)

</div>

---

**Skills** adalah koleksi skill untuk agen AI. Setiap folder di `skills/` adalah satu skill mandiri yang bisa dipasang, dipakai, dan diperbarui sendiri-sendiri. Isinya sekarang perkakas penulisan akademik Bahasa Indonesia: satu skill menulis dan merevisi, satu skill menilai tanpa mengedit.

Tidak ada server, tidak ada daemon, tidak ada `pip install`. Skill adalah markdown dan skrip pustaka-standar. Katalognya satu berkas JSON yang diterbitkan GitHub Pages, dan versinya berubah sendiri saat isi skill berubah — jadi cache agen tidak pernah basi meski kamu lupa menaikkan semver.

## Apa yang dikejar

Setiap pasangan di bawah ini satu topik, ditulis dua kali. Yang kiri karangan mesin, yang kanan tulisan manusia. Semuanya tinggal di [`evals/`](evals/) dan dipakai `evals/score.py` serta `evals/score_ui.py` untuk mengukur apakah pemindai benar-benar bisa membedakannya — bukan sebagai contoh keluaran skill.

**Teks.** [`evals/pairs/`](evals/pairs/)

| **Abstrak gaya mesin** | **Abstrak yang bisa dipertahankan** |
|:--|:--|
| Dalam era digital yang terus berkembang pesat, sistem rekomendasi memainkan peran penting dalam meningkatkan pengalaman pengguna. Penting untuk dicatat bahwa personalisasi merupakan salah satu aspek krusial yang tidak dapat diabaikan. Hasil penelitian menunjukkan bahwa sistem yang dikembangkan berjalan dengan sangat baik dan memberikan performa yang memuaskan sesuai dengan harapan. | Eksperimen memakai data 18 bulan dari satu lokapasar elektronik Indonesia dengan 412.000 pengguna dan 96.000 produk. Pada pengguna dengan riwayat di bawah lima interaksi, hibrida mencatat presisi@10 sebesar 0,081, dibandingkan 0,034 pada kolaboratif. Selisihnya signifikan (uji Wilcoxon, p < 0,001, n = 4.200). Titik silang terjadi pada sekitar sebelas interaksi. |
| Nol angka, nol klaim yang bisa diuji. Kalimatnya benar semua dan tidak mengatakan apa pun. | Setiap kalimat membawa angka, satuan, atau batas. Yang tidak terukur ditandai, bukan dikarang. |

**UI.** [`evals/ui/`](evals/ui/)

| **Tombol & warna gaya mesin** | **Yang diputuskan** |
|:--|:--|
| `bg-gradient-to-r from-purple-500 to-pink-500` · `shadow-2xl` · `rounded-full` · `transition-all` · `text-gray-400` · hover `scale-105` tanpa `focus-visible` | `bg-[var(--accent)]` · `shadow-elev-1` (ring 1px + bayangan 12px) · `rounded-md` · `transition-colors` · `text-[var(--text-muted)]` (5.9:1) · hover mengubah permukaan, fokus punya cincin 2px |
| Terlihat "modern" karena memakai semua efek yang tersedia. Tidak ada yang dipilih. | Terlihat tenang karena setiap nilai berasal dari skala yang sama. |

Skor pemindai saat ini: teks **9/9 cek lolos** (selisih +51 sampai +90 poin), UI **9/9 cek lolos** (selisih +100 poin, versi manusia 0.0). Jalankan sendiri: `python evals/score.py` dan `python evals/score_ui.py`.

## Isi

| Skill | Fungsi | Untuk |
|---|---|---|
| [`nulis-id`](skills/nulis-id/SKILL.md) | Menulis, merevisi, dan memeriksa prosa akademik Indonesia — EYD V, laras masa kini, gerbang klaim | Skripsi, tesis, artikel SINTA, jurnal internasional |
| [`review-naskah`](skills/review-naskah/SKILL.md) | Menilai naskah tanpa mengedit — four-pass review dengan temuan berlokasi | Simulasi reviewer, cek kelayakan sidang, kesiapan submit |
| [`frontend-taste`](skills/frontend-taste/SKILL.md) | Menghentikan UI yang terbaca buatan mesin — arah desain, token, tipografi, ritme, state, kontras, microcopy, plus pemindai 40 pola | Landing page, dashboard, form, design system |
| [`frontend-motion`](skills/frontend-motion/SKILL.md) | Gerak yang menjelaskan sesuatu — spring, stagger, layout, shared element, scroll, 3D perspective, anggaran performa | Animasi, transisi halaman, parallax, tilt |
| [`ui-registry`](skills/ui-registry/SKILL.md) | Memasang komponen nyata alih-alih menulis ulang — shadcn CLI, Liquid Glass, ObsidianUI, atribusi MIT, resep glass CSS | Komponen siap pakai, efek visual, blok landing |

`nulis-id` memuat 24 berkas: rujukan per bagian (pendahuluan, metode, hasil-pembahasan, simpulan, abstrak), checklist EYD V, katalog slop, overlay per jalur publikasi, dan sembilan skrip Python untuk lint, pemindaian slop, gerbang spesifisitas, dan pelacakan istilah. `review-naskah` sengaja satu berkas — tugasnya menilai, bukan mengubah.

Tiga skill frontend bekerja berlapis: `frontend-taste` memutuskan **apakah** tampilannya diputuskan, `frontend-motion` mengatur **bagaimana** ia bergerak, `ui-registry` mencegah **menulis ulang** yang sudah ada. Ketiganya menolak hal yang sama: pekerjaan yang tidak punya alasan yang bisa dibaca orang lain.

## Pasang

Tidak butuh drive, path, atau username tertentu. Pilih satu pintu.

### Satu perintah, dari internet

Windows (PowerShell 5.1+, tanpa Python):

```powershell
irm https://kevinantoniowiyonolauw.github.io/SKILLS/tools/install.ps1 | iex
```

macOS / Linux / WSL / Git Bash (tanpa Python; memakai `python3`, `jq`, atau `node` mana pun yang ada):

```bash
curl -fsSL https://kevinantoniowiyonolauw.github.io/SKILLS/tools/install.sh | sh -s -- --url https://kevinantoniowiyonolauw.github.io/SKILLS/skills/
```

Python (paling lengkap — menu, deteksi pembaruan, perbaikan):

```bash
curl -fsSL https://kevinantoniowiyonolauw.github.io/SKILLS/tools/install.py | python - --url https://kevinantoniowiyonolauw.github.io/SKILLS/skills/
```

Ketiganya berperilaku sama: **cadangan dulu**, idempoten, `--remove`, `--print`, `--dry-run`, dan menolak config yang memuat komentar. Kalau Python tersedia di mesin, `.sh` dan `.ps1` menyerahkan pekerjaan ke `install.py` supaya kamu dapat menu yang sama.

| Platform | Skrip | Butuh |
|---|---|---|
| Windows | `tools/install.ps1` | PowerShell 5.1 (bawaan Windows 10+) |
| macOS / Linux / WSL / Git Bash | `tools/install.sh` | `sh` + salah satu: `python3`, `jq`, `node` |
| Semua | `tools/install.py` | Python 3.11+ |

### Sudah clone repo — pakai folder lokal

```bash
python tools/install.py                 # global, sumber = skills/ repo ini
python tools/install.py --project       # config proyek (./opencode.json)
python tools/install.py --source /opt/skills
```

### Manual — tambah satu baris

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["https://kevinantoniowiyonolauw.github.io/SKILLS/skills/"]
}
```

Katalog HTTP: agen mengunduh `index.json`, lalu setiap berkas per skill ke cache-nya. Tidak ada folder yang harus dipelihara. Setelah terpasang, jalankan `/reload` (config juga dimuat ulang otomatis saat berkas disimpan).

### Ke mana berkas pergi

| Mode | Lokasi |
|---|---|
| `--url` katalog | cache agen, dikelola otomatis |
| `--source` / lokal | folder yang ditunjuk, dibaca langsung |
| Config global | `~/.config/opencode/opencode.json` (atau `$XDG_CONFIG_HOME`) |
| Config proyek | `./opencode.json` atau `./.opencode/opencode.json` |
| Catatan versi | `skills-manifest.json`, di folder yang sama dengan config |

Installer **menolak** menyunting config yang memuat komentar — menulis ulang JSON akan menghapus komentar pengguna. Dalam kasus itu ia mencetak cuplikan untuk ditempel manual.

## Pakai

Panggil dengan `@` diikuti ID skill:

```
@nulis-id cek bab 1 di G:\Project\skripsi\05_Draft_Proposal\bab1.md
```

```
@review-naskah nilai naskah ini seperti reviewer jurnal
```

ID skill = **nama folder**, bukan `name` di frontmatter. Peka huruf besar-kecil. Atau sebutkan namanya dalam kalimat biasa — skill dengan `description` yang jelas akan dicocokkan otomatis.

### Contoh frontend

```
@frontend-taste bikin landing page buat produk absensi kampus
```

```
@frontend-taste periksa folder src/ — kenapa tampilannya kelihatan AI?
```

```
@frontend-motion bikin kartu mata kuliah muncul dengan stagger, ada tilt 3D
```

```
@ui-registry pasang GlassButton dari Liquid Glass buat tombol deploy
```

Ketiganya bisa dipanggil berurutan untuk satu pekerjaan: `frontend-taste` memutuskan arah dan memeriksa, `frontend-motion` menambahkan gerak, `ui-registry` memasang komponen yang sudah ada.

## Memindai UI

`frontend-taste` membawa pemindai yang menghitung pola template, bukan menebak.

```bash
python skills/frontend-taste/scripts/slop_scan.py ../proyek-ku/src
python skills/frontend-taste/scripts/slop_scan.py src --json
python skills/frontend-taste/scripts/slop_scan.py src --top 5
python skills/frontend-taste/scripts/slop_scan.py src --fail-over 20
python skills/frontend-taste/scripts/slop_scan.py --rules
```

Ambangnya: **< 15 bersih**, **15-35 ringan**, **35-60 sedang** (perlu diarahkan ulang), **> 60 berat** (bangun ulang). Skor bukan izin berhenti berpikir — arah, hierarki, dan ritme tetap tugas manusia.

Yang dideteksi mesin: 25 dari 40 aturan. Sisanya 15 aturan sengaja hanya untuk manusia, dan pemindai mencetak daftarnya supaya jelas apa yang belum diperiksa.

## Kelola pemasangan

Jalankan **perintah pemasangan yang sama sekali lagi**. Installer mendeteksi bahwa skill sudah terpasang, lalu menampilkan status dan menu:

```
$ python tools/install.py
sumber   : G:/Project/SKILLS/skills
config   : C:/Users/.../.config/opencode/opencode.json
tindakan : sudah terpasang
sumber   : G:/Project/SKILLS/skills
           repo tertinggal 2 commit

  SKILL          TERPASANG            TERSEDIA             STATUS
  nulis-id       1.0.0+7fc3aac98829   1.1.0+696f4865f7b7   versi 1.0.0 -> 1.1.0
  review-naskah  1.0.0+55a1d528a0c7   1.0.0+55a1d528a0c7   terkini

  1 dari 2 skill punya pembaruan.

  Pilih:
    [1] Perbarui sekarang
    [2] Periksa keutuhan berkas
    [3] Perbaiki kalau ada yang rusak
    [4] Cabut pemasangan
    [5] Batal
```

| Menu | Yang dilakukan |
|---|---|
| **1. Perbarui** | `git pull --ff-only`, bangun ulang `index.json`, segarkan catatan. Untuk katalog HTTP: mengingatkan `/reload` |
| **2. Periksa** | Bandingkan hash setiap berkas dengan `index.json`; laporkan yang hilang atau berubah |
| **3. Perbaiki** | Bangun ulang `index.json` dari disk, segarkan catatan, pull bila tertinggal. **Tidak** membuang perubahan lokal — hanya dilaporkan |
| **4. Cabut** | Hapus entri dari config dan catatan, dengan konfirmasi |

Non-interaktif (dipipe, CI, `irm | iex`) tetap dapat ringkasan status dan daftar perintah, tanpa menggantung menunggu input.

### Tanpa menu — perintah langsung

```bash
python tools/update.py --check     # ada pembaruan? exit 2 bila ada
python tools/update.py --apply     # tarik & terapkan
python tools/verify.py --all       # periksa keutuhan
python tools/verify.py --all --repair
python tools/install.py --remove
```

Cara kerja berbeda menurut jenis sumber:

| Sumber | Deteksi | Terapkan |
|---|---|---|
| Folder lokal (git clone) | `git fetch`, laporkan commit tertinggal + beda versi | `git pull --ff-only`, bangun ulang `index.json`, catat |
| Katalog HTTP | unduh `index.json`, bandingkan versi | tidak ada yang bisa ditarik — agen mengunduh sendiri; jalankan `/reload` |

`git pull` memakai `--ff-only`: bila repo kotor atau bercabang, pull ditolak dan **tidak ada yang diubah**. Lebih baik gagal jelas daripada mencampur perubahan.

### Kalau berkasnya rusak

`verify.py` menghitung ulang hash setiap berkas dan membandingkannya dengan `index.json`. Yang terdeteksi: berkas hilang, isi berubah, berkas di disk yang belum masuk index, dan `SKILL.md` hilang.

`--repair` membangun ulang index dari keadaan disk. Berkas yang isinya berbeda **dilaporkan, bukan ditimpa** — menghapus pekerjaan orang bukan urusan alat pemeriksa.

Hash dinormalisasi ke LF sebelum dihitung, jadi CRLF di Windows dan LF di Linux menghasilkan hash yang sama. Urutan berkas juga dipatok ke path POSIX — tanpa keduanya, setiap `git checkout` akan memunculkan "isi berubah" palsu dan CI gagal di platform yang berbeda.

## Versi

Setiap skill punya `version` semver di frontmatter `SKILL.md`.

```yaml
---
name: Nulis ID
version: 1.2.0
description: ...
---
```

`index.json` menggabungkannya dengan hash isi:

```json
{ "name": "nulis-id", "version": "1.2.0+a3f9c2b1d4e5", "files": ["..."] }
```

Kenapa digabung: agen memakai `version` untuk memutuskan kapan cache perlu disegarkan. Kalau hanya semver, lupa menaikkan versi berarti pengguna tetap memakai berkas lama. Dengan hash di belakangnya, **perubahan isi selalu menyegarkan cache**, sedangkan semver tetap terbaca manusia.

### Aturan menaikkan

| Perubahan | Naikkan |
|---|---|
| Typo, contoh, dokumentasi | `patch` |
| Aturan/berkas baru, tetap kompatibel | `minor` |
| Kode aturan berubah arti, format berkas berubah, nama skill berubah | `major` |

```bash
python tools/version.py list
python tools/version.py bump nulis-id patch
python tools/version.py bump nulis-id minor --note "aturan ID083"
python tools/version.py set nulis-id 2.0.0
python tools/version.py check          # exit 2 bila ada versi tak sah
python tools/build_index.py            # selalu setelah bump
```

`--note` menulis entri ke `skills/<id>/CHANGELOG.md`.

## Tambah skill baru

```bash
python tools/new_skill.py naskah-inggris
python tools/build_index.py
```

Menghasilkan `skills/naskah-inggris/` dengan `SKILL.md` bertemplat dan subfolder `references/`, `scripts/`. Isi `description`-nya — skill tanpa description tidak akan diiklankan ke model.

Empat hal yang menentukan apakah skill berguna atau cuma prompt panjang:

1. **`description` adalah satu-satunya bagian yang menentukan pemanggilan otomatis.** Isi dengan pemicu konkret dalam bahasa yang dipakai pengguna, bukan ringkasan akademik. Sebut juga kapan skill **tidak** dipakai.
2. **Path di dalam skill relatif terhadap folder `SKILL.md`.** Jangan menulis path absolut mesin sendiri — skill jadi tidak portabel.
3. **Skill menyuntik instruksi, bukan kemampuan.** Kalau butuh menjalankan skrip, sebut path-nya dan pastikan host punya shell.
4. **Nol dependensi lebih baik.** `nulis-id` hanya memakai pustaka standar Python. Itu membuatnya jalan di mesin mana pun tanpa `pip install`.

### Kalau koleksi membesar

Dengan banyak skill, setiap langkah model membaca daftar ID dan deskripsi semuanya. Puluhan skill mulai memakan konteks dan mengaburkan pemilihan. Sembunyikan yang jarang dipakai:

```yaml
---
name: Nama Tampilan
description: ...
metadata:
  opencode/autoinvoke: false
---
```

Skill tetap terdaftar dan tetap bisa dipanggil dengan `@id`, hanya tidak diiklankan ke model.

## Eval

`evals/` berisi pasangan manusia vs mesin. Dua penilai, satu kontrak: **skor mesin wajib jauh lebih tinggi**.

### Teks — `evals/score.py`

Tiga topik: abstrak, metode, pembahasan.

```
PASANGAN            SLOP mns   mesin       Δ   UNVER    ERR  HASIL
01-abstrak              10.1   100.0   +89.9   2/5     0/0   OK
02-metode                8.8    59.8   +51.0   1/3     0/0   OK
03-pembahasan           16.2   100.0   +83.8   5/5     0/1   OK

  9/9 cek lolos (100%)
```

### UI — `evals/score_ui.py`

Tiga topik: hero landing, form login, kartu dashboard. Setiap pasangan punya `mesin.html` yang sengaja melanggar katalog dan `manusia.html` yang memegang aturan.

```
PASANGAN           MESIN  MANUSIA  SELISIH  HASIL
01-hero            100.0      0.0   +100.0  OK
02-form            100.0      0.0   +100.0  OK
03-dashboard       100.0      0.0   +100.0  OK

  9/9 cek lolos (100%)
```

`score_ui.py` memeriksa tiga hal per pasangan: mesin lebih tinggi, selisih minimal 15 poin, dan versi manusia sendiri tetap di bawah ambang bersih. Kalau suatu saat aturan dilonggarkan sampai pemindai tidak lagi memisahkan keduanya, eval ini gagal dan itu terlihat di CI.

## Verifikasi setelah mengubah apa pun

```bash
python tools/build_index.py --check     # index.json sinkron?
python tools/version.py check           # semver semua skill sah?
python tools/verify.py --all            # berkas utuh?
python -m unittest discover -s tests -p "test_*.py"
python evals/score.py
python evals/score_ui.py
```

`build_index.py --check` mengembalikan exit 2 kalau ada skill baru atau berkas berubah tanpa indeks diperbarui. Pemeriksaan indeks, uji, dan kedua eval sudah dipasang sebagai pre-commit hook (`.githooks/pre-commit`) dan dijalankan di CI sebelum menerbitkan.

## Struktur

```
.
├── .github/workflows/
│   └── pages.yml           ← uji, periksa index, eval, terbitkan katalog
├── skills/
│   ├── index.json          ← katalog, digenerate
│   ├── nulis-id/
│   │   ├── SKILL.md        ← wajib
│   │   ├── references/     ← rujukan per bagian + EYD V
│   │   ├── overlay/        ← jalur publikasi
│   │   └── scripts/        ← lint, slop scan, gerbang klaim
│   ├── review-naskah/
│   │   └── SKILL.md
│   ├── frontend-taste/
│   │   ├── SKILL.md
│   │   ├── references/     ← banned (FT001-FT040), arah, token, tipe,
│   │   │                      layout, state, a11y, copy, gaya rumah, gerbang
│   │   └── scripts/        ← slop_scan.py + rules_ui.py
│   ├── frontend-motion/
│   │   ├── SKILL.md
│   │   └── references/     ← spring, resep, perspective, scroll, perf, rumah
│   └── ui-registry/
│       ├── SKILL.md
│       └── references/     ← liquid-glass, obsidianui, shadcn,
│                              glass-css, atribusi
├── tools/
│   ├── build_index.py      ← regenerate index.json
│   ├── new_skill.py        ← scaffolder skill baru
│   ├── install.py          ← pasang (lintas platform, Python)
│   ├── install.sh          ← pasang di macOS/Linux/WSL
│   ├── install.ps1         ← pasang di Windows PowerShell
│   ├── version.py          ← lihat & naikkan versi
│   ├── update.py           ← deteksi & terapkan pembaruan
│   └── verify.py           ← periksa keutuhan & perbaiki
├── evals/
│   ├── pairs/              ← manusia vs mesin (teks)
│   ├── ui/                 ← manusia vs mesin (HTML)
│   ├── score.py            ← penilai teks
│   └── score_ui.py         ← penilai UI
├── tests/                  ← 124 uji regresi
├── assets/                 ← banner README
├── docs/DESIGN.md          ← keputusan desain + alasan
├── LICENSE
└── README.md
```

## Menerbitkan

Sudah terbit. Katalog hidup di:

```
https://kevinantoniowiyonolauw.github.io/SKILLS/skills/
```

Workflow `.github/workflows/pages.yml` menguji, memeriksa `index.json` sinkron, memeriksa semver, lalu menerbitkan isi repo. Pages memakai `build_type: workflow` dan `enablement: true`, jadi repo hasil fork tidak gagal di langkah `configure-pages`.

Workflow sengaja gagal bila `index.json` basi atau ada uji yang tidak lulus. Katalog yang rusak tidak akan pernah terbit.

## FAQ

**Apakah skill ini butuh internet saat dipakai?**
Tidak, setelah terpasang. Kalau memakai katalog HTTP, hanya pemasangan dan pembaruan yang menyentuh jaringan.

**Kenapa `review-naskah` cuma satu berkas?**
Karena tugasnya menilai, bukan mengubah. Alat yang boleh mengedit cenderung mulai mengedit. Pemisahan itu disengaja.

**Apakah `nulis-id` bisa dipakai untuk bahasa Inggris?**
Ada `references/en/register-and-voice.md` untuk register dan voice, tapi inti aturannya EYD V — bahasa Indonesia. Untuk naskah Inggris, yang relevan hanya bagian register.

**Bagaimana kalau installer mengubah `opencode.json` saya?**
Installer selalu membuat cadangan lebih dulu, hanya menambah satu entri di `skills`, dan tidak menyentuh setelan lain. `--print` menunjukkan cuplikan tanpa menulis, `--dry-run` mensimulasikan, `--remove` mencabut.

**Kenapa versinya ada `+hash` di belakang?**
Supaya cache agen ikut segar saat isi berubah, meski kamu lupa menaikkan semver. Semver tetap terbaca manusia.

## Aturan yang tidak bisa ditawar

- **Tidak mengarang.** Kalau sumber tidak ada, tandai tidak terverifikasi.
- **Tidak menulis ulang lebih dari yang diminta.** Satu paragraf diminta, satu paragraf disentuh.
- **Membedakan temuan dari selera.** Review tanpa nomor baris bukan review.

## Lisensi

MIT — lihat [LICENSE](LICENSE). Copyright (c) 2026 Manuel.
