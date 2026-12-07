"""rules_ui.py -- data aturan untuk slop_scan.py.

Setiap aturan punya id yang sama dengan `references/banned.md`. Aturan yang
tidak bisa dilihat mesin (arah, hierarki, ritme) sengaja TIDAK ada di sini;
daftarnya ada di `MANUAL_ONLY` supaya jelas apa yang tetap tugas manusia.

Tidak ada dependensi luar. Python 3.11+.
"""

from __future__ import annotations

# Ekstensi yang dipindai. Selain ini dilewati.
SCAN_SUFFIXES = {
    ".html", ".htm", ".css", ".tsx", ".jsx", ".ts", ".js",
    ".vue", ".svelte", ".astro", ".mdx",
}

# Folder yang dilewati. Hasil build dan cache bukan kode yang ditulis orang.
SKIP_DIRS = {
    "node_modules", ".git", "dist", "build", "out", ".next", ".turbo",
    ".wrangler", ".tanstack", "coverage", ".venv", "venv", "__pycache__",
    ".cache", "vendor", ".output",
}

# Berkas yang wajar memuat heksadesimal dan definisi font.
TOKEN_FILE_HINTS = ("token", "theme", "globals", "variables", "colors")

# --- Aturan yang bisa dipindai -------------------------------------------

RULES: list[dict] = [
    {
        "id": "FT001",
        "title": "gradien pelangi dua hue",
        "weight": 3,
        "pattern": r"(?:from|via)-(?:purple|violet|fuchsia|indigo|pink|rose|"
                   r"red|orange|emerald|teal|cyan|sky)-(?:4|5|6)00.*?"
                   r"(?:to|via)-(?:purple|violet|fuchsia|indigo|pink|rose|"
                   r"red|orange|emerald|teal|cyan|sky)-(?:4|5|6)00",
        "message": "gradien dua hue berlawanan adalah tanda tangan template",
        "fix": "satu warna solid + lapis alpha, atau gradien 3 stop sehue",
    },
    {
        "id": "FT003",
        "title": "warna mentah di luar berkas token",
        "weight": 2,
        "pattern": r"(?<![\w-])#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})(?![\w-])",
        # meta theme-color dan sejenisnya bukan pemakaian kelas
        "skip_if_preceded": r"content:\s*\"?$",
        "message": "nilai heksadesimal ditulis di tempat pemakaian",
        "fix": "pindahkan ke token semantik, pakai var(--…)",
    },
    {
        "id": "FT004",
        "title": "hitam atau putih murni untuk permukaan/teks",
        "weight": 2,
        "pattern": r"\b(?:text-black|bg-black|text-white|bg-white)(?![\w-])",
        # nama token seperti var(--color-bg-white-0) bukan pemakaian
        "skip_if_preceded": r"var\(--[\w-]*$",
        "message": "kontras maksimum mematikan hierarki",
        "fix": "teks #1a1d21, permukaan #ffffff, latar #f7f8fa",
    },
    {
        "id": "FT005",
        "title": "abu-abu pucat untuk teks yang dibaca",
        "weight": 3,
        "pattern": r"\btext-(?:gray|slate|zinc|neutral|stone)-(?:300|350|400)\b",
        "message": "rasio jatuh di bawah 3:1, gagal WCAG AA",
        "fix": "minimal -600 untuk teks sekunder (≈5.9:1)",
    },
    {
        "id": "FT007",
        "title": "bayangan sangat pekat pada kartu",
        "weight": 3,
        "pattern": r"\bshadow-(?:2xl|\[0_25px_50px)",
        "message": "bayangan 25% alpha tanpa sumber cahaya",
        "fix": "ring 1px alpha-8 + bayangan 12px blur alpha ≤0.08",
    },
    {
        "id": "FT009",
        "title": "kapsul penuh pada elemen lebar",
        "weight": 2,
        "pattern": r"\b(?:w-full|min-w-full)\b[^\"'`]{0,40}\brounded-full\b"
                   r"|\brounded-full\b[^\"'`]{0,40}\b(?:w-full|min-w-full)\b",
        "message": "kapsul memotong teks saat label panjang",
        "fix": "rounded-full hanya untuk chip/badge/avatar",
    },
    {
        "id": "FT012",
        "title": "kicker kapital renggang berulang",
        "weight": 2,
        "pattern": r"\buppercase\b[^\"'`]{0,60}\btracking-(?:wide|wider|widest)\b"
                   r"|\btracking-(?:wide|wider|widest)\b[^\"'`]{0,60}\buppercase\b",
        "message": "lebih dari satu kicker per halaman kehilangan fungsi",
        "fix": "maksimal satu kicker; sisanya bedakan dengan ukuran",
    },
    {
        "id": "FT013",
        "title": "tracking rapat pada teks kecil",
        "weight": 2,
        "pattern": r"\btext-(?:xs|sm|base)\b[^\"'`]{0,40}\btracking-tight\b"
                   r"|\btracking-tight\b[^\"'`]{0,40}\btext-(?:xs|sm|base)\b",
        "message": "tracking negatif hanya sah untuk display ≥32px",
        "fix": "hapus tracking di bawah 32px",
    },
    {
        "id": "FT014",
        "title": "leading-none pada blok teks",
        "weight": 2,
        "pattern": r"\bleading-none\b",
        "message": "baris menempel, tidak terbaca untuk paragraf",
        "fix": "isi 1.5-1.65, judul 1.05-1.15, label 1.2",
    },
    {
        "id": "FT017",
        "title": "transition-all",
        "weight": 3,
        "pattern": r"\btransition-all\b",
        "message": "menganimasikan width/height/color sekaligus, memicu reflow",
        "fix": "sebut properti: transition-[transform,opacity] atau transition-colors",
    },
    {
        "id": "FT020",
        "title": "tinggi penuh dengan vh",
        "weight": 3,
        "pattern": r"\bh-screen\b|height:\s*100vh",
        "message": "100vh lebih tinggi dari viewport seluler, isi terpotong",
        "fix": "min-h-dvh / 100dvh",
    },
    {
        "id": "FT022",
        "title": "z-index besar dan acak",
        "weight": 2,
        "pattern": r"\bz-\[\d{2,}\]|\bz-[1-9]\d{2,}\b|z-index:\s*\d{3,}",
        "message": "setiap konflik diselesaikan dengan menaikkan angka",
        "fix": "skala bernama: 0/10/20/30/40/50",
    },
    {
        "id": "FT024",
        "title": "outline dihapus",
        "weight": 4,
        "pattern": r"\boutline-none\b|\boutline:\s*none\b",
        # sah bila dipasangkan focus-visible: di depan ATAU diikuti cincin
        "skip_if_preceded": r"focus(?:-visible)?:\s*$",
        "skip_if_followed": r"^\s*focus-visible:",
        "message": "fokus papan ketik hilang",
        "fix": "focus-visible:outline-none + focus-visible:ring-2 ring-offset-2",
    },
    {
        "id": "FT025",
        "title": "hover hanya membesarkan skala",
        "weight": 2,
        "pattern": r"\bhover:scale-(?:10[0-9]|9[0-9]|1[01][0-9])\b",
        "message": "satu-satunya gerak yang dikenal model",
        "fix": "perubahan permukaan, elevasi, atau geser 1-2px",
    },
    {
        "id": "FT027",
        "title": "animate-pulse untuk pemuatan",
        "weight": 2,
        "pattern": r"\banimate-pulse\b",
        "message": "skeleton berdenyut dipakai tanpa memikirkan durasi",
        "fix": "kerangka tanpa denyut, atau tanpa indikator bila <300ms",
    },
    {
        "id": "FT029",
        "title": "gambar tanpa alt",
        "weight": 4,
        "pattern": r"<img\b(?![^>]*\balt=)[^>]*>",
        "message": "pembaca layar tidak mendapat keterangan",
        "fix": 'alt deskriptif, atau alt="" untuk dekoratif',
    },
    {
        "id": "FT030",
        "title": "tombol tanpa type",
        "weight": 3,
        "pattern": r"<button\b(?![^>]*\btype=)[^>]*>",
        "message": "default type=submit mengirim form tanpa sengaja",
        "fix": 'type="button" kecuali tombol kirim',
    },
    {
        "id": "FT031",
        "title": "onClick pada elemen non-interaktif",
        "weight": 4,
        "pattern": r"<div\b[^>]*\bonClick\b",
        "message": "tidak bisa difokus atau diaktifkan dengan papan ketik",
        "fix": "pakai <button>; bila terpaksa: role+tabIndex+Enter/Space",
    },
    {
        "id": "FT032",
        "title": "tombol ikon tanpa nama",
        "weight": 4,
        "pattern": r"<button\b(?![^>]*aria-label)[^>]*>\s*<(?:svg|Icon)",
        "message": "pembaca layar hanya mengumumkan 'tombol'",
        "fix": 'aria-label="Hapus" + svg aria-hidden="true"',
    },
    {
        "id": "FT036",
        "title": "isi placeholder palsu",
        "weight": 4,
        "pattern": r"lorem ipsum|coming soon|your text here|judul di sini|"
                   r"tbd\b|\bplaceholder text\b|\d+(?:\.\d+)?x faster|"
                   r"99\.9% uptime|0\.0001\s*ms",
        "message": "angka dan kata karangan terbaca sebagai klaim",
        "fix": "data nyata, atau tandai TODO(data) eksplisit",
    },
    {
        "id": "FT037",
        "title": "kata kerja brosur",
        "weight": 3,
        "pattern": r"\b(?:unlock|elevate|supercharge|seamless(?:ly)?|"
                   r"revolutioniz(?:e|ing)|game-?chang(?:er|ing)|cutting-edge|"
                   r"next-?gen|empower(?:ing)?|leverage|synerg(?:y|ize))\b",
        "message": "kata pemasaran menggantikan kata kerja konkret",
        "fix": "sebut apa yang dilakukan, untuk siapa, dalam berapa lama",
    },
    {
        "id": "FT038",
        "title": "emoji sebagai ikon antarmuka",
        "weight": 2,
        "pattern": "[\U0001F300-\U0001FAFF\u2728\u26A1\u2B50\u2705\u274C]",
        "message": "emoji mengisi kebutuhan ikon tanpa memilih ikon",
        "fix": "satu keluarga ikon garis, ukuran dan ketebalan seragam",
    },
    {
        "id": "FT040",
        "title": "badge versi atau beta",
        "weight": 2,
        "pattern": r"\bbeta\b|\bnext-?gen\b|\bAI 2\.0\b|\bnow in (?:public )?beta\b",
        "message": "badge versi menambah kesan tanpa menambah informasi",
        "fix": "hapus, atau ganti dengan satu fakta yang bisa diperiksa",
    },
]

