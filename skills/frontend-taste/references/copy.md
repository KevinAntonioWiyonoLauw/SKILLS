# Microcopy — kata yang tidak berbunyi seperti brosur

Teks antarmuka adalah bagian dari desain, bukan hiasan di atasnya. Tombol
dengan kata yang salah membuat alur yang benar terasa rusak.

## Prinsip

1. **Sebut apa yang terjadi, bukan betapa hebatnya.** "Kirim laporan" >
   "Supercharge your workflow".
2. **Kata kerja di awal.** Tombol dipindai, bukan dibaca sebagai kalimat.
3. **Panjang mengikuti kepastian.** Kalau tindakannya jelas, satu kata. Kalau
   berisiko, jelaskan akibatnya.
4. **Konsisten.** Satu hal, satu istilah. Kalau "hapus" di satu tempat,
   jangan "buang" di tempat lain.
5. **Jangan bercanda di jalur yang bisa merusak data.**

## Tombol

| Buruk | Baik | Kenapa |
|---|---|---|
| Submit | Simpan perubahan | Menyebut akibatnya |
| OK | Hapus 3 berkas | Konfirmasi harus menyebut apa yang dikonfirmasi |
| Klik di sini | Unduh PDF | Kata "klik" bergantung pada perangkat |
| Lanjutkan | Pilih mata kuliah | Menyebut langkah berikutnya |
| Ya / Tidak | Simpan draf / Buang draf | "Ya" tidak berarti apa pun tanpa konteks |
| Get Started | Coba gratis 14 hari | Menyebut syaratnya |
| Learn More | Lihat cara kerjanya | Menyebut isi tujuannya |

Aturan: **tombol menyebut hasil, bukan proses.** "Simpan" lebih baik dari
"Proses penyimpanan".

## Judul dan subjudul

Judul yang baik punya satu klaim yang bisa diperiksa.

| Buruk | Baik |
|---|---|
| Revolutionize your workflow | Kirim laporan bulanan dalam 30 detik |
| The future of learning | Peta prasyarat untuk dua versi kurikulum |
| Seamless collaboration | Dua orang bisa menyunting satu berkas sekaligus |
| Next-generation analytics | Angka diperbarui setiap 5 menit |
| Empowering students | Arsip ujian 6 tahun, 1.240 berkas |

Subjudul menjelaskan **bagaimana** atau **untuk siapa**, bukan mengulang
judul dengan sinonim.

## Pesan kosong

Struktur tiga bagian:

```
<apa yang akan muncul di sini>
<kenapa masih kosong, kalau tidak jelas>
<apa yang bisa dilakukan sekarang>
```

Contoh:

> Belum ada mata kuliah dipilih.
> Pilih minimal satu untuk melihat peta prasyaratnya.
> **[Pilih mata kuliah]**

Bukan:

> Belum ada data. 🚀

## Pesan error

Struktur: **apa yang salah + cara memperbaikinya**. Tanpa menyalahkan.

| Buruk | Baik |
|---|---|
| Input tidak valid | Alamat email belum lengkap. Contoh: nama@domain.ac.id |
| Error 422 | NIM harus 8 angka. Kamu memasukkan 6. |
| Terjadi kesalahan | Koneksi terputus saat menyimpan. Draf tersimpan di perangkat ini. |
| Password salah | Kata sandi tidak cocok. Sisa 3 percobaan. |
| Invalid credentials | Email atau kata sandi tidak cocok. |

1. **Jangan menampilkan kode status** ke pengguna.
2. **Sebut apa yang dipertahankan** kalau ada yang hilang.
3. **Jangan menyalahkan pengguna.** "Kolom ini wajib" lebih baik dari "Kamu
   lupa mengisi".
4. **Satu error per kolom**, bukan daftar di atas formulir.

## Konfirmasi tindakan merusak

Tiga bagian: **apa yang akan hilang, apakah bisa dibatalkan, tindakan mana
yang aman.**

```html
<h2>Hapus 3 mata kuliah dari rencana?</h2>
<p>
  Mata kuliah dan catatannya akan hilang. Tindakan ini tidak bisa dibatalkan.
</p>
<button type="button">Batal</button>                <!-- aman, di kiri -->
<button type="button">Hapus 3 mata kuliah</button>  <!-- destruktif, kanan -->
```

- **Tombol destruktif menyebut jumlahnya.** "Hapus 3 mata kuliah" lebih aman
  dari "Hapus".
- **Jangan pakai "Ya"** — pengguna mengklik refleks.
- **Tombol aman mendapat fokus awal.**
- **Kalau bisa dibatalkan, sebut.** "Kamu bisa membatalkan dalam 10 detik"
  mengubah konfirmasi jadi bisa dilewati.

## Nada

Pilih satu nada dan pegang.

| Konteks | Nada |
|---|---|
| Alat kerja | Netral, langsung, tanpa emosi |
| Pemasaran | Percaya diri, konkret, tanpa hiperbola |
| Pendidikan | Jelas, tidak merendahkan |
| Kesehatan / keuangan | Tenang, tanpa menakut-nakuti |

Yang dihindari di semua konteks: emoji di tombol (FT038), tanda seru ganda,
huruf kapital untuk menekankan, dan kata "canggih", "revolusioner", "mulus",
"terintegrasi" tanpa penjelasan apa yang sebenarnya dilakukan (FT037).

## Panjang

| Elemen | Batas |
|---|---|
| Tombol | 1-3 kata |
| Judul halaman | ≤ 60 karakter |
| Subjudul | ≤ 140 karakter |
| Label | ≤ 4 kata |
| Pesan error | ≤ 2 kalimat |
| Tooltip | ≤ 1 kalimat |
| Placeholder | contoh format, bukan instruksi |

Placeholder bukan pengganti label. Kalau label hilang saat pengguna mulai
mengetik, ingatannya harus bekerja — itu beban yang tidak perlu.

## Angka dan satuan

- **Selalu sertakan satuan.** "30" tanpa "detik" tidak berarti apa pun.
- **Pemisah sesuai lokal**: `1.240` (id) vs `1,240` (en).
- **Jangan memalsukan presisi.** "99.9% uptime" tanpa sumber adalah klaim
  palsu (FT036). "0,081 presisi@10 dari 412.000 pengguna" adalah data.
- **Bilangan besar disingkat hanya kalau presisi tidak dibutuhkan**: "1,2 rb"
  di dalam chip sempit, bukan di tabel.

## Istilah

Buat daftar istilah dan patuhi. Satu konsep, satu kata.

```
mata kuliah   (bukan: matkul, course, kelas)
prasyarat     (bukan: prerequisite, syarat)
rencana       (bukan: plan, roadmap)
```

Kalau istilah berubah, ubah di seluruh antarmuka sekaligus — bukan bertahap,
karena campuran istilah lebih membingungkan daripada istilah yang kurang
tepat.

## Daftar periksa

- [ ] Setiap tombol menyebut hasil, bukan proses
- [ ] Tidak ada "Submit", "OK", "Klik di sini", "Learn More"
- [ ] Judul punya satu klaim yang bisa diperiksa
- [ ] Pesan error menyebut cara memperbaiki
- [ ] Konfirmasi destruktif menyebut jumlah dan akibatnya
- [ ] Tidak ada emoji sebagai ikon
- [ ] Tidak ada kata brosur (FT037)
- [ ] Tidak ada angka karangan (FT036)
- [ ] Istilah konsisten di seluruh antarmuka
- [ ] Placeholder berisi contoh format, bukan instruksi
