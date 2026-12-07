# Gerbang — laporan wajib sebelum selesai

Pekerjaan UI tidak dianggap selesai sampai ada laporan. Laporan ini bukan
formalitas: ia memaksa setiap keputusan punya alasan yang bisa dibaca orang
lain, dan membuat pelanggaran yang disengaja terlihat sebagai pilihan, bukan
kelalaian.

## Kapan gerbang dipakai

| Situasi | Format |
|---|---|
| Halaman baru, layar baru, redesain | **Laporan penuh** (empat blok) |
| Audit tampilan yang sudah ada | **Laporan penuh** |
| Edit terbatas: satu komponen, satu bagian, perbaikan copy | **Laporan ringkas** |
| Perbaikan satu kelas Tailwind | Tidak perlu laporan |

## Laporan penuh

Empat blok. Tidak boleh ada yang dilewati.

```
ARAH
  Posisi   : padat · tegas · netral
  Alasan   : alat kerja, dipakai berjam-jam, banyak data tabular
  Rujukan  : <satu prinsip yang diambil>
  Ditolak  : <satu hal yang sengaja tidak dilakukan, dengan alasan>

TEMUAN
  FT001  hero memakai gradien ungu-pink        → diperbaiki: satu warna + alpha
  FT007  kartu shadow-2xl                      → diperbaiki: ring + bayangan 12px
  FT023  3 tombol hover tanpa focus-visible    → diperbaiki: ditambahkan
  FT036  "99.9% uptime" di footer              → diperbaiki: dihapus, tidak ada sumber
  FT011  4 keluarga font                       → DIPERTAHANKAN: font mono hanya untuk
                                                 blok kode, tidak dipakai di UI

DIPERIKSA
  kontras       : 14 pasangan diukur, terendah 4.9:1 (label tabel)
  state         : 5 komponen × 7 state, semua terisi
  keyboard      : alur utama selesai tanpa tetikus
  reduced-motion: dihormati di 6 animasi
  reflow        : 360 / 768 / 1440 px, tanpa gulir horizontal
  zoom 200%     : lolos

SKOR
  slop_scan sebelum : 41 (sedang)
  slop_scan sesudah : 8 (bersih)
```

## Laporan ringkas

Untuk edit terbatas. Tetap menyebut aturan yang tersentuh.

```
LINGKUP
  <satu kalimat: apa yang diubah dan di mana>

ATURAN TERSENTUH
  FT023  tombol "Simpan" tidak punya focus-visible → diperbaiki
  FT019  gap 12 dan 16 di grid yang sama → disamakan ke 16

TIDAK DIPERIKSA
  kontras halaman lain, alur keyboard formulir lain (di luar lingkup)
```

Bagian **TIDAK DIPERIKSA** wajib ada. Laporan yang mengaku memeriksa semuanya
padahal hanya menyentuh satu komponen adalah laporan yang berbohong.

## Aturan laporan

1. **Setiap temuan bernomor.** Nomor dari `banned.md`, atau nomor pemeriksaan
   di bawah kalau bukan pola katalog.
2. **Setiap temuan punya keputusan.** Diperbaiki, atau dipertahankan dengan
   alasan. Tidak ada temuan yang dibiarkan tanpa keputusan.
3. **Alasan mempertahankan harus lebih kuat daripada alasan larangannya.**
   "Suka aja" bukan alasan.
4. **Angka, bukan kesan.** "Kontras terendah 4.9:1", bukan "kontras sudah
   bagus".
5. **Skor sebelum dan sesudah.** Tanpa itu, tidak ada bukti ada perbaikan.
6. **Jangan mengaku memeriksa yang tidak diperiksa.**

## Nomor pemeriksaan non-katalog

Untuk hal yang tidak masuk katalog pola:

```
C01  hierarki    — apakah satu elemen jelas paling penting?
C02  ritme       — apakah jarak antar kelompok > jarak dalam kelompok?
C03  arah        — apakah ada satu bahasa visual, bukan dua?
C04  konsistensi — apakah radius, spasi, dan warna berasal dari sistem?
C05  isi         — apakah semua teks nyata, tanpa placeholder?
C06  tepi        — apakah keadaan ekstrem ditangani? (teks 200%, 1 item,
                   1000 item, judul panjang)
```

## Keadaan ekstrem yang wajib diuji

Tampilan normal hampir selalu benar. Yang membedakan adalah tepinya.

| Uji | Cara |
|---|---|
| Teks 200% | Zoom peramban 200%, atau `font-size: 200%` di `<html>` |
| Judul sangat panjang | Ganti dengan 3× panjang aslinya |
| Daftar kosong | Hapus semua data |
| Daftar sangat panjang | 500 item, cek performa dan gulir |
| Satu karakter | Input berisi "a" |
| Angka besar | `999.999.999` di kolom angka |
| Bahasa lain | String 40% lebih panjang |
| Layar 360px | Ponsel kecil |
| Kontras tinggi | Mode kontras tinggi Windows |
| Tanpa gambar | Blokir semua gambar, apakah layout tetap utuh? |

Kalau salah satu gagal, itu temuan — bukan "di luar cakupan".

## Contoh laporan yang buruk

```
Sudah saya perbaiki tampilannya. Sekarang lebih rapi dan modern.
Kontras sudah bagus, animasi sudah halus, dan semuanya responsif.
```

Kenapa buruk: tidak ada nomor, tidak ada angka, "modern" bukan keputusan,
"kontras sudah bagus" tidak terukur, "responsif" tanpa menyebut lebar yang
diuji. Laporan ini tidak bisa diperiksa dan tidak bisa dipercaya.

## Contoh laporan yang bisa diperiksa

```
ARAH
  Posisi   : lapang · lembut · berkarakter
  Alasan   : halaman pemasaran satu tugas; pengunjung baru, bukan harian
  Rujukan  : pemisahan bagian lewat latar, bukan garis
  Ditolak  : efek glass WebGL — brief menyebut perangkat kelas bawah

TEMUAN
  FT001  gradien ungu→pink di hero          → diperbaiki
  FT004  text-black di atas bg-white        → diperbaiki: #1a1d21, 16.6:1
  FT007  tiga kartu shadow-2xl              → diperbaiki: elev-1
  FT018  empat section py-24 seragam        → diperbaiki: 64/96/48/32
  FT036  "10x faster" tanpa sumber          → diperbaiki: dihapus
  FT039  headline "Cepat. Rapi. Terukur."   → diperbaiki: satu klaim konkret

DIPERIKSA
  kontras   : 9 pasangan, terendah 4.9:1
  state     : 3 komponen × 7 state
  keyboard  : formulir pendaftaran selesai tanpa tetikus
  reflow    : 360 / 768 / 1440, tanpa gulir horizontal
  ekstrem   : judul 3× panjang → membungkus 3 baris, tidak terpotong
              daftar 0 item → tampil keadaan kosong
  zoom 200% : lolos

SKOR
  sebelum : 38 · sesudah : 6
```

Ini bisa diperiksa orang lain, dan bisa diuji ulang setelah perubahan
berikutnya.
