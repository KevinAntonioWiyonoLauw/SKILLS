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

Tidak butuh drive, path, atau username tertentu. Pilih satu.

### Untuk pengguna biasa — satu perintah, dari internet

Windows (PowerShell 5.1+, tanpa Python):

```powershell
irm https://<user>.github.io/<repo>/tools/install.ps1 | iex
```

macOS / Linux / WSL / Git Bash (tanpa Python; memakai `python3`, `jq`, atau
`node` mana pun yang ada):

```bash
curl -fsSL https://<user>.github.io/<repo>/tools/install.sh | sh -s -- --url https://<user>.github.io/<repo>/skills/
```

Butuh Python (lebih lengkap, termasuk pencatatan versi untuk deteksi
pembaruan):

```bash
curl -fsSL https://<user>.github.io/<repo>/tools/install.py | python - --url https://<user>.github.io/<repo>/skills/
```

Atau jalankan dari salinan lokal:

```bash
python tools/install.py --url https://<user>.github.io/<repo>/skills/
```

Installer menulis satu entri ke `opencode.json`, setelah membuat cadangan.
Tidak menyentuh setelan lain.

| Platform | Skrip | Butuh |
|---|---|---|
| Windows | `tools/install.ps1` | PowerShell 5.1 (bawaan Windows 10+) |
| macOS / Linux / WSL / Git Bash | `tools/install.sh` | `sh` + salah satu: `python3`, `jq`, `node` |
| Semua | `tools/install.py` | Python 3.11+ |

Ketiganya berperilaku sama: cadangan dulu, idempoten, `--remove`, `--print`,
`--dry-run`, dan menolak config berkomentar.

`install.py` sendiri mencatat versi ke `skills-manifest.json` sehingga
`tools/update.py` bisa mendeteksi pembaruan. Skrip `.sh` dan `.ps1` hanya
memasang; jalankan `python tools/update.py --record` sekali setelahnya bila
ingin deteksi pembaruan.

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
  "skills": ["https://<user>.github.io/<repo>/skills/"]
}
```

Katalog HTTP: OpenCode mengunduh `index.json`, lalu setiap berkas per skill
ke cache-nya. Tidak ada folder yang harus dipelihara pengguna. Versi di
`index.json` berubah otomatis saat isi skill berubah, jadi cache ikut
di-refresh.

### Kelola pemasangan

```bash
python tools/install.py --print          # lihat cuplikan, jangan tulis
python tools/install.py --dry-run        # simulasi
python tools/install.py --remove         # cabut entri
```

Installer **menolak** menyunting config yang memuat komentar — menulis
ulang JSON akan menghapus komentar pengguna. Dalam kasus itu ia mencetak
cuplikan untuk ditempel manual.

Setelah terpasang, jalankan `/reload` di OpenCode (config juga dimuat ulang
otomatis saat berkas disimpan).

### Ke mana berkas pergi

| Mode | Lokasi |
|---|---|
| `--url` katalog | cache OpenCode, dikelola otomatis |
| `--source` / lokal | folder yang ditunjuk, dibaca langsung |
| Config global | `~/.config/opencode/opencode.json` (atau `$XDG_CONFIG_HOME`) |
| Config proyek | `./opencode.json` atau `./.opencode/opencode.json` |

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
description tidak akan diiklankan ke model. Templat sudah memuat
`version: 0.1.0`.

Lalu perbarui indeks:

```bash
python tools/build_index.py
```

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

Kenapa digabung: OpenCode memakai `version` untuk memutuskan kapan cache
perlu disegarkan. Kalau hanya semver, lupa menaikkan versi berarti pengguna
tetap memakai berkas lama. Dengan hash di belakangnya, **perubahan isi
selalu menyegarkan cache**, sedangkan semver tetap terbaca manusia.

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

## Perbarui

Tidak ada cron, tidak ada daemon. Jalankan **perintah pemasangan yang sama
sekali lagi** — installer mendeteksi bahwa skill sudah terpasang, lalu
menampilkan status dan menu.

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

Non-interaktif (dipipe, CI, `irm | iex`) tetap dapat ringkasan status dan
daftar perintah, tanpa menggantung menunggu input.

Kalau Python tidak tersedia, `install.sh` dan `install.ps1` tetap bisa
memasang. Menjalankan ulang keduanya akan memberi tahu bahwa sudah
terpasang. Menu lengkap hanya ada di `install.py`.

### Tanpa menu — perintah langsung

```bash
python tools/update.py --check     # ada pembaruan? exit 2 bila ada
python tools/update.py --apply     # tarik & terapkan
python tools/verify.py --all       # periksa keutuhan
python tools/verify.py --all --repair
python tools/install.py --remove
```

Contoh keluaran `--check`:

```
sumber: ~/code/skills/skills
        repo tertinggal 3 commit
  SKILL          TERPASANG            TERSEDIA             STATUS
  nulis-id       1.0.0+a3f9c2b1d4e5   1.1.0+77b0c9e1a2f3   versi 1.0.0 -> 1.1.0
  review-naskah  1.0.0+71324fecd0a9   1.0.0+71324fecd0a9   terkini
