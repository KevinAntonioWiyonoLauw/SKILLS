# Resep — gerak yang siap dipakai

Setiap resep punya: kapan dipakai, kode, dan satu jebakan yang paling sering
terjadi. Semua memakai `spring` dari `springs.md` dan `useReducedMotion`.

## 1. Masuk dan keluar

**Kapan:** elemen yang muncul dan hilang dari alur (toast, dropdown, panel).

```tsx
import { AnimatePresence, m, useReducedMotion } from "motion/react";
import { spring } from "../motion/presets";

export function Dropdown({ open, children }: Props) {
  const reduce = useReducedMotion();
  return (
    <AnimatePresence initial={false}>
      {open && (
        <m.div
          initial={{ opacity: 0, y: reduce ? 0 : -6, scale: reduce ? 1 : 0.98 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: reduce ? 0 : -4, scale: reduce ? 1 : 0.99 }}
          transition={spring.base}
        >
          {children}
        </m.div>
      )}
    </AnimatePresence>
  );
}
```

**Jebakan:** `AnimatePresence` butuh `key` pada anak langsungnya. Kalau anak
berupa komponen yang mengembalikan fragment, exit tidak jalan. Bungkus dalam
satu elemen ber-`key`.

**Jebakan kedua:** `initial={false}` penting di dalam `AnimatePresence` untuk
list — tanpa itu, semua item menganimasikan masuk saat mount pertama.

## 2. Stagger untuk daftar

**Kapan:** daftar 3-12 item yang masuk bersamaan.

```tsx
const container = {
  hidden: {},
  show: { transition: { staggerChildren: 0.04, delayChildren: 0.02 } },
};

const item = {
  hidden: { opacity: 0, y: reduce ? 0 : 6 },
  show: { opacity: 1, y: 0, transition: spring.base },
};

<m.ul variants={container} initial="hidden" animate="show">
  {rows.map((r) => (
    <m.li key={r.id} variants={item}>{r.label}</m.li>
  ))}
</m.ul>
```

**Aturan stagger:**

| Jumlah item | `staggerChildren` |
|---|---|
| 2-4 | 0.06-0.08 |
| 5-12 | 0.03-0.05 |
| > 12 | jangan stagger; animasikan wadahnya saja |

**Jebakan:** stagger 12+ item berarti item terakhir menunggu > 1 detik.
Itu bukan animasi, itu halaman yang lambat.

## 3. Perpindahan layout (FLIP)

**Kapan:** elemen berpindah posisi dalam daftar, atau ukuran wadah berubah
karena isinya berubah.

```tsx
<m.li layout transition={spring.base} />
```

Untuk daftar yang bisa diurutkan:

```tsx
<m.ul>
  <AnimatePresence initial={false}>
    {items.map((i) => (
      <m.li key={i.id} layout exit={{ opacity: 0 }} transition={spring.base} />
    ))}
  </AnimatePresence>
</m.ul>
```

**Jebakan:** `layout` mengukur ulang setiap frame. Untuk daftar > 30 item,
matikan: `<m.li layout={items.length < 30}>`.

**Jebakan kedua:** `layout` pada elemen dengan `border-radius` membuat sudut
terdistorsi selama animasi. Tambahkan `style={{ borderRadius: 10 }}` supaya
Motion mengoreksinya.

## 4. Shared element (satu elemen, dua tempat)

**Kapan:** gambar kecil di daftar membesar jadi gambar penuh di halaman
detail.

```tsx
// daftar
<m.img layoutId={`thumb-${id}`} src={src} className="h-16 w-16 rounded-md" />

// detail (dirender setelah navigasi)
<m.img layoutId={`thumb-${id}`} src={src} className="h-64 w-full rounded-lg" />
```

Butuh `<AnimatePresence>` di antara keduanya, dan kedua elemen harus ada di
pohon React pada saat yang sama (satu keluar, satu masuk).

**Jebakan:** `layoutId` yang sama di dua elemen yang terlihat bersamaan
membuat Motion menebak — hasilnya melompat. Pastikan hanya satu yang ada.

## 5. Umpan balik tekan

**Kapan:** setiap tombol yang terasa "hidup".

```tsx
<m.button
  type="button"
  whileTap={{ scale: reduce ? 1 : 0.97 }}
  transition={spring.snappy}
>
  Simpan
</m.button>
```

**Jebakan:** `whileTap` pada elemen yang memicu navigasi sering tidak
sempat terlihat. Untuk tombol navigasi, pakai perubahan opacity di `:active`
CSS — lebih murah dan pasti terlihat.

