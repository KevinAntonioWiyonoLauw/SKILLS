"""rules_id.py -- aturan lint Bahasa Indonesia akademik (EYD V, laras masa kini).

Setiap aturan mendaftar lewat @rule dan menghasilkan Finding.
Kode aturan stabil; jangan diubah setelah dipakai di eval.
"""

from __future__ import annotations

import re
from typing import Iterator

from engine import Context, Finding, rule

# --------------------------------------------------------------------------
# Helper
# --------------------------------------------------------------------------

WORD = r"(?<![A-Za-zÀ-ÿ])"      # batas kiri kata
WORD_R = r"(?![A-Za-zÀ-ÿ])"     # batas kanan kata


def each(ctx: Context, pattern: str,
         flags: int = re.I) -> Iterator[tuple]:
    """Iterasi (sentence, match) untuk pola per kalimat."""
    rx = re.compile(pattern, flags)
    for s in ctx.sentences:
        for m in rx.finditer(s.text):
            yield s, m


def hit(ctx: Context, code: str, sev: str, cat: str, s, m,
        message: str, suggestion: str = "",
        confidence: str = "high") -> Finding:
    return ctx.make(
        code=code, severity=sev, category=cat,
        line=s.line, col=s.col + m.start(),
        excerpt=ctx.excerpt(s.text, m.start(), m.end()),
        message=message, suggestion=suggestion, confidence=confidence,
    )


def replace_map(ctx: Context, code: str, sev: str, cat: str,
                mapping: dict[str, str], label: str,
                confidence: str = "high") -> Iterator[Finding]:
    """Cocokkan frasa per kalimat dengan batas kata; hasilkan satu Finding."""
    for s in ctx.sentences:
        low = s.text.lower()
        for bad, good in mapping.items():
            start = 0
            while True:
                i = low.find(bad, start)
                if i < 0:
                    break
                end = i + len(bad)
                left_ok = i == 0 or not low[i - 1].isalnum()
                right_ok = end >= len(low) or not low[end].isalnum()
                if left_ok and right_ok:
                    yield ctx.make(
                        code=code, severity=sev, category=cat,
                        line=s.line, col=s.col + i,
                        excerpt=ctx.excerpt(s.text, i, end),
                        message=f"{label}: “{bad}”",
                        suggestion=good, confidence=confidence,
                    )
                start = end


# ==========================================================================
# 1. EJAAN & TIPOGRAFI
# ==========================================================================


@rule("ID001", "calque-di-mana", "ERROR", "calque",
      summary="“di mana” sebagai penghubung adalah calque dari “where”")
def r_calque_di_mana(ctx: Context):
    for s, m in each(ctx, r",\s*di\s+mana\s+"):
        yield hit(ctx, "ID001", "ERROR", "calque", s, m,
                  "“di mana” sebagai penghubung relatif — calque dari “where”",
                  "pecah jadi dua kalimat, atau pakai “tempat”, “yang”, atau “sedangkan”")
    for s, m in each(ctx, r"\byang\s+di\s+mana\b"):
        yield hit(ctx, "ID001", "ERROR", "calque", s, m,
                  "“yang di mana” bukan konstruksi baku",
                  "hapus “yang di mana”, ganti “yang” atau “tempat”")
    # "di mana" di tengah kalimat yang bukan pertanyaan
    for s in ctx.sentences:
        if s.text.rstrip().endswith("?"):
            continue
        for m in re.finditer(r"\bdi\s+mana\b", s.text, re.I):
            pref = s.text[:m.start()]
            if re.search(r",\s*$", pref) or re.search(r"\byang\s*$", pref, re.I):
                continue  # sudah ditangkap di atas
            if not re.search(r"[A-Za-z]", s.text[m.end():]):
                continue
            yield ctx.make(
                code="ID001", severity="WARN", category="calque",
                line=s.line, col=s.col + m.start(),
                excerpt=ctx.excerpt(s.text, m.start(), m.end()),
                message="“di mana” di tengah kalimat — periksa apakah calque",
                suggestion="bila bukan pertanyaan lokasi, ganti “tempat” atau pecah kalimat",
                confidence="medium",
            )


@rule("ID002", "yang-mana", "WARN", "calque",
      summary="“yang mana” bukan pronomina relatif baku")
def r_yang_mana(ctx: Context):
    for s, m in each(ctx, r"\byang\s+mana\b"):
        yield hit(ctx, "ID002", "WARN", "calque", s, m,
                  "“yang mana” tidak baku sebagai pronomina relatif",
                  "ganti “yang”, “yaitu”, atau susun ulang kalimat")


@rule("ID003", "di-tempat-serangkai", "ERROR", "ejaan",
      summary="“di” + kata tempat harus terpisah")
def r_di_tempat(ctx: Context):
    tempat = (
        "rumah|kampus|sekolah|kantor|sini|sana|situ|mana|atas|bawah|dalam|"
        "luar|antara|sekitar|wilayah|daerah|indonesia|jakarta|bandung|"
        "surabaya|yogyakarta|luar negeri|kota|desa|lab|laboratorium|"
        "perpustakaan|kelas|ruang|aula|gedung|masjid|gereja|pasar|toko"
    )
    for s, m in each(ctx, rf"{WORD}(di)({tempat}){WORD_R}"):
        yield hit(ctx, "ID003", "ERROR", "ejaan", s, m,
                  f"“{m.group(0)}” — “di” sebagai kata depan harus terpisah",
                  f"di {m.group(2)}")


@rule("ID004", "di-verba-terpisah", "ERROR", "ejaan",
      summary="“di” + verba pasif harus serangkai")
def r_di_verba(ctx: Context):
    verba = (
        "ambil|analisis|gunakan|tulis|buat|uji|hitung|kembangkan|lakukan|"
        "simpulkan|peroleh|hasilkan|tentukan|jelaskan|uraikan|bahas|kaji|"
        "tinjau|sajikan|tampilkan|simpan|proses|validasi|verifikasi|"
        "implementasi|evaluasi|ukur|amati|catat|pilih|susun|susun|bangun|"
        "rancang|desain|definisi|klasifikasi|bandingkan|reduksi|kurangi"
    )
    for s, m in each(ctx, rf"{WORD}di\s+({verba}){WORD_R}"):
        yield hit(ctx, "ID004", "ERROR", "ejaan", s, m,
                  f"“di {m.group(1)}” — awalan pasif harus serangkai",
                  f"di{m.group(1)}")


@rule("ID005", "desimal-koma", "ERROR", "angka",
      summary="Desimal Bahasa Indonesia memakai koma, bukan titik")
def r_desimal(ctx: Context):
    for s, m in each(ctx, r"(?<![\w.])(\d+)\.(\d+)(?![\w.])", flags=0):
        ip, fp = m.group(1), m.group(2)
        before = s.text[max(0, m.start() - 10):m.start()].lower()
        if re.search(r"(versi|version|\bv|\bvol|\bno|\bhal|\bhlm)\.?\s*$", before):
            continue
        if len(ip) > 3:
            continue
        plausible = ip in ("0", "1") or (len(fp) <= 2 and len(ip) <= 3)
        if not plausible:
            continue
        yield hit(ctx, "ID005", "ERROR", "angka", s, m,
                  f"“{m.group(0)}” — desimal Indonesia memakai koma",
                  f"{ip},{fp}")


@rule("ID006", "spasi-sebelum-tanda", "WARN", "tipografi")
def r_spasi_tanda(ctx: Context):
    for s, m in each(ctx, r"\s+([,;:.!?])(?!\.\.)"):
        yield hit(ctx, "ID006", "WARN", "tipografi", s, m,
                  "ada spasi sebelum tanda baca",
                  f"rapatkan: “{m.group(1)}”", confidence="high")


@rule("ID007", "spasi-ganda", "INFO", "tipografi")
def r_spasi_ganda(ctx: Context):
    for s, m in each(ctx, r"[^\s]  +[^\s]"):
        yield hit(ctx, "ID007", "INFO", "tipografi", s, m,
                  "spasi ganda di tengah teks",
                  "jadikan satu spasi")


@rule("ID008", "reduplikasi-en-dash", "ERROR", "ejaan",
      summary="Reduplikasi memakai tanda hubung (-), bukan en dash (–)")
def r_redub_dash(ctx: Context):
    # Hanya kata, bukan angka: "350–900" adalah rentang dan memang en dash.
    for s, m in each(ctx, r"(?<![A-Za-zÀ-ÿ])([A-Za-zÀ-ÿ]+)[–—]([A-Za-zÀ-ÿ]+)"
                         r"(?![A-Za-zÀ-ÿ])"):
        yield hit(ctx, "ID008", "ERROR", "ejaan", s, m,
                  f"“{m.group(0)}” — reduplikasi memakai tanda hubung (-)",
                  f"{m.group(1)}-{m.group(2)}")


@rule("ID009", "reduplikasi-spasi", "WARN", "ejaan")
def r_redub_spasi(ctx: Context):
    for s, m in each(ctx, rf"{WORD}(\w{{3,}})\s+\1{WORD_R}"):
        if m.group(1).lower() in {"sama", "kata", "saja", "lagi", "kali",
                                   "cara", "hal", "lebih", "telah",
                                   "akan", "juga", "dapat", "tidak"}:
            continue
        yield hit(ctx, "ID009", "WARN", "ejaan", s, m,
                  f"“{m.group(0)}” — reduplikasi ditulis dengan tanda hubung",
                  f"{m.group(1)}-{m.group(1)}")


@rule("ID010", "bentuk-terikat", "WARN", "ejaan",
      summary="Bentuk terikat (pasca-, non-, sub-, antar-) ditulis serangkai")
def r_terikat(ctx: Context):
    # "antar-" sengaja tidak disertakan: dalam praktik jurnal Indonesia bentuk
    # ini lebih sering muncul sebagai kata depan ("antar layanan") dan
    # menyatukannya justru menurunkan keterbacaan.
    forms = ("pasca", "non", "sub", "pra", "anti", "multi",
             "semi", "mono", "ekstra", "infra", "ultra", "mikro",
             "makro", "nano", "tele")
    alt = "|".join(forms)
    for s, m in each(ctx, rf"{WORD}({alt})\s+([a-z]\w+){WORD_R}"):
        yield hit(ctx, "ID010", "WARN", "ejaan", s, m,
                  f"“{m.group(0)}” — bentuk terikat ditulis serangkai",
                  f"{m.group(1)}{m.group(2)}", confidence="medium")


@rule("ID011", "sufiks-pun", "WARN", "ejaan")
def r_pun(ctx: Context):
    bad = ("meski pun", "walau pun", "kendati pun", "sungguh pun",
           "bagaimana pun", "atau pun", "ada pun", "biar pun")
    mapping = {b: b.replace(" ", "") for b in bad}
    yield from replace_map(ctx, "ID011", "WARN", "ejaan", mapping,
                           "sufiks “-pun” ditulis serangkai",
                           confidence="medium")


@rule("ID012", "spasi-persen", "INFO", "tipografi")
def r_persen(ctx: Context):
    for s, m in each(ctx, r"(\d)\s+%", flags=0):
        yield hit(ctx, "ID012", "INFO", "tipografi", s, m,
                  "tanda persen ditulis tanpa spasi setelah angka",
                  f"{m.group(1)}%")


@rule("ID013", "tanda-kutip-lurus", "INFO", "tipografi")
def r_kutip_lurus(ctx: Context):
    for s, m in each(ctx, r'(?<!\w)"(?!\s)', flags=0):
        yield hit(ctx, "ID013", "INFO", "tipografi", s, m,
                  "tanda kutip lurus — naskah terbit biasanya pakai kutip lengkung",
                  "ganti ke “ ” (U+201C/U+201D)", confidence="low")
        break


@rule("ID014", "rentang-en-dash", "WARN", "tipografi")
def r_rentang(ctx: Context):
    for s, m in each(ctx, r"(?<![\w-])(\d{1,4})-(\d{1,4})(?![\w-])", flags=0):
        yield hit(ctx, "ID014", "WARN", "tipografi", s, m,
                  f"“{m.group(0)}” — rentang angka memakai en dash (–)",
                  f"{m.group(1)}–{m.group(2)}", confidence="medium")


@rule("ID015", "singkatan-prosa", "WARN", "laras",
      summary="“dll.”/“dsb.”/“dst.” sebaiknya diurai di prosa formal")
def r_singkatan_prosa(ctx: Context):
    mapping = {"dll.": "dan lain-lain", "dsb.": "dan sebagainya",
               "dst.": "dan seterusnya", "dsj.": "dan sejenisnya"}
    yield from replace_map(ctx, "ID015", "WARN", "laras", mapping,
                           "singkatan Latin dalam prosa", confidence="medium")


# ==========================================================================
# 2. CALQUE & FRASA KAKU
# ==========================================================================


@rule("ID020", "hal-ini-dikarenakan", "ERROR", "calque")
def r_dikarenakan(ctx: Context):
    for s, m in each(ctx, r"\bdikarenakan\b"):
        yield hit(ctx, "ID020", "ERROR", "calque", s, m,
                  "“dikarenakan” tidak baku",
                  "“karena” atau “disebabkan oleh”")


@rule("ID021", "melakukan-nomina", "WARN", "calque",
      summary="“melakukan + nomina” → verba turunan langsung")
def r_melakukan(ctx: Context):
    mapping = {
        "melakukan analisis": "menganalisis",
        "melakukan pengujian": "menguji",
        "melakukan evaluasi": "mengevaluasi",
        "melakukan identifikasi": "mengidentifikasi",
        "melakukan implementasi": "mengimplementasikan",
        "melakukan pengembangan": "mengembangkan",
        "melakukan penelitian": "meneliti",
        "melakukan perbandingan": "membandingkan",
        "melakukan pengukuran": "mengukur",
        "melakukan observasi": "mengobservasi",
        "melakukan verifikasi": "memverifikasi",
        "melakukan validasi": "memvalidasi",
        "melakukan optimalisasi": "mengoptimalkan",
        "melakukan klasifikasi": "mengklasifikasi",
        "melakukan simulasi": "mensimulasikan",
        "melakukan perhitungan": "menghitung",
        "melakukan penyusunan": "menyusun",
        "melakukan pemodelan": "memodelkan",
        "melakukan penilaian": "menilai",
        "melakukan wawancara": "mewawancarai",
        "melakukan pengambilan": "mengambil",
        "melakukan pengecekan": "memeriksa",
        "melakukan pengaturan": "mengatur",
    }
    yield from replace_map(ctx, "ID021", "WARN", "calque", mapping,
                           "frasa verba + nomina")


@rule("ID022", "untuk-verba", "WARN", "kalimat")
def r_untuk_verba(ctx: Context):
    mapping = {
        "untuk melakukan": "untuk",
        "untuk mengadakan": "untuk",
        "untuk memberikan": "untuk",
        "untuk menghasilkan": "untuk",
        "untuk memperoleh": "untuk",
        "untuk menemukan": "untuk",
    }
    yield from replace_map(ctx, "ID022", "WARN", "kalimat", mapping,
                           "“untuk + verba” berlebihan", confidence="low")


@rule("ID023", "membuat-nomina", "WARN", "calque")
def r_membuat(ctx: Context):
    mapping = {
        "membuat sebuah": "membuat",
        "membuat suatu": "membuat",
        "membuat asumsi": "mengasumsikan",
        "membuat keputusan": "memutuskan",
        "membuat kesimpulan": "menyimpulkan",
        "membuat perbandingan": "membandingkan",
        "membuat prediksi": "memprediksi",
        "membuat klasifikasi": "mengklasifikasi",
    }
    yield from replace_map(ctx, "ID023", "WARN", "calque", mapping,
                           "frasa “membuat + nomina”")


@rule("ID025", "dalam-rangka", "WARN", "laras")
def r_dalam_rangka(ctx: Context):
    for s, m in each(ctx, r"\bdalam\s+rangka\b"):
        yield hit(ctx, "ID025", "WARN", "laras", s, m,
                  "“dalam rangka” kaku dan sering berlebihan",
                  "“untuk” — atau susun ulang")


@rule("ID026", "terdiri-dari", "WARN", "ejaan")
def r_terdiri(ctx: Context):
    for s, m in each(ctx, r"\bterdiri\s+dari\b"):
        yield hit(ctx, "ID026", "WARN", "ejaan", s, m,
                  "“terdiri dari” tidak baku",
                  "“terdiri atas” untuk unsur pembentuk", confidence="medium")


# ==========================================================================
# 3. LARAS
# ==========================================================================

_KOLOKIAL = {
    "nggak": "tidak", "ngga": "tidak", "gak": "tidak", "g": "tidak",
    "banget": "sangat", "bikin": "membuat", "bikinin": "buatkan",
    "udah": "sudah", "udh": "sudah", "gimana": "bagaimana",
    "gmn": "bagaimana", "kenapa": "mengapa", "soalnya": "karena",
    "kayak": "seperti", "doang": "saja", "cuma": "hanya",
    "cuman": "hanya", "aja": "saja", "dapet": "dapat",
    "denger": "dengar", "liat": "lihat", "gampang": "mudah",
    "ribet": "rumit", "kalo": "kalau", "klo": "kalau",
    "pake": "memakai", "ngerti": "mengerti", "bener": "benar",
    "gitu": "begitu", "gini": "begini", "emang": "memang",
    "memangnya": "apakah", "sih": "", "deh": "", "nih": "",
    "dong": "", "kan": "", "lah": "", "yah": "",
}

# Partikel yang hanya dilaporkan bila berdiri sendiri di akhir klausa.
_PARTIKEL = {"sih", "deh", "nih", "dong", "yah"}


@rule("ID030", "laras-kolokial", "ERROR", "laras",
      summary="Kata kolokial dalam naskah formal")
def r_kolokial(ctx: Context):
    for s in ctx.sentences:
        low = s.text.lower()
        for bad, good in _KOLOKIAL.items():
            for m in re.finditer(rf"(?<![A-Za-zÀ-ÿ]){re.escape(bad)}"
                                 rf"(?![A-Za-zÀ-ÿ])", low):
                # partikel butuh koma/titik sebelumnya supaya tidak salah tuduh
                if bad in _PARTIKEL:
                    pref = low[max(0, m.start() - 2):m.start()].strip()
                    if pref and not pref.endswith((",", ".", "!")):
                        continue
                yield hit(ctx, "ID030", "ERROR", "laras", s, m,
                          f"kolokial: “{bad}”",
                          good.strip() or "(hapus partikel)")


_ARKAIS = {
    "sehubungan dengan hal tersebut": "oleh karena itu",
    "sehubungan dengan itu": "oleh karena itu",
    "berkenaan dengan itu": "oleh karena itu",
    "adapun mengenai": "mengenai",
    "adapun yang dimaksud": "yang dimaksud",
    "pada kesempatan ini": "kini",
    "pada hakikatnya": "pada dasarnya",
    "dimaksudkan untuk": "untuk",
    "sebagaimana dimaksud": "seperti disebut",
    "sebagaimana mestinya": "semestinya",
    "oleh karenanya": "oleh karena itu",
    "hendaknya": "sebaiknya",
    "kiranya": "sebaiknya",
    "bilamana": "bila",
    "manakala": "ketika",
    "tatkala": "ketika",
    "apabila": "bila",
    "senantiasa": "selalu",
    "menindaklanjuti": "menanggapi",
    "berkenan": "bersedia",
    "terlebih dahulu": "dahulu",
    "sangatlah": "sangat",
}


@rule("ID031", "laras-arkais", "WARN", "laras",
      summary="Frasa birokratis/arkais — bukan laras akademik masa kini")
def r_arkais(ctx: Context):
    for s in ctx.sentences:
        low = s.text.lower()
        for bad, good in _ARKAIS.items():
            i = low.find(bad)
            if i < 0:
                continue
            if i > 0 and low[i - 1].isalnum():
                continue
            j = i + len(bad)
            if j < len(low) and low[j].isalnum():
                continue
            if bad == good:
                continue
            yield ctx.make(
                code="ID031", severity="WARN", category="laras",
                line=s.line, col=s.col + i,
                excerpt=ctx.excerpt(s.text, i, j),
                message=f"arkais/birokratis: “{bad}”",
                suggestion=good, confidence="medium",
            )


@rule("ID032", "bisa-dapat", "INFO", "laras")
def r_bisa(ctx: Context):
    for s, m in each(ctx, r"\bbisa\b"):
        yield hit(ctx, "ID032", "INFO", "laras", s, m,
                  "“bisa” lebih lisan daripada “dapat”",
                  "pertimbangkan “dapat”", confidence="low")


@rule("ID033", "konjungsi-awal-kalimat", "WARN", "kalimat")
def r_konjungsi_awal(ctx: Context):
    for s in ctx.sentences:
        m = re.match(r"(Dan|Tapi|Juga|Serta|Atau)\b", s.text)
        if m:
            yield ctx.make(
                code="ID033", severity="WARN", category="kalimat",
                line=s.line, col=s.col,
                excerpt=ctx.excerpt(s.text, 0, m.end()),
                message=f"kalimat dibuka konjungsi koordinatif “{m.group(1)}”",
                suggestion="gabungkan dengan kalimat sebelumnya atau ganti "
                           "penghubung antarkalimat",
            )


@rule("ID034", "karena-awal", "WARN", "laras")
def r_karena_awal(ctx: Context):
    for s in ctx.sentences:
        m = re.match(r"Karena\s+(?!itu\b)", s.text)
        if m:
            yield ctx.make(
                code="ID034", severity="WARN", category="laras",
                line=s.line, col=s.col,
                excerpt=ctx.excerpt(s.text, 0, m.end()),
                message="kalimat dibuka “Karena” tanpa “itu”",
                suggestion="“Karena itu, …” atau balik urutan klausa",
                confidence="medium",
            )