```

Cara kerjanya berbeda menurut jenis sumber:

| Sumber | Deteksi | Terapkan |
|---|---|---|
| Folder lokal (git clone) | `git fetch`, laporkan commit tertinggal + beda versi | `git pull --ff-only`, bangun ulang `index.json`, catat |
| Katalog HTTP | unduh `index.json`, bandingkan versi | tidak ada yang bisa ditarik — OpenCode mengunduh sendiri; jalankan `/reload` |

`git pull` memakai `--ff-only`: bila repo kotor atau bercabang, pull ditolak
dan **tidak ada yang diubah**. Lebih baik gagal jelas daripada mencampur
perubahan.

### Kalau berkasnya rusak

`verify.py` menghitung ulang hash setiap berkas dan membandingkannya dengan
`index.json`. Yang terdeteksi:

- berkas hilang
- isi berubah (hash beda)
- berkas di disk yang belum masuk index
- `SKILL.md` hilang

`--repair` membangun ulang index dari keadaan disk. Berkas yang isinya
berbeda **dilaporkan, bukan ditimpa** — menghapus pekerjaan orang bukan
urusan alat pemeriksa.

Hash dinormalisasi ke LF sebelum dihitung, jadi CRLF di Windows dan LF di
Linux menghasilkan hash yang sama. Tanpa itu, setiap `git checkout` akan
memunculkan "isi berubah" palsu.

## Struktur

```
.
├── .github/workflows/
│   └── pages.yml           ← terbitkan skills/ sebagai katalog HTTP
├── skills/
│   ├── index.json          ← katalog, digenerate
│   ├── nulis-id/
│   │   ├── SKILL.md        ← wajib
│   │   ├── references/
│   │   ├── overlay/
│   │   └── scripts/
│   └── review-naskah/
│       └── SKILL.md
├── tools/
│   ├── build_index.py      ← regenerate index.json
│   ├── new_skill.py        ← scaffolder skill baru
│   ├── install.py          ← pasang (lintas platform, Python)
│   ├── install.sh          ← pasang di macOS/Linux/WSL
│   ├── install.ps1         ← pasang di Windows PowerShell
│   ├── version.py          ← lihat & naikkan versi
│   ├── update.py           ← deteksi & terapkan pembaruan
│   └── verify.py           ← periksa keutuhan & perbaiki
├── evals/                  ← pasangan manusia vs mesin
├── tests/                  ← uji regresi
├── docs/DESIGN.md          ← keputusan desain + alasan
├── LICENSE
└── README.md
```

## Menerbitkan

Supaya orang lain bisa memasang tanpa clone:

1. Push repo ke GitHub, branch `main`
2. **Settings → Pages → Source: GitHub Actions**
3. Push apa pun — workflow `.github/workflows/pages.yml` menguji, memeriksa
   `index.json` sinkron, lalu menerbitkan isi `skills/`

URL katalog jadi:

```
https://<user>.github.io/<repo>/skills/
```

Workflow sengaja gagal bila `index.json` basi atau ada uji yang tidak lulus.
Katalog yang rusak tidak akan pernah terbit.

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
python tools/version.py check           # semver semua skill sah?
python tools/verify.py --all            # berkas utuh?
python -m unittest discover -s tests -p "test_*.py"
python evals/score.py
```

`build_index.py --check` mengembalikan exit 2 kalau ada skill baru atau
berkas berubah tanpa indeks diperbarui. Keduanya sudah dipasang sebagai
pre-commit hook (`.githooks/pre-commit`) dan dijalankan di CI sebelum
menerbitkan.

## Lisensi

MIT. Lihat [LICENSE](LICENSE).