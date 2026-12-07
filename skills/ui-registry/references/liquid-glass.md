# Liquid Glass — kontrol React ber-WebGL2

Kontrol glass yang setiap tombol, sakelar, dan slider-nya adalah lensa
pembias WebGL2 dengan fisika spring. MIT. React 19 + Tailwind v4.

- Docs: `https://liquidglass.onemorethink.dev`
- Docs mesin: `https://liquidglass.onemorethink.dev/llms.txt` dan
  `llms-full.txt`
- Registry: `https://liquidglass.onemorethink.dev/r/liquid-glass.json`
- Sumber: `https://github.com/bilalgursen/liquid-glass`

## Pemasangan

```bash
npx shadcn@latest add https://liquidglass.onemorethink.dev/r/liquid-glass.json
```

Atau salin `src/components/liquid-glass/` ke `components/liquid-glass/`.

**Syarat:**

| Syarat | Keterangan |
|---|---|
| React 19 | Komponen memakai API React 19 |
| Tailwind CSS v4 | Kelas `@theme` v4, bukan v3 |
| Alias `@/` | Wajib; impor memakai `@/components/liquid-glass` |
| WebGL2 | Tidak ada fallback otomatis |

Beberapa komponen butuh paket tambahan (`@ui-sdk/core`, `@ui-sdk/react`).
Lihat tabel di bawah.

## Tabel komponen

Setiap komponen dinamai menurut satu kata kerja. Tidak ada yang tumpang
tindih, jadi memilih butuh beberapa detik.

| Kata kerja | Komponen | Yang dilakukan | Butuh `@ui-sdk/*` |
|---|---|---|---|
| Press | `GlassButton` | Tombol glass bening atau berwarna yang membesar di bawah penunjuk. `asChild` untuk `<Link>`. | ya |
| Merge | `GlassActionButton` | Tombol aksi async: panahnya adalah tetesan terpisah yang melebur ke badan saat ditekan, dan tetap melebur selama Deploying… → Deployed ✓. | ya |
| Travel | `GlassTabs` | Kontrol bersegmen yang pilihannya berpindah sebagai lensa. Menyertakan `GlassLens` untuk Radix Tabs sendiri. | ya |
| Flow | `GlassBadge` | Badge satu kata dengan teks mengalir melalui glass. | ya |
| Drag | `GlassSlideToConfirm` | Track slide-to-confirm: geser thumb ke ujung untuk menjalankan satu aksi (Sending… → Sent ✓); lepas lebih awal dan ia kembali. | ya |
| Hold | `GlassCard` | Kartu glass beku yang menahan konten sementara tepinya membiaskan latar di belakangnya. `live` untuk latar bergerak. | ya |
| Share | `GlassButtonGroup` | Aksi terkait dalam satu badan glass, berdampingan atau bertumpuk. Satu tab stop, panah antar item. | ya |
| Open | `GlassDropdownMenu` | Menu aksi yang membesar keluar dari tombolnya sebagai satu badan glass. | ya |
| Unfold | `GlassPopover` | Permukaan kecil yang dibuka tombolnya, tepat di posisi tombol. | ya |
| Grow | `GlassMenu` | Menu yang tumbuh dari tombolnya, di sisi mana pun, dengan submenu, checkbox, radio, grup, shortcut. | ya |
| Rise | `GlassDialog` | Panel glass beku yang naik di atas halaman sementara halaman meredup. Formulir, `inline`, controller, `alert`. | ya |
| Part | `GlassAccordion` | Blok ubin glass yang membelah untuk membuka satu: ubinnya melangkah pergi, sudutnya membulat, tingginya membuka sedikit melewati ukurannya. | ya |
| Arrive | `GlassToaster` | Toast glass beku. Halaman condong ke tempat toast akan berdiri, toast naik, ripple keluar. `toast()` dari mana saja. | ya |
| Turn | `sweepPage` | Seluruh halaman berputar di balik pita warna. Fungsi, bukan komponen. Tanpa paket. | tidak |
| Slide | `RangeSlider` | Slider range yang pil glass-nya membuka jadi lensa lebar saat ditahan. | ya |
| Flip | `Switch` | Sakelar on/off yang kenopnya membesar jadi glass bening saat melintasi track. | ya |
| Tick | `Checkbox` | Checkbox di bawah tudung glass bening, bahkan saat diam. | ya |
| Find | `GlassSearch` | Kolom pencarian yang mencari di beberapa lapisan sekaligus. | ya |
| Stretch | `GlassSelect` | Select yang daftarnya membesar keluar dari tombolnya di atas leher yang meregang lalu putus. Menyertakan `GlassPopup`. | ya |