@rule("ID035", "para-reduplikasi", "WARN", "ejaan")
def r_para_redub(ctx: Context):
    for s, m in each(ctx, r"\bpara\s+(\w+)-(\1)\b", flags=re.I):
        yield hit(ctx, "ID035", "WARN", "ejaan", s, m,
                  "“para” sudah bermakna jamak — tidak perlu reduplikasi",
                  f"para {m.group(1)}")


@rule("ID036", "intensifier-ganda", "WARN", "kalimat")
def r_intens_ganda(ctx: Context):
    for s, m in each(ctx, r"\bsangat\s+\w+\s+sekali\b"):
        yield hit(ctx, "ID036", "WARN", "kalimat", s, m,
                  "penguat ganda (“sangat … sekali”)",
                  "pilih salah satu penguat")
    for s, m in each(ctx, r"\bamat\s+sangat\b|\bsangat\s+amat\b"):
        yield hit(ctx, "ID036", "WARN", "kalimat", s, m,
                  "penguat bertumpuk", "pilih satu")


@rule("ID037", "berbagai-macam", "WARN", "kalimat")
def r_berbagai(ctx: Context):
    mapping = {"berbagai macam": "berbagai", "bermacam-macam": "berbagai",
               "beraneka ragam": "beragam", "berbagai ragam": "beragam"}
    yield from replace_map(ctx, "ID037", "WARN", "kalimat", mapping,
                           "frasa mubazir")


# ==========================================================================
# 4. KALIMAT
# ==========================================================================


@rule("ID040", "kalimat-panjang", "WARN", "kalimat",
      summary="Kalimat >45 kata hampir selalu perlu dipecah")
def r_panjang(ctx: Context):
    for s in ctx.sentences:
        n = s.word_count
        if n > 45:
            sev = "ERROR" if n > 70 else "WARN"
            yield ctx.make(
                code="ID040", severity=sev, category="kalimat",
                line=s.line, col=s.col,
                excerpt=ctx.excerpt(s.text, 0, 60),
                message=f"kalimat {n} kata",
                suggestion="pecah pada batas klausa; satu gagasan pokok "
                           "per kalimat",
            )


@rule("ID041", "kedalaman-klausa", "WARN", "kalimat")
def r_klausa(ctx: Context):
    for s in ctx.sentences:
        if s.word_count < 20:
            continue
        commas = s.text.count(",")
        konj = len(re.findall(
            r"\b(yang|dan|tetapi|namun|sedangkan|sementara|karena|sehingga|"
            r"apabila|meskipun|walaupun|jika|bila|agar|supaya)\b",
            s.text, re.I))
        depth = commas + max(0, konj - 1)
        if depth >= 6:
            yield ctx.make(
                code="ID041", severity="WARN", category="kalimat",
                line=s.line, col=s.col,
                excerpt=ctx.excerpt(s.text, 0, 60),
                message=f"klausa bertumpuk ({commas} koma, {konj} konjungsi)",
                suggestion="pecah; batasi satu klausa bawahan per kalimat",
                confidence="medium",
            )


@rule("ID042", "kepadatan-kopula", "WARN", "kalimat",
      summary="“adalah/merupakan/ialah” beruntun membuat kalimat kaku")
def r_kopula(ctx: Context):
    cop = re.compile(r"\b(adalah|merupakan|ialah)\b", re.I)
    seen: list[tuple] = []
    for s in ctx.sentences:
        hits = list(cop.finditer(s.text))
        if hits:
            seen.append((s, hits))
    for i in range(len(seen) - 1):
        s1, h1 = seen[i]
        s2, h2 = seen[i + 1]
        if s2.index - s1.index > 1:
            continue
        total = len(h1) + len(h2)
        if total >= 3:
            yield ctx.make(
                code="ID042", severity="WARN", category="kalimat",
                line=s2.line, col=s2.col,
                excerpt=ctx.excerpt(s2.text, 0, 60),
                message=f"{total} kopula dalam dua kalimat berurutan",
                suggestion="ganti sebagian dengan verba penuh; kopula hanya "
                           "untuk definisi",
            )


@rule("ID043", "kopula-ganda", "WARN", "kalimat")
def r_kopula_ganda(ctx: Context):
    for s in ctx.sentences:
        if re.search(r"\badalah\b", s.text, re.I) and \
           re.search(r"\bmerupakan\b", s.text, re.I):
            yield ctx.make(
                code="ID043", severity="WARN", category="kalimat",
                line=s.line, col=s.col,
                excerpt=ctx.excerpt(s.text, 0, 60),
                message="“adalah” dan “merupakan” dalam satu kalimat",
                suggestion="pakai salah satu, atau ganti dengan verba penuh",
            )


@rule("ID044", "kopula-awal-kalimat", "WARN", "kalimat")
def r_kopula_awal(ctx: Context):
    for s in ctx.sentences:
        m = re.match(r"(Adalah|Ialah|Merupakan)\b", s.text)
        if m:
            yield ctx.make(
                code="ID044", severity="WARN", category="kalimat",
                line=s.line, col=s.col,
                excerpt=ctx.excerpt(s.text, 0, m.end()),
                message="kalimat dibuka kopula",
                suggestion="susun ulang: subjek dulu, baru predikat",
            )


