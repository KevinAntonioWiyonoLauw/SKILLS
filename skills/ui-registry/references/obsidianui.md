# ObsidianUI — komponen, blok, dan templat landing

Library komponen React + Tailwind CSS dengan komponen interaktif, blok, dan
templat landing page. MIT. Next.js 16 + React 19 + Tailwind v4 + Motion.

- Situs: `https://www.obsidianui.dev`
- Docs mesin: `https://www.obsidianui.dev/llms.txt`
- Registry publik: `https://www.obsidianui.dev/r/registry.json`
- Sumber: `https://github.com/Atharvsinh-codez/ObsidianUI`

## Pemasangan

Satu komponen:

```bash
npx shadcn@latest add "https://www.obsidianui.dev/r/hover-img.json"
```

Contoh lain:

```bash
npx shadcn@latest add "https://www.obsidianui.dev/r/v-prism.json"
```

Setiap halaman komponen menyertakan pratinjau, langkah pemasangan, dan
berkas sumber. Dependensi yang tercantum harus dipasang bila menyalin manual.

## Tiga tingkat isi

| Tingkat | Isi | Kapan dipakai |
|---|---|---|
| **Komponen** | Efek dan kontrol interaktif tunggal | Butuh satu efek spesifik |
| **Blok** | Gabungan komponen jadi satu bagian halaman | Butuh bagian jadi: pricing, hero, testimonial |
| **Templat** | Halaman landing penuh | Butuh titik awal keseluruhan |

Registry memasang **berkas yang bisa diedit**, termasuk gaya dan helper lokal
yang dibutuhkan komponen. Jadi setelah dipasang, kode itu milikmu — tapi
aturan verbatim di `liquid-glass.md` tetap berlaku selama kamu ingin
pembaruan bisa diambil.

## Akses mesin

| Jalur | Isi |
|---|---|
| `llms.txt` | indeks dokumen untuk agen |
| Markdown docs | satu halaman per komponen |
| `r/registry.json` | daftar seluruh item registry |
| MCP lokal | server stdio untuk pencarian komponen |

MCP lokal dijalankan dari salinan repo:

```bash
git clone https://github.com/Atharvsinh-codez/ObsidianUI.git
cd ObsidianUI
npm ci
npm run mcp
```

MCP berguna kalau kamu bekerja offline atau butuh metadata yang tidak
tercantum di `llms.txt`.

## Menjalankan lokal

```bash
git clone https://github.com/Atharvsinh-codez/ObsidianUI.git
cd ObsidianUI
npm ci
npm run dev
```

| Folder | Isi |
|---|---|
| `src/components/ui` | primitif |
| `src/components/block` | blok dan efek |
| `src/content` | dokumentasi |

Setelah mengubah komponen, bangun ulang registry:

```bash
npm run registry:build
npm run agent:build   # llms.txt + Markdown + peta rute agen
```

## Konvensi repo yang bisa ditiru

Repo ini punya `AGENTS.md` dan `ACEBUILDER.md` yang menetapkan: di mana
primitif, blok, docs, dan tes diletakkan; larangan menyunting berkas hasil
generate; dan perintah yang harus dijalankan sebelum pekerjaan dianggap
selesai.

Pola itu bisa dipakai di proyek sendiri:

```
AGENTS.md          aturan sesi: struktur, larangan, perintah verifikasi
DESIGN.md          arah visual: token, tipografi, gerak
```

Tanpa keduanya, setiap sesi agen memulai dari nol dan hasilnya berbeda-beda.

## Kapan dipakai

| Butuh | Pakai ObsidianUI |
|---|---|
| Efek visual spesifik (prism, parallax slider, status bar) | ya |
| Blok landing (hero, pricing, testimonial) | ya |
| Templat landing utuh sebagai titik awal | ya |
| Primitif dasar (button, input) | tidak — shadcn langsung lebih kecil |
| Arah visual unik | tidak — templat membawa arah sendiri |

**Peringatan penting:** templat landing membawa **arah visual orang lain**.
Memakainya sebagai titik awal sah. Memakainya sebagai hasil akhir berarti
situsmu terlihat seperti sepuluh situs lain yang memakai templat sama. Kalau
tujuannya "tidak terlihat template", templat adalah awal yang salah.

## Daftar periksa

- [ ] Registry URL dibaca dari `llms.txt`, bukan ditebak
- [ ] Dependensi yang tercantum ikut dipasang
- [ ] Berkas hasil registry tidak disunting selama ingin bisa diperbarui
- [ ] Templat dipakai sebagai titik awal, bukan hasil akhir
- [ ] Arah visual tetap dari `frontend-taste/references/direction.md`
- [ ] Atribusi dicatat di `THIRD_PARTY_NOTICES.md`
- [ ] `npm run build` lolos setelah pemasangan