**Jebakan kedua:** `scale` mengubah area klik. Untuk tombol kecil, turunkan
sedikit saja (0.97) atau ganti dengan perubahan `backgroundColor`.

## 6. Umpan balik hover yang tidak menggeser

**Kapan:** kartu, baris tabel, tautan.

```tsx
<m.div
  whileHover={reduce ? undefined : { y: -2 }}
  transition={spring.snappy}
  className="rounded-lg"
/>
```

Yang berubah saat hover: `y` (naik 2px), `scale` (maks 1.02), atau
`backgroundColor`. **Bukan** `width`, `height`, `padding`, atau `margin`.

**Jebakan:** `whileHover` pada elemen yang juga punya `layout` menyebabkan
konflik pengukuran. Pilih satu.

## 7. Transisi halaman

**Kapan:** perpindahan antar rute.

```tsx
// _layout.tsx
<AnimatePresence mode="wait" initial={false}>
  <m.div
    key={pathname}
    initial={{ opacity: 0, y: reduce ? 0 : 6 }}
    animate={{ opacity: 1, y: 0 }}
    exit={{ opacity: 0, y: reduce ? 0 : -4 }}
    transition={spring.soft}
  >
    <Outlet />
  </m.div>
</AnimatePresence>
```

**Aturan:**

- `mode="wait"` — halaman lama keluar dulu, baru yang baru masuk. Total
  waktu jadi dua kali; jaga masing-masing ≤ 200ms.
- `mode="popLayout"` untuk halaman yang harus bertumpuk.
- Jangan memindahkan `scroll` saat transisi. Gulir ke atas **setelah** masuk.

**Jebakan:** `key` harus benar-benar berubah. Kalau memakai path yang sama
untuk dua halaman berbeda (mis. `/post/[id]`), transisi tidak jalan.

## 8. Dialog

**Kapan:** modal yang muncul di atas konten.

```tsx
<AnimatePresence>
  {open && (
    <>
      <m.div
        className="fixed inset-0 z-40 bg-black/30"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        transition={{ duration: 0.2 }}
      />
      <m.div
        role="dialog"
        aria-modal="true"
        className="fixed left-1/2 top-1/2 z-50 w-[min(32rem,90vw)] -translate-x-1/2 -translate-y-1/2"
        initial={{ opacity: 0, scale: reduce ? 1 : 0.96, y: reduce ? 0 : 8 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: reduce ? 1 : 0.98 }}
        transition={spring.soft}
      >
        …
      </m.div>
    </>
  )}
</AnimatePresence>
```

**Jebakan:** `-translate-x-1/2` di `className` bertabrakan dengan `y` dari
Motion. Pakai wadah pembungkus untuk pemusatan, dan biarkan Motion memegang
`transform` elemen dalam.

## 9. Angka yang berubah

**Kapan:** penghitung, skor, timer.

```tsx
import { animate, useMotionValue, useTransform, m } from "motion/react";

const mv = useMotionValue(0);
const rounded = useTransform(mv, (v) => Math.round(v));

useEffect(() => { animate(mv, target, { duration: 0.4 }); }, [target]);

<m.span>{rounded}</m.span>
```

Pakai `tabular-nums` supaya lebar tidak bergoyang (lihat
`frontend-taste/references/type.md`).

**Jebakan:** menganimasikan angka dengan `setState` setiap frame memicu
re-render 60×/detik. `useMotionValue` tidak.

## 10. Keadaan kosong yang muncul

**Kapan:** daftar yang selesai dimuat dan ternyata kosong.

```tsx
<AnimatePresence mode="wait">
  {loading ? (
    <m.div key="skeleton" exit={{ opacity: 0 }} transition={{ duration: 0.12 }} />
  ) : items.length === 0 ? (
    <m.div key="empty" initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} transition={spring.base}>
      …
    </m.div>
  ) : (
    <m.ul key="list" initial={{ opacity: 0 }} animate={{ opacity: 1 }} />
  )}
</AnimatePresence>
```

**Aturan:** transisi dari skeleton ke isi harus **lebih cepat** dari
sebaliknya. Pengguna sudah menunggu; jangan menambah 300ms lagi.

## Daftar periksa per resep

- [ ] Ada cabang `useReducedMotion()`
- [ ] Hanya `transform` dan `opacity` yang dianimasikan
- [ ] Spring, bukan durasi, untuk input pengguna
- [ ] Total durasi ≤ anggaran di `springs.md`
- [ ] Tidak ada `height: auto` yang dianimasikan
- [ ] `key` benar pada `AnimatePresence`
- [ ] `layout` dimatikan untuk daftar panjang
- [ ] Diuji dengan CPU throttling 4× di DevTools