@rule("ID045", "kata-berulang-lintas", "WARN", "kohesi")
def r_kata_ulang(ctx: Context):
    stop = {
        # fungsi gramatikal
        "yang", "dengan", "untuk", "pada", "dalam", "dari", "akan",
        "ini", "itu", "dan", "atau", "tidak", "juga", "telah", "dapat",
        "karena", "sebagai", "terhadap", "antara", "setelah", "sebelum",
        "sedangkan", "namun", "tetapi", "apabila", "bila", "ketika",
        # verba ringan / kopula
        "menjadi", "melakukan", "memberikan", "menunjukkan", "terdapat",
        "memiliki", "berada", "merupakan", "digunakan", "dilakukan",
        "diperoleh", "menghasilkan", "tersebut", "berdasarkan", "melalui",
        "menggunakan", "digunakan", "sesuai", "sehingga", "berikut",
    }
    for a, b in ctx.iter_pairs():
        wa = {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]{5,}", a.text)}
        wb = {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]{5,}", b.text)}
        shared = (wa & wb) - stop
        if len(shared) >= 5:
            # Heuristik lemah: istilah teknis memang berulang dalam naskah
            # padat. Dilaporkan sebagai INFO, tidak menghalangi.
            yield ctx.make(
                code="ID045", severity="INFO", category="kohesi",
                line=b.line, col=b.col,
                excerpt=ctx.excerpt(b.text, 0, 60),
                message="kata isi berulang di kalimat berurutan: "
                        + ", ".join(sorted(shared)[:4]),
                suggestion="bila itu bukan istilah teknis, ganti dengan "
                           "sinonimi atau rujukan pronominal",
                confidence="low",
            )


@rule("ID046", "akhiran-nya", "INFO", "kalimat")
def r_nya(ctx: Context):
    total = sum(len(re.findall(r"\b\w+-nya\b", s.text, re.I))
                for s in ctx.sentences)
    words = max(1, ctx.doc.word_count)
    rate = total / words * 120
    if rate > 7:
        yield ctx.make(
            code="ID046", severity="INFO", category="kalimat",
            line=1, col=1, excerpt="",
            message=f"akhiran -nya rapat ({total}× ≈ {rate:.1f} per 120 kata)",
            suggestion="banyak -nya bisa dihapus tanpa mengubah makna",
            confidence="medium",
        )


@rule("ID047", "untuk-nomina", "INFO", "kalimat")
def r_untuk_nomina(ctx: Context):
    for s, m in each(ctx, r"\buntuk\s+(\w+-nya)\b"):
        yield hit(ctx, "ID047", "INFO", "kalimat", s, m,
                  "rantai “untuk + nomina ber-nya”",
                  "sering bisa dipangkas", confidence="low")


# ==========================================================================
# 5. KOHESI
# ==========================================================================

_OPENER = re.compile(r"^\W*(\w+(?:\s+\w+)?)", re.U)


@rule("ID050", "pembuka-paragraf-berulang", "WARN", "kohesi",
      summary="Paragraf berurutan dibuka frasa yang sama")
def r_pembuka(ctx: Context):
    openers: list[tuple[int, str, int]] = []
    for p in ctx.paragraphs:
        if not p.sentences:
            continue
        m = _OPENER.match(p.text)
        if not m:
            continue
        openers.append((p.index, m.group(1).lower(), p.line))
    for i in range(len(openers) - 1):
        if openers[i][1] == openers[i + 1][1] and len(openers[i][1]) > 3:
            yield ctx.make(
                code="ID050", severity="WARN", category="kohesi",
                line=openers[i + 1][2], col=1,
                excerpt=f"{openers[i+1][1]} …",
                message=f"pembuka paragraf berulang: “{openers[i+1][1]}”",
                suggestion="variasikan pembuka, atau gabungkan paragraf",
            )


@rule("ID051", "rujukan-kabur", "INFO", "kohesi")
def r_rujukan(ctx: Context):
    for s in ctx.sentences:
        for m in re.finditer(r"\b(hal ini|hal tersebut)\b", s.text, re.I):
            yield hit(ctx, "ID051", "INFO", "kohesi", s, m,
                      "“hal ini/tersebut” — pastikan anteseden jelas",
                      "sebut ulang nominalnya bila ambigu",
                      confidence="low")


@rule("ID052", "tersebut-berulang", "INFO", "kohesi")
def r_tersebut(ctx: Context):
    n = sum(len(re.findall(r"\btersebut\b", s.text, re.I))
            for s in ctx.sentences)
    if n >= 3 and n / max(1, ctx.doc.word_count) * 1000 > 8:
        yield ctx.make(
            code="ID052", severity="INFO", category="kohesi",
            line=1, col=1, excerpt="",
            message=f"“tersebut” dipakai {n}× — salah satu tic khas terjemahan",
            suggestion="ganti sebagian dengan “itu”, pronomina, atau ulangi "
                       "nominalnya",
            confidence="medium",
        )


# ==========================================================================
# 6. SLOP AI
# ==========================================================================

_HEDGE = [
    "dapat dikatakan bahwa", "dapat disimpulkan bahwa",
    "dapat diketahui bahwa", "dapat dipahami bahwa",
    "perlu diketahui bahwa", "perlu dicatat bahwa",
    "penting untuk dicatat bahwa", "patut dicatat bahwa",
    "tidak dapat dipungkiri bahwa", "sudah menjadi rahasia umum",
]


@rule("ID060", "hedge-bertumpuk", "WARN", "slop")
def r_hedge(ctx: Context):
    mapping = {h: "(hapus, langsung ke klaim)" for h in _HEDGE}
    yield from replace_map(ctx, "ID060", "WARN", "slop", mapping,
                           "lapisan hedge")


