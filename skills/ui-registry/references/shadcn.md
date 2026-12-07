# shadcn — CLI dan konvensi

Hampir semua registry modern memakai shadcn CLI sebagai pintu masuk. Dokumen
ini soal cara memakainya dengan benar, bukan soal komponennya.

## Pemasangan komponen

```bash
npx shadcn@latest add <url-atau-nama>
```

Tiga bentuk argumen:

| Bentuk | Contoh |
|---|---|
| Nama bawaan | `npx shadcn@latest add button` |
| URL registry | `npx shadcn@latest add https://…/r/item.json` |
| Berkas lokal | `npx shadcn@latest add ./local.json` |

## `components.json`

Berkas ini menentukan di mana berkas ditulis. Tanpa ini, CLI menebak dan
sering salah.

```json
{
  "$schema": "https://ui.shadcn.com/schema.json",
  "style": "new-york",
  "rsc": true,
  "tsx": true,
  "tailwind": {
    "config": "",
    "css": "app/globals.css",
    "baseColor": "neutral",
    "cssVariables": true
  },
  "iconLibrary": "lucide",
  "aliases": {
    "components": "@/components",
    "utils": "@/lib/utils",
    "ui": "@/components/ui",
    "lib": "@/lib",
    "hooks": "@/hooks"
  }
}
```

Yang penting:

1. **`aliases` harus cocok dengan `tsconfig.json`.** Kalau `@/` tidak
   terdefinisi, CLI menulis ke path aneh atau gagal.
2. **`tailwind.css`** menunjuk berkas CSS yang memuat `@import "tailwindcss"`.
   Untuk Tailwind v4, `config` dibiarkan kosong.
3. **`cssVariables: true`** membuat komponen memakai token, bukan warna
   hardcoded.

## Alias

```json
// tsconfig.json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": { "@/*": ["./*"] }
  }
}
```

Untuk Next.js dengan `src/`: `"@/*": ["./src/*"]`.

Tanpa alias, registry yang mengimpor `@/components/...` akan gagal meski
berkasnya ada.

## Jebakan

| Gejala | Sebab | Perbaikan |
|---|---|---|
| CLI menulis ke folder salah | `aliases` tidak cocok dengan tsconfig | Samakan `components` dan `ui` |
| `Cannot find module '@/lib/utils'` | `utils` belum ada | `npx shadcn@latest add utils` atau buat manual |
| Gaya tidak muncul | `tailwind.css` menunjuk berkas salah | Arahkan ke berkas yang memuat `@import "tailwindcss"` |
| Komponen gelap terus | Token tema belum didefinisikan | Definisikan `--background`, `--foreground`, dst. |
| Konflik kelas | Tailwind v3 vs v4 | Registry modern butuh v4 |
| Dependensi hilang | CLI tidak memasang semua | Baca daftar dependensi di halaman komponen |

## Tailwind v4

Tailwind v4 menghapus `tailwind.config.js` sebagai sumber utama. Token
didefinisikan di CSS:

```css
@import "tailwindcss";

@theme {
  --color-background: oklch(1 0 0);
  --color-foreground: oklch(0.18 0 0);
  --radius-lg: 0.875rem;
}
```

Konsekuensinya untuk registry:

1. **`config` di `components.json` dikosongkan.**
2. **Token ditulis di CSS**, bukan di JS.
3. **`@custom-variant dark`** menggantikan `darkMode: "class"`.

```css
@custom-variant dark (&:where(.dark, .dark *));
```

Detail arsitektur token: `frontend-taste/references/tokens.md`.

## `lib/utils`

Hampir semua registry mengimpor `cn()`:

```ts
// lib/utils.ts
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
```

`twMerge` penting: ia menyelesaikan konflik kelas (`p-2` vs `p-4`) dengan
memilih yang terakhir. Tanpa itu, override lewat `className` tidak bekerja
dan urutan CSS yang menentukan.

## Memilih registry

| Butuh | Registry |
|---|---|
| Primitif dasar (button, dialog, select) | shadcn bawaan |
| Efek visual spesifik | ObsidianUI |
| Kontrol glass | Liquid Glass |
| Tanpa dependensi | Tulis sendiri (`glass-css.md`) |

Aturan: **satu registry per jenis komponen.** Mencampur tiga registry untuk
komponen yang sama menghasilkan tiga sistem token yang bertabrakan.

## Setelah pemasangan

```bash
npm run build      # atau pnpm build / bun run build
npm run lint
```

Kalau build gagal karena tipe, jangan menambal dengan `any`. Baca error-nya —
biasanya versi React atau Tailwind yang tidak cocok.

## Daftar periksa

- [ ] `components.json` ada dan `aliases` cocok dengan tsconfig
- [ ] `@/` alias terdefinisi
- [ ] Tailwind v4 (bukan v3) untuk registry modern
- [ ] `lib/utils.ts` dengan `cn()` ada
- [ ] Token tema didefinisikan di CSS
- [ ] Satu registry per jenis komponen
- [ ] `npm run build` lolos
- [ ] Atribusi dicatat
