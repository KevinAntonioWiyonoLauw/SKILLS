# Katalog slop — FT001 sampai FT040

Empat puluh pola yang membuat UI terbaca sebagai hasil mesin. Setiap baris
punya tiga bagian:

- **pola** — yang terlihat di kode atau di layar
- **AI** — kenapa pola itu terbaca sebagai buatan mesin
- **GANTI** — apa yang dilakukan sebagai gantinya

Nomor dipakai di laporan gerbang (`references/gate.md`), jadi temuan bisa
dirujuk dan dibantah.

**Katalog ini bukan larangan selera.** Setiap baris boleh dilanggar kalau
ada alasan yang lebih kuat daripada alasan larangannya. Yang tidak boleh:
melanggar tanpa sadar.

---

## A. Warna

### FT001 — Pelangi dua warna sebagai gradien utama
**pola** `bg-gradient-to-r from-purple-500 to-pink-500` (atau pasangan
hue jauh lainnya) pada tombol, judul, atau kartu.
**AI** Gradien dua hue berlawanan adalah tanda tangan template 2021-2023.
Ia dipakai karena terlihat "modern" tanpa harus memutuskan warna merek.
**GANTI** Satu warna solid, atau gradien tiga stop sehue dengan arah
cahaya yang konsisten (mis. `from-brand-600 via-brand-500 to-brand-400`
pada sudut 160deg).

### FT002 — Tiga aksen atau lebih dalam satu layar
**pola** biru untuk tombol, ungu untuk badge, hijau untuk statistik,
oranye untuk peringatan — semuanya jenuh penuh.
**AI** Model menambahkan warna untuk setiap kategori karena "biar
berbeda", bukan karena ada yang perlu dibedakan.
**GANTI** Satu aksen. Sisanya netral. Warna kedua hanya untuk makna
(status, peringatan), dan hanya kalau status itu benar-benar ada.

### FT003 — Warna mentah tersebar
**pola** `#7c3aed` muncul di 6 berkas berbeda; `bg-[#f9fafb]` di 12 tempat.
**AI** Nilai heksadesimal ditulis langsung di tempat pemakaian karena
model tidak punya memori sistem.
**GANTI** Semua warna lewat token. Lihat `tokens.md`. Pemindai menandai
heksadesimal di luar berkas token sebagai FT003.

### FT004 — Hitam murni dan putih murni
**pola** `text-black` di atas `bg-white`, atau `bg-black` untuk permukaan.
**AI** Kontras maksimum terasa "tegas" padahal hanya melelahkan mata dan
mematikan seluruh hierarki.
**GANTI** Teks utama sekitar 12-16% kecerahan (`#1a1d21`), permukaan
`#ffffff`, latar `#f7f8fa`. Simpan hitam murni untuk kasus yang butuh
kontras ekstrem (teks 11px, ikon garis tipis).

### FT005 — Abu-abu rendah kontras untuk teks isi
**pola** `text-gray-400` atau `#9ca3af` untuk paragraf, label, dan
keterangan.
**AI** Terlihat "halus" di mockup, gagal di layar nyata. Rasio jatuh ke
2.5:1.
**GANTI** Minimal `#5c6470` (≈ 5.2:1 di atas putih) untuk teks sekunder.
Kalau hierarki butuh lebih lembut, turunkan ukuran atau berat, bukan
kontras.

### FT006 — Overlay hitam transparan untuk setiap dialog
**pola** `bg-black/50` + `backdrop-blur-sm` pada semua modal.
**AI** Pola default pustaka contoh, dipakai tanpa memikirkan apakah latar
belakang perlu diredam penuh.
**GANTI** Redam sesuai konteks: `bg-[oklch(0.2_0_0_/_0.32)]` untuk dialog
di atas konten, atau tanpa overlay sama sekali untuk panel samping yang
tidak memblokir.

---

## B. Bayangan, radius, dan kedalaman

### FT007 — `shadow-2xl` pada kartu di atas latar putih
**pola** Bayangan 25px blur, 50px spread, opacity penuh.
**AI** Bayangan besar tanpa arah = objek melayang tanpa sumber cahaya.
Model memakainya karena "biar menonjol".
**GANTI** Dua lapis: ring 1px alpha-8 sebagai batas + bayangan 12px blur
offset 4px opacity ≤ 0.08. Naikkan hanya untuk elemen yang memang
mengambang (dropdown, dialog).