_HYPE = {
    "berhasil mengungkap": "menunjukkan",
    "berhasil membuktikan": "menunjukkan",
    "berhasil menciptakan": "menciptakan",
    "sangat krusial": "penting",
    "sangat vital": "penting",
    "sangat signifikan": "signifikan",
    "revolusioner": "baru",
    "terobosan besar": "kemajuan",
    "mengubah permainan": "(hapus)",
    "tak terbantahkan": "(hapus)",
    "mutlak diperlukan": "diperlukan",
    "tidak dapat diabaikan": "penting",
    "memainkan peran penting": "berperan",
    "memainkan peran kunci": "berperan",
    "memegang peran penting": "berperan",
    "menjadi kunci utama": "menjadi kunci",
    "merupakan aspek krusial": "merupakan aspek penting",
    "salah satu aspek terpenting": "aspek penting",
}


@rule("ID061", "hype", "WARN", "slop",
      summary="Verba dan adjektiva hiperbolik khas AI")
def r_hype(ctx: Context):
    yield from replace_map(ctx, "ID061", "WARN", "slop", _HYPE,
                           "klaim hiperbolik")


_ERA = [
    "seiring dengan perkembangan", "seiring perkembangan",
    "di era digital", "dalam era digital", "era globalisasi",
    "di era yang serba", "dalam era yang", "pada era modern ini",
    "di zaman yang semakin", "dalam dunia yang semakin",
    "seiring dengan kemajuan", "dengan pesatnya perkembangan",
]


@rule("ID064", "pembuka-era", "WARN", "slop",
      summary="Pembuka “era/zaman yang terus berkembang” — klise AI")
def r_era(ctx: Context):
    mapping = {e: "(hapus; mulai dari masalah konkret)" for e in _ERA}
    yield from replace_map(ctx, "ID064", "WARN", "slop", mapping,
                           "pembuka klise")


@rule("ID062", "triadik", "INFO", "slop")
def r_triad(ctx: Context):
    n = 0
    for s in ctx.sentences:
        if re.search(r"\b\w+,\s+\w+,\s+dan\s+\w+\b", s.text, re.I):
            n += 1
    words = max(1, ctx.doc.word_count)
    if words > 200 and n / words * 1000 > 12:
        yield ctx.make(
            code="ID062", severity="INFO", category="slop",
            line=1, col=1, excerpt="",
            message=f"daftar triadik ({n}×) — pola tiga serangkai berulang",
            suggestion="variasikan jumlah unsur; jangan selalu tiga",
            confidence="medium",
        )


@rule("ID063", "tidak-hanya", "INFO", "slop")
def r_tidak_hanya(ctx: Context):
    n = 0
    for s in ctx.sentences:
        if re.search(r"tidak\s+hanya\b.*\btetapi\s+(juga|juga\s+)", s.text, re.I):
            n += 1
    words = max(1, ctx.doc.word_count)
    if words > 200 and n / words * 1000 > 6:
        yield ctx.make(
            code="ID063", severity="INFO", category="slop",
            line=1, col=1, excerpt="",
            message=f"konstruksi “tidak hanya … tetapi juga” {n}×",
            suggestion="varisikan; konstruksi ini tanda tangan teks mesin",
            confidence="medium",
        )


@rule("ID066", "sangat-penting-untuk", "WARN", "slop")
def r_sangat_penting(ctx: Context):
    mapping = {
        "sangat penting untuk": "penting untuk",
        "sangat penting bagi": "penting bagi",
        "sangat diperlukan untuk": "diperlukan untuk",
        "sangat membantu dalam": "membantu",
    }
    yield from replace_map(ctx, "ID066", "WARN", "slop", mapping,
                           "penguat berlebihan")


@rule("ID067", "superlatif-tanpa-bukti", "WARN", "slop",
      summary="Klaim superlatif tanpa angka atau sitasi di kalimat sama")
def r_superlatif(ctx: Context):
    pat = re.compile(
        r"\b(paling|terbesar|tertinggi|terendah|terbaik|terburuk|utama|"
        r"krusial|signifikan secara|terdepan|terkemuka|tercepat|terakurat)\b",
        re.I)
    evidence = re.compile(r"\d|\(\w+[^)]*\d{4}\)|\[\d+\]|\bet al\.")
    for s in ctx.sentences:
        m = pat.search(s.text)
        if not m:
            continue
        if evidence.search(s.text):
            continue
        yield ctx.make(
            code="ID067", severity="WARN", category="slop",
            line=s.line, col=s.col + m.start(),
            excerpt=ctx.excerpt(s.text, m.start(), m.end()),
            message=f"klaim superlatif “{m.group(1)}” tanpa angka/sitasi",
            suggestion="lampirkan angka + satuan, sitasi, atau batasi klaim",
            confidence="medium",
        )


# ==========================================================================
# 7. ANGKA
# ==========================================================================


@rule("ID070", "ribuan-titik", "WARN", "angka")
def r_ribuan(ctx: Context):
    for s, m in each(ctx, r"(?<![\d.,])(\d{4,})(?![\d.,])", flags=0):
        raw = m.group(1)
        if len(raw) == 4 and 1900 <= int(raw) <= 2100:
            continue  # tahun
        yield hit(ctx, "ID070", "WARN", "angka", s, m,
                  f"“{raw}” — pemisah ribuan Indonesia memakai titik",
                  f"{int(raw):,}".replace(",", "."), confidence="medium")


@rule("ID071", "persen-tanpa-spasi", "INFO", "angka")
def r_persen2(ctx: Context):
    for s, m in each(ctx, r"\b(persen|prosen)\b"):
        yield hit(ctx, "ID071", "INFO", "angka", s, m,
                  "di tabel/rumus pakai simbol %, di prosa pakai “persen”",
                  "pastikan konsisten", confidence="low")


# ==========================================================================
# 8. AKADEMIK
# ==========================================================================