# Aturan yang butuh pembanding di dalam berkas yang sama.
PAIRED_RULES: list[dict] = [
    {
        "id": "FT023",
        "title": "hover tanpa focus-visible",
        "weight": 4,
        "trigger": r"\bhover:",
        "requirement": r"\bfocus-visible:",
        "min_trigger": 3,
        "message": "pemakai papan ketik tidak melihat posisinya",
        "fix": "setiap hover: diberi focus-visible: yang setara",
    },
    {
        "id": "FT034",
        "title": "animasi tanpa pengurangan gerak",
        "weight": 3,
        "trigger": r"\banimate-|whileHover|whileInView|useScroll|<motion\.|"
                   r"<m\.|@keyframes|transition-transform",
        "requirement": r"useReducedMotion|prefers-reduced-motion|"
                       r"usePrefersReducedMotion",
        "min_trigger": 1,
        "message": "gerak tidak punya jalan keluar untuk pengguna sensitif",
        "fix": "useReducedMotion() atau media query reduced-motion",
    },
]

# Aturan yang tidak bisa dipindai mesin. Tetap wajib diperiksa manusia.
MANUAL_ONLY: list[dict] = [
    {"id": "FT002", "title": "tiga aksen atau lebih dalam satu layar"},
    {"id": "FT006", "title": "overlay hitam untuk setiap dialog"},
    {"id": "FT008", "title": "radius berbeda untuk elemen sejenis"},
    {"id": "FT010", "title": "glow sebagai satu-satunya aksen"},
    {"id": "FT011", "title": "lebih dari dua keluarga font"},
    {"id": "FT015", "title": "skala ukuran tanpa lompatan berarti"},
    {"id": "FT016", "title": "paragraf panjang rata tengah"},
    {"id": "FT018", "title": "setiap bagian py-24 dengan lebar sama"},
    {"id": "FT019", "title": "gap tidak konsisten dalam satu grid"},
    {"id": "FT021", "title": "posisi absolut sebagai perancah"},
    {"id": "FT026", "title": "state disabled/loading/empty/error tidak ada"},
    {"id": "FT028", "title": "cursor-pointer pada elemen non-interaktif"},
    {"id": "FT033", "title": "warna sebagai satu-satunya pembeda status"},
    {"id": "FT035", "title": "aria-label menimpa teks yang terlihat"},
    {"id": "FT039", "title": "judul tiga bagian dengan titik"},
]

# Ambang skor. Sama dengan yang ditulis di SKILL.md.
BANDS: list[tuple[int, str, str]] = [
    (15, "bersih", "tidak ada keputusan yang terlewat berarti"),
    (35, "ringan", "beberapa pola template; layak dirapikan"),
    (60, "sedang", "terbaca sebagai hasil mesin; perlu diarahkan ulang"),
    (101, "berat", "mayoritas pola template; tampilan perlu dibangun ulang"),
]


def band_for(score: float) -> tuple[str, str]:
    for limit, label, note in BANDS:
        if score < limit:
            return label, note
    return "berat", ""


def rule_by_id(rule_id: str) -> dict | None:
    for r in RULES + PAIRED_RULES:
        if r["id"] == rule_id:
            return r
    for r in MANUAL_ONLY:
        if r["id"] == rule_id:
            return r
    return None