### FT008 — Radius berbeda untuk elemen sejenis
**pola** `rounded-lg` untuk tombol, `rounded-xl` untuk input,
`rounded-2xl` untuk kartu, `rounded-full` untuk badge, tanpa sistem.
**AI** Setiap komponen diputuskan sendiri-sendiri.
**GANTI** Tiga radius saja: `sm` (6px) untuk elemen dalam, `md` (10px)
untuk kontrol, `lg` (14px) untuk permukaan. Radius anak = radius induk
dikurangi padding, supaya sudutnya sejajar.

### FT009 — `rounded-full` pada kotak lebar
**pola** `w-full rounded-full` untuk input, banner, atau kartu.
**AI** Kapsul terlihat ramah di mockup, lalu memotong teks saat label
panjang.
**GANTI** `rounded-full` hanya untuk elemen yang benar-benar setinggi
target sentuh dan berisi satu sampai tiga kata (chip, badge, avatar).

### FT010 — Glow dan neon sebagai satu-satunya aksen
**pola** `shadow-[0_0_40px_rgba(124,58,237,0.5)]` pada tombol.
**AI** Glow adalah cara termurah membuat sesuatu terlihat futuristik.
**GANTI** Kalau butuh penekanan, pakai perbedaan nilai permukaan, bukan
pancaran cahaya. Glow hanya sah untuk indikator status aktif yang
berkedip pelan, dan tetap harus punya alternatif non-warna.

---

## C. Tipografi

### FT011 — Lebih dari dua keluarga font
**pola** Inter untuk isi, Poppins untuk judul, Space Grotesk untuk angka,
JetBrains Mono untuk kode.
**AI** Setiap kebutuhan dijawab dengan font baru, bukan dengan skala.
**GANTI** Dua: satu sans untuk UI, satu mono untuk kode/angka teknis.
Hierarki dibangun dari ukuran, berat, dan spasi huruf — bukan dari
keluarga berbeda.

### FT012 — Judul serba `font-bold uppercase tracking-widest`
**pola** Setiap eyebrow, label, dan judul memakai huruf kapital renggang.
**AI** Pola "kicker" yang dipakai tiga kali di satu halaman kehilangan
fungsinya sebagai pembeda.
**GANTI** Maksimal satu kicker per halaman. Sisanya bedakan dengan ukuran.

### FT013 — `tracking-tight` pada teks isi
**pola** `tracking-tight` di paragraf atau label kecil.
**AI** Rapat huruf dipakai untuk membuat blok terlihat padat.
**GANTI** `tracking-tight` hanya untuk display ≥ 32px. Di bawah itu biarkan
normal; untuk huruf kapital kecil, naikkan ke `tracking-wide`.

### FT014 — `leading-none` pada paragraf
**pola** Teks banyak baris tanpa line-height.
**AI** Model mengejar "kompak" tanpa mengukur.
**GANTI** Isi: 1.5-1.65. Judul besar: 1.05-1.15. Label satu baris: 1.2.

### FT015 — Skala ukuran tanpa lompatan yang berarti
**pola** 14, 15, 16, 17, 18, 20px dalam satu layar.
**AI** Ukuran digeser sedikit-sedikit sampai "terlihat pas", bukan dipilih
dari skala.
**GANTI** Skala dengan rasio jelas. Lihat `type.md`. Enam langkah cukup
untuk seluruh aplikasi.

### FT016 — `text-center` untuk paragraf panjang
**pola** Deskripsi fitur 3 baris rata tengah.
**AI** Rata tengah membuat blok terlihat rapi di mockup sempit.
**GANTI** Rata tengah hanya untuk ≤ 2 baris. Di atas itu rata kiri dengan
measure 60-75 karakter.

---

## D. Spasi dan tata letak

### FT017 — `transition-all`
**pola** `transition-all duration-300`.
**AI** Model tidak tahu properti apa yang berubah, jadi menganimasikan
semuanya — termasuk `width`, `height`, dan `color` yang memicu layout.
**GANTI** Sebut propertinya: `transition-[transform,opacity]` atau
`transition-colors`. Lihat `frontend-motion/references/perf.md`.

### FT018 — Setiap bagian `py-24` dengan `max-w-7xl`
**pola** Lima section berturut-turut dengan padding vertikal identik dan
lebar kontainer identik.
**AI** Ritme seragam terasa "konsisten", sebenarnya monoton: tidak ada
bagian yang terasa lebih penting.
**GANTI** Variasikan menurut kepadatan isi. Bagian dengan satu kalimat
butuh lebih sedikit ruang daripada bagian dengan tabel.

### FT019 — `gap` tidak konsisten dalam satu grid
**pola** `gap-4` di satu baris, `gap-6` di baris berikutnya, `gap-3` di
kartu dalamnya.
**AI** Setiap baris diputuskan ulang.
**GANTI** Satu skala spasi (`4, 8, 12, 16, 24, 32, 48, 64`). Jarak antar
grup > jarak dalam grup, selalu.

### FT020 — `h-screen` untuk tinggi penuh
**pola** `h-screen` pada hero atau panel samping.
**AI** Di peramban seluler `100vh` lebih tinggi dari viewport terlihat,
sehingga isi terpotong.
**GANTI** `min-h-dvh` (atau `100dvh`). Untuk panel yang harus pas:
`h-dvh` + `overflow-auto` di dalamnya.

### FT021 — Posisi absolut sebagai perancah
**pola** Sepuluh `absolute top-… left-…` untuk menyusun elemen yang
sebenarnya berurutan.
**AI** Model menempatkan elemen secara visual, bukan secara struktural.
Hasilnya pecah saat teks bertambah panjang atau bahasa berganti.
**GANTI** Alur normal dulu (flex/grid). Absolut hanya untuk lapisan yang
memang lepas dari alur: tooltip, badge penanda, elemen dekoratif.

### FT022 — `z-[9999]`
**pola** Angka z-index besar dan acak.
**AI** Setiap konflik diselesaikan dengan menaikkan angka.
**GANTI** Skala bernama: `base 0, raised 10, sticky 20, overlay 30,
modal 40, toast 50`. Tidak ada angka lain.

---

## E. State dan interaksi

### FT023 — `hover:` tanpa `focus-visible:`
**pola** `hover:bg-gray-100` pada tombol, tanpa padanan fokus.
**AI** Model memikirkan tetikus, bukan papan ketik.
**GANTI** Setiap `hover:` punya `focus-visible:` dengan perubahan yang
sama atau lebih jelas. Lihat `states.md`.

### FT024 — `outline-none` tanpa pengganti
**pola** `outline-none` atau `focus:outline-none` untuk "membersihkan"
tampilan.
**AI** Cincin fokus dianggap mengganggu estetika.
**GANTI** `focus-visible:outline-none` **plus** `focus-visible:ring-2
ring-offset-2`. Cincin fokus tidak boleh hilang, hanya boleh diganti.

### FT025 — Hanya `hover:scale-105` sebagai umpan balik
**pola** Setiap kartu dan tombol membesar 5% saat disentuh tetikus.
**AI** Satu-satunya gerak yang dikenal model.
**GANTI** Pilih umpan balik yang sesuai medium: perubahan permukaan untuk
tombol, elevasi untuk kartu yang bisa diklik, geser 1-2px untuk baris
tabel. Skala hanya untuk elemen yang memang bisa "diambil".

### FT026 — Tidak ada state `disabled`, `loading`, `empty`, `error`
**pola** Komponen hanya punya tampilan normal dan hover.
**AI** Model berhenti di jalur bahagia.
**GANTI** Tujuh state wajib. Lihat `states.md`. Form tanpa state error
belum selesai, sebagus apa pun tampilan normalnya.

### FT027 — `animate-pulse` untuk semua pemuatan
**pola** Tiga blok berdenyut sebagai skeleton, di setiap halaman.
**AI** Skeleton berdenyut adalah pola pustaka contoh, dipakai tanpa
memikirkan apakah datanya benar-benar lambat.
**GANTI** Kalau data < 300ms, jangan tampilkan apa pun. Kalau lebih,
tampilkan kerangka dengan bentuk yang sama seperti isi akhirnya, tanpa
denyut. Denyut hanya kalau durasi tak terduga.

### FT028 — `cursor-pointer` pada elemen non-interaktif
**pola** `cursor-pointer` pada `div` dekoratif.
**AI** Kursor ditambahkan supaya "terasa bisa diklik", padahal tidak.
**GANTI** Kursor hanya untuk elemen yang benar-benar bisa diaktifkan.
Kalau `div` harus bisa diklik, jadikan `button` — bukan `div` dengan
`cursor-pointer`.

---

## F. Aksesibilitas

### FT029 — `<img>` tanpa `alt`
**pola** `<img src="hero.png" />`.
**AI** Atribut dilewatkan karena tidak terlihat di layar.
**GANTI** `alt` deskriptif untuk gambar bermakna, `alt=""` untuk dekoratif.
Keduanya wajib; tidak ada `alt` yang boleh hilang.

### FT030 — `<button>` tanpa `type`
**pola** `<button onClick={...}>` di dalam `<form>`.
**AI** Default `type="submit"` lalu mengirim form tanpa sengaja.
**GANTI** Selalu `type="button"` kecuali memang tombol kirim.

### FT031 — `onClick` pada `div` tanpa peran dan tabIndex
**pola** `<div onClick={...}>`.
**AI** Cepat, dan tidak terlihat salah di layar.
**GANTI** `button` kalau bisa diklik, `a` kalau berpindah. Kalau terpaksa
`div`: `role="button" tabIndex={0}` + penangan `Enter` dan `Space`.

### FT032 — Tombol ikon tanpa nama
**pola** `<button><TrashIcon /></button>`.
**AI** Ikon dianggap sudah jelas, padahal pembaca layar hanya bilang
"tombol".
**GANTI** `aria-label="Hapus"`. Kalau ada teks yang terlihat, jangan
tambahkan `aria-label` — biarkan teksnya yang jadi nama.

### FT033 — Warna sebagai satu-satunya pembeda status
**pola** Titik hijau = aktif, merah = gagal, tanpa teks atau ikon.
**AI** Model menganggap warna cukup.
**GANTI** Selalu pasangkan dengan bentuk atau kata. Buta warna merah-hijau
mencakup sekitar 8% pria.

### FT034 — Tidak ada `prefers-reduced-motion`
**pola** Animasi tanpa cabang pengurangan gerak.
**AI** Gerak dianggap hiasan yang tidak berakibat.
**GANTI** Bungkus dengan `useReducedMotion()` (Motion) atau media query CSS.
Lihat `frontend-motion/references/perf.md`.

### FT035 — `aria-label` menimpa teks yang sudah terlihat
**pola** `<button aria-label="Kirim formulir">Kirim</button>`.
**AI** Nama aksesibel ditambahkan "supaya aman", lalu berbeda dari teks
yang terlihat — perintah suara jadi tidak berfungsi.
**GANTI** Kalau ada teks terlihat, jangan pakai `aria-label`. Pakai
`aria-describedby` untuk konteks tambahan.

---

## G. Isi dan microcopy

### FT036 — Placeholder palsu
**pola** "Lorem ipsum", "Coming soon", "Your text here", "Judul di sini",
"0.0001ms latency", "99.9% uptime", "10x faster".
**AI** Model mengisi ruang dengan angka dan kata yang terdengar meyakinkan.
**GANTI** Isi dengan data nyata, atau tandai eksplisit `TODO(data)`. Angka
karangan di halaman yang dipublikasikan adalah klaim palsu, bukan
placeholder.

### FT037 — Kata kerja brosur
**pola** "Unlock", "Elevate", "Supercharge", "Seamlessly", "Revolutionize",
"Game-changing", "Cutting-edge", "Next-gen", "Empower".
**AI** Distribusi kata pemasaran lebih sering muncul daripada kata kerja
konkret.
**GANTI** Sebut apa yang dilakukan, untuk siapa, dalam berapa lama.
"Kirim laporan bulanan dalam 30 detik" mengalahkan "Supercharge your
workflow".

### FT038 — Emoji sebagai ikon antarmuka
**pola** `✨`, `🚀`, `⚡`, `🔥` di judul, tombol, atau badge.
**AI** Emoji mengisi kebutuhan ikon tanpa memilih ikon.
**GANTI** Ikon garis satu keluarga (Lucide, Remix, Phosphor) dengan ukuran
dan ketebalan seragam. Emoji hanya untuk isi yang ditulis pengguna.

### FT039 — Judul tiga bagian dengan titik
**pola** "Cepat. Rapi. Terukur." sebagai headline.
**AI** Ritme tiga kata pendek adalah pola judul yang paling sering
dihasilkan model.
**GANTI** Satu klaim yang bisa diperiksa. Kalau butuh tiga, jadikan tiga
kalimat di badan, bukan satu judul.

### FT040 — Badge "beta" dan stiker versi
**pola** Pil kecil "NEXT-GEN AI 2.0 beta" di atas headline.
**AI** Badge versi menambahkan kesan produk tanpa menambah informasi.
**GANTI** Hapus, atau ganti dengan satu fakta yang bisa diperiksa: jumlah
pengguna, tanggal rilis, cakupan data.

---

## Cara memakai katalog ini

1. Jalankan pemindai: `python scripts/slop_scan.py <folder>`.
2. Baca temuan bernomor. Untuk setiap nomor, buka barisnya di sini.
3. Putuskan: **perbaiki** atau **pertahankan dengan alasan**.
4. Tulis keputusan itu di laporan gerbang (`gate.md`).

Temuan yang dipertahankan dengan alasan yang baik bukan pelanggaran. Temuan
yang diperbaiki tanpa memahami alasannya akan muncul lagi di komponen
berikutnya.