_KNOWN_ABBREV = {
    "AI", "ML", "API", "SDK", "UI", "UX", "HTTP", "JSON", "XML", "SQL",
    "GPU", "CPU", "RAM", "ROM", "SSD", "HDD", "URL", "DNS", "TCP", "UDP",
    "REST", "RPC", "ORM", "CMS", "CDN", "CI", "CD", "PDF", "DOCX", "CSV",
    "NLP", "LLM", "CNN", "RNN", "LSTM", "SVM", "PCA", "ANOVA", "SEM",
    "SPSS", "MSE", "RMSE", "MAE", "MAPE", "AUC", "ROC", "F1", "ID", "IP",
    "IoT", "OS", "VM", "VPS", "AWS", "GCP", "EYD", "KBBI", "PUEBI",
    "SINTA", "DOI", "ISBN", "ISSN", "APA", "IEEE", "MLA", "GB", "MB",
    "KB", "TB", "MS", "SQL", "CRUD", "SOLID", "MVC", "MVVM", "TDD",
    "BDD", "DDD", "ETL", "OLAP", "OLTP", "SLA", "RTO", "RPO", "RBAC",
    "JWT", "OAuth", "SSO", "MFA", "TLS", "SSL", "VPN", "LAN", "WAN",
}


@rule("ID080", "akronim-tanpa-kepanjangan", "INFO", "akademik")
def r_akronim(ctx: Context):
    first: dict[str, tuple[int, int, str]] = {}
    for s in ctx.sentences:
        for m in re.finditer(r"\b([A-Z]{2,6})\b", s.text):
            tok = m.group(1)
            if tok in _KNOWN_ABBREV:
                continue
            if tok not in first:
                first[tok] = (s.line, s.col + m.start(), s.text)
    reported = 0
    for tok, (line, col, text) in first.items():
        if reported >= 12:
            break
        # cari pola "Kepanjangan (TOK)" atau "(TOK)" di dekatnya
        if re.search(rf"\([^)]*\b{re.escape(tok)}\b", ctx.doc.text):
            continue
        if re.search(rf"\({re.escape(tok)}\)", ctx.doc.text):
            continue
        if tok.isupper() and len(tok) <= 3:
            continue
        reported += 1
        yield ctx.make(
            code="ID080", severity="INFO", category="akademik",
            line=line, col=col,
            excerpt=ctx.excerpt(text, max(0, col), col + len(tok)),
            message=f"akronim “{tok}” tanpa kepanjangan saat kemunculan pertama",
            suggestion="urai pada kemunculan pertama: “Bentuk Panjang (TOK)”",
            confidence="medium",
        )


_CITE = re.compile(
    r"\(\s*[^()]{0,90}?\d{4}[a-z]?\s*\)"          # (Santoso, 2024), (2024), (Tabel 3)
    r"|\[\d+(?:\s*[,–-]\s*\d+)*\]"                 # [12], [3,5]
    r"|\b\w+\s+et\s+al\.,?\s*\d{4}"                # Santoso et al., 2024
    r"|\b(?:Tabel|Gambar|Grafik|Lampiran|Persamaan|Bab)\s+\d"  # rujukan naskah
)


@rule("ID081", "paragraf-tanpa-sitasi", "INFO", "akademik",
      summary="Paragraf argumentatif tanpa satu pun sitasi")
def r_tanpa_sitasi(ctx: Context):
    # Abstrak tidak pernah bersitasi; lewati dokumen satu-dua paragraf.
    if len(ctx.paragraphs) <= 2:
        return
    # Hanya penanda argumentatif. Kata seperti "penelitian", "hasil", "temuan"
    # muncul juga di metode dan hasil, tempat sitasi memang tidak wajib.
    claim = re.compile(
        r"\b(teori|konsep|definisi|pendapat|sejalan\s+dengan|"
        r"berbeda\s+dengan|bertentangan\s+dengan|didukung\s+oleh|"
        r"mengemukakan|menyatakan\s+bahwa|berargumentasi|"
        r"literatur|kajian\s+terdahulu)\b", re.I)
    for p in ctx.paragraphs:
        if len(p.text.split()) < 45:
            continue
        if not claim.search(p.text):
            continue
        if _CITE.search(p.text):
            continue
        yield ctx.make(
            code="ID081", severity="INFO", category="akademik",
            line=p.line, col=1,
            excerpt=ctx.excerpt(p.text, 0, 70),
            message="paragraf argumentatif tanpa sitasi",
            suggestion="tambah sitasi, atau tandai sebagai klaim penulis",
            confidence="medium",
        )


@rule("ID082", "rasio-pasif", "INFO", "akademik",
      summary="Akademik Indonesia justru wajar memakai pasif")
def r_pasif(ctx: Context):
    pasif = 0
    aktif = 0
    for s in ctx.sentences:
        p = len(re.findall(r"\bdi\w+\b|\bter\w+\b|\bke\w+an\b", s.text))
        a = len(re.findall(r"\bme\w+\b|\bber\w+\b", s.text))
        pasif += p
        aktif += a
    if pasif + aktif < 40:
        return
    ratio = pasif / max(1, aktif)
    if ratio < 0.35:
        yield ctx.make(
            code="ID082", severity="INFO", category="akademik",
            line=1, col=1, excerpt="",
            message=f"rasio pasif/aktif rendah ({ratio:.2f}) — naskah "
                    f"akademik Indonesia biasanya lebih pasif",
            suggestion="untuk prosedur, pasif (“data dianalisis”) lebih "
                       "lazim daripada “kami menganalisis”",
            confidence="low",
        )