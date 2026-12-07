# Arah desain — dari brief, bukan dari template

Tampilan yang tidak punya arah selalu berakhir sama: ungu-biru, kartu
membulat, ikon garis, tiga kolom fitur. Bukan karena itu buruk, tapi karena
itu pilihan yang tidak dipilih siapa pun.

Arah diambil dari **brief**, bukan dari galeri. Dokumen ini menjelaskan cara
menurunkannya.

## Langkah 1 — Baca brief, cari empat hal

Sebelum menulis satu baris CSS, jawab empat pertanyaan. Kalau tidak bisa
dijawab dari brief, tanyakan ke pemiliknya. Menebak di sini berarti
membangun di atas asumsi.

| Pertanyaan | Kenapa penting |
|---|---|
| **Siapa yang memakai, dalam kondisi apa?** | Mahasiswa di warnet dengan koneksi lambat ≠ eksekutif di laptop retina. Menentukan kepadatan, ukuran teks, dan apakah animasi boleh ada. |
| **Apa satu hal yang harus paling terlihat?** | Hierarki. Kalau semuanya menonjol, tidak ada yang menonjol. |
| **Di mana ia dipakai?** | Layar lebar di ruang rapat, atau ponsel sambil berjalan. Menentukan target sentuh dan reflow. |
| **Apa yang sudah dikenal penggunanya?** | Alat yang meniru pola yang dikenal lebih cepat dipelajari daripada yang menciptakan pola baru. |

## Langkah 2 — Pilih sumbu, bukan tema

Arah bukan "minimalis" atau "modern". Itu label, bukan keputusan. Pilih
posisi pada tiga sumbu:

### Sumbu 1 — Kepadatan
`lapang ←————•————→ padat`

- **Lapang** (8-12 elemen per layar): pemasaran, onboarding, satu tugas
  per layar.
- **Padat** (30-60 elemen): dashboard, tabel, alat kerja. Pengguna
  berpengalaman memilih padat karena berpindah lebih cepat.

Kepadatan menentukan skala spasi. Salah pilih di sini, sisanya ikut salah.

### Sumbu 2 — Kontras nilai
`lembut ←————•————→ tegas`

- **Lembut**: selisih permukaan 2-4% kecerahan, batas samar, bergantung
  pada jarak dan tipografi untuk memisahkan.
- **Tegas**: batas 1px jelas, selisih permukaan 6-10%, blok warna solid.

Lembut gagal di layar murah dengan sudut pandang miring. Tegas gagal di
antarmuka yang butuh ketenangan.

### Sumbu 3 — Karakter
`netral ←————•————→ berkarakter`

- **Netral**: warna merek hanya di aksen, tipografi sistem, sudut kecil.
  Cocok untuk alat yang dipakai berjam-jam.
- **Berkarakter**: warna merek mengisi permukaan, tipografi display, sudut
  besar atau siku, tekstur.

Karakter tinggi menarik perhatian sekali; netral bertahan dipakai seratus
kali. Pilih menurut frekuensi pemakaian, bukan menurut kesan pertama.

## Langkah 3 — Turunkan keputusan dari sumbu

Setelah tiga sumbu dipilih, keputusan lain mengikuti. Ini yang membuat
tampilan terasa diputuskan, bukan dirakit.

| Kalau | Maka |
|---|---|
| Padat + tegas | Radius 6-8px, spasi 4/8/12, teks 13-14px, baris tabel 32px |
| Padat + lembut | Radius 8px, batas hanya di header tabel, pemisah lewat latar bergantian |
| Lapang + berkarakter | Radius 16-24px atau 0, satu warna penuh sebagai latar bagian, tipografi display |
| Lapang + netral | Radius 10-12px, latar putih, satu aksen tipis, ruang kosong sebagai bahan utama |

## Langkah 4 — Ambil satu rujukan, ambil prinsipnya

Rujukan sah dipakai. Yang tidak sah: menyalin tampilan.

Cara memakainya:

1. Pilih **satu** rujukan, bukan tujuh.
2. Sebutkan **apa yang diambil** — biasanya satu hal: cara ia memisahkan
   bagian tanpa garis, atau cara ia memakai satu warna di tiga nilai.
3. Sebutkan **apa yang tidak diambil** — dan kenapa tidak cocok dengan
   brief.

Contoh yang bisa dipertanggungjawabkan:

> Rujukan: katalog komponen Liquid Glass. Yang diambil: prinsip bahwa
> kontrol harus terlihat seperti satu bahan, sehingga tombol dan tab
> berbagi radius dan ketebalan tepi yang sama. Yang tidak diambil: efek
> refraksi WebGL — brief menyebut perangkat kelas bawah dan koneksi lambat.

Contoh yang tidak bisa dipertanggungjawabkan:

> "Bikin kayak Stripe."

Kalimat itu tidak menyebut apa yang diambil, jadi tidak bisa diperiksa dan
tidak bisa diterapkan ke halaman lain.

## Langkah 5 — Tulis arahnya, satu paragraf

Sebelum menulis kode, tulis arah dalam satu paragraf yang bisa dibaca orang
lain. Formatnya:

```
Arah: <posisi tiga sumbu>.
Alasan: <dari brief — siapa, kondisi, tugas utama>.
Yang diambil dari rujukan: <satu prinsip>.
Yang sengaja tidak dilakukan: <satu hal, dengan alasan>.
```

Kalau paragraf ini tidak bisa ditulis, arahnya belum ada — dan apa pun yang
dibangun setelahnya akan jadi template.

## Yang bukan arah

- **"Modern"** — tidak menentukan apa pun.
- **"Clean"** — sama.
- **"Seperti Apple"** — nama merek, bukan keputusan.
- **Daftar efek** (glassmorphism, neumorphism, brutalism) — teknik tanpa
  maksud. Teknik boleh dipakai, tapi setelah arah ditentukan, bukan sebagai
  pengganti arah.
- **Palet warna saja** — warna adalah akibat dari arah, bukan arah itu
  sendiri.

## Arah yang diwarisi

Kalau proyek sudah punya arah (token, komponen, halaman lain), jangan
menciptakan arah baru. Baca yang ada, lalu perluas.

Cara memeriksa apakah arah benar-benar ada:

- Apakah ada berkas token? (kalau tidak ada, arahnya masih di kepala
  seseorang)
- Apakah dua halaman berbeda memakai radius dan spasi yang sama?
- Apakah ada warna yang muncul sekali lalu tidak pernah lagi? (tanda
  keputusan yang tidak selesai)

Kalau arah belum ada, menambahkannya adalah pekerjaan pertama — bukan
pekerjaan terakhir.
