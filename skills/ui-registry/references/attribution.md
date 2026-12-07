# Atribusi — kewajiban MIT yang sering dilupakan

MIT mengizinkan memakai, mengubah, dan mendistribusikan kode. Syaratnya
satu: **pemberitahuan hak cipta dan izin harus disertakan.**

Menyalin komponen tanpa mencatat asalnya bukan pelanggaran yang akan
dituntut — tapi itu kelalaian yang membuat kode tidak bisa dilacak saat ada
masalah, dan membuat proyek tidak bisa diaudit.

## Yang wajib dilakukan

| Tindakan | Kewajiban |
|---|---|
| Memakai paket npm | Tidak perlu (lisensi ada di `node_modules`) |
| Menyalin berkas komponen ke repo | **Ya** — catat di `THIRD_PARTY_NOTICES.md` |
| Mengubah komponen hasil salin | **Ya** + sebutkan perubahannya |
| Memakai registry lewat CLI | **Ya** — berkas hasilnya masuk repo |
| Memakai sebagai dependensi saja | Tidak perlu |

## `THIRD_PARTY_NOTICES.md`

Satu berkas di akar repo. Format:

```markdown
# Third-party notices

Proyek ini memuat kode pihak ketiga berikut. Setiap bagian menyebutkan
sumber, lisensi, dan perubahan yang dilakukan.

---

## AlignUI

- Sumber: https://github.com/alignui/alignui
- Versi diambil: CLI 0.0.19 (tema orange/gray)
- Lisensi: MIT
- Berkas: `src/ui/button.tsx`, `src/ui/badge.tsx`, `src/ui/accordion.tsx`,
  `src/alignui.css`
- Perubahan: token warna diganti ke palet merek; radius diseragamkan;
  komponen tambahan mengikuti konvensi varian yang sama.

## Liquid Glass UI

- Sumber: https://github.com/bilalgursen/liquid-glass
- Versi diambil: v3.1
- Lisensi: MIT
- Berkas: `components/liquid-glass/*`
- Perubahan: tidak ada. Berkas dipakai verbatim lewat shadcn CLI.

## ObsidianUI

- Sumber: https://github.com/Atharvsinh-codez/ObsidianUI
- Lisensi: MIT
- Berkas: `components/blocks/pricing.tsx`
- Perubahan: warna dan copy disesuaikan lewat props; berkas tidak disunting.

---

## Teks lisensi MIT

Copyright (c) <tahun> <pemegang hak cipta asli>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## Header di berkas

Selain `THIRD_PARTY_NOTICES.md`, berkas hasil salin membawa penanda di
**baris pertama**:

```tsx
// Adapted from AlignUI Button v1.2. MIT. See THIRD_PARTY_NOTICES.md.
```

```tsx
// Liquid Glass UI v3.1. MIT. Verbatim, do not edit.
// https://github.com/bilalgursen/liquid-glass
```

Kenapa di berkas, bukan hanya di commit: commit hilang saat repo berpindah
tangan atau di-squash. Header berkas tidak.

## Kalau komponen diubah

Sebutkan perubahannya. Bukan untuk kepatuhan hukum, tapi untuk kejujuran
teknis: orang berikutnya perlu tahu bahwa kode ini bukan versi asli, sehingga
tidak bisa membandingkan bug dengan upstream.

```tsx
// Adapted from AlignUI Button v1.2. MIT. See THIRD_PARTY_NOTICES.md.
// Changes: brand palette, radius unified to 10px, size scale reduced to 3.
```

## Yang tidak boleh

| Jangan | Kenapa |
|---|---|
| Menghapus header lisensi | Melanggar MIT |
| Mengganti nama penulis asli | Melanggar MIT |
| Mengklaim sebagai tulisan sendiri | Bukan pelanggaran hukum, tapi merusak kepercayaan |
| Menyalin lalu "menulis ulang" untuk menghindari atribusi | Derivatif tetap derivatif |
| Menyebut "inspirasi" padahal salin | Menyesatkan |

## Lisensi proyek sendiri

`LICENSE` di akar repo menyatakan lisensi proyekmu. MIT adalah pilihan umum
dan cocok dengan semua registry di atas.

```
MIT License

Copyright (c) <tahun> <namamu>

[teks MIT lengkap]
```

Kalau proyek mencampur MIT dan GPL, sebutkan di `THIRD_PARTY_NOTICES.md` —
MIT tidak bisa "menyerap" GPL.

## Daftar periksa

- [ ] `THIRD_PARTY_NOTICES.md` ada di akar repo
- [ ] Setiap pustaka yang **disalin** tercatat (bukan hanya yang di-`npm install`)
- [ ] Versi dicatat
- [ ] Perubahan dicatat kalau ada
- [ ] Teks MIT lengkap disertakan
- [ ] Header di baris pertama setiap berkas hasil salin
- [ ] `LICENSE` proyek sendiri ada
- [ ] Nama penulis asli tidak dihapus