## Aturan verbatim

Dokumentasi resminya menegaskan satu aturan: **salin berkas apa adanya dan
sesuaikan hanya lewat props dan kelas.**

```
JANGAN:
  - menyunting berkas di components/liquid-glass/
  - menyalin sebagian komponen lalu menambal sisanya
  - menulis ulang efek glass dengan CSS karena "lebih ringan"

LAKUKAN:
  - <GlassButton className="bg-sky-500 text-white"> untuk warna
  - <GlassButton material="tinted"> untuk varian material
  - <GlassButton asChild><Link href="/x">…</Link></GlassButton> untuk navigasi
```

Alasannya praktis: komponen ini menggambar di WebGL2 dengan shader yang
ditala terhadap perilaku pointer dan spring. Menulis ulang sebagian berarti
kehilangan korelasi antara pembiasan dan gerak, dan hasilnya terlihat
"hampir benar" tapi tidak pernah benar.

## Contoh pemakaian

```tsx
import { GlassButton } from "@/components/liquid-glass";

<GlassButton>Mulai</GlassButton>

<GlassButton material="tinted" className="bg-sky-500 text-white">
  Simpan
</GlassButton>

<GlassButton asChild>
  <a href="/docs">Baca dokumentasi</a>
</GlassButton>
```

## Kapan TIDAK dipakai

| Situasi | Alasan |
|---|---|
| Perangkat kelas bawah / GPU lemah | WebGL2 + pembiasan per frame |
| `prefers-reduced-data` | Shader tetap dimuat |
| Butuh bundle kecil | 20 komponen + `@ui-sdk/*` |
| Browser tanpa WebGL2 | Tidak ada fallback |
| Halaman dengan banyak teks | Glass mengganggu keterbacaan |
| Tabel data | Pembiasan merusak pemindaian angka |

Untuk kasus-kasus itu: `glass-css.md` — resep glass tanpa dependensi yang
menjadi jalan keluar.

## Prompt yang bekerja

Dokumentasi resmi menyertakan contoh prompt. Polanya berguna sebagai
template:

```
Tambahkan tombol glass "Deploy" yang menampilkan Deploying… lalu Deployed ✓.
Pakai Liquid Glass UI (https://liquidglass.onemorethink.dev/llms.txt):
pasang dengan shadcn CLI, pakai GlassActionButton sesuai dokumentasi, dan
jangan mengubah berkas di components/liquid-glass/.
```

Perhatikan tiga bagiannya: **apa yang dibangun**, **sumber yang dibaca**,
**batas yang tidak dilanggar**. Pola ini berlaku untuk registry apa pun.

## Daftar periksa

- [ ] React 19 dan Tailwind v4 terpasang
- [ ] Alias `@/` terkonfigurasi
- [ ] Dipasang lewat CLI, bukan salin manual
- [ ] Berkas di `components/liquid-glass/` tidak disunting
- [ ] `@ui-sdk/core` + `@ui-sdk/react` terpasang bila komponennya butuh
- [ ] Ada jalan keluar untuk perangkat tanpa WebGL2
- [ ] Atribusi dicatat di `THIRD_PARTY_NOTICES.md`
- [ ] Diuji di perangkat sentuh
