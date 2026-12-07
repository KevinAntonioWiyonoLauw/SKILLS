"""textio.py -- ekstraksi teks dari .txt/.md/.tex/.docx tanpa dependensi eksternal.

Python 3.13, Windows 11. Nol pip install: .docx dibaca sebagai ZIP+XML,
.tex dibersihkan lewat tokenizer ringan.
"""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

# --------------------------------------------------------------------------
# Model
# --------------------------------------------------------------------------


@dataclass
class Sentence:
    """Satu kalimat beserta posisinya di dokumen."""

    text: str
    line: int          # 1-based, baris awal kalimat
    col: int           # 1-based, kolom awal kalimat
    index: int         # urutan global dalam dokumen
    para_index: int    # indeks paragraf asal

    @property
    def words(self) -> list[str]:
        return re.findall(r"[^\s]+", self.text)

    @property
    def word_count(self) -> int:
        return len(self.words)


@dataclass
class Paragraph:
    """Satu paragraf."""

    text: str
    line: int
    index: int
    sentences: list[Sentence] = field(default_factory=list)


@dataclass
class Document:
    """Dokumen yang sudah diurai."""

    path: Path
    fmt: str
    lines: list[str]
    paragraphs: list[Paragraph] = field(default_factory=list)
    sentences: list[Sentence] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    @property
    def word_count(self) -> int:
        return sum(s.word_count for s in self.sentences)

    # -- pencarian baris untuk pelaporan -----------------------------------

    def line_of(self, offset: int) -> tuple[int, int]:
        """Ubah offset karakter global menjadi (baris, kolom) 1-based."""
        line = self.text.count("\n", 0, offset) + 1
        last_nl = self.text.rfind("\n", 0, offset)
        col = offset - last_nl if last_nl >= 0 else offset + 1
        return line, col


# --------------------------------------------------------------------------
# Pemecah kalimat
# --------------------------------------------------------------------------

# Singkatan yang titiknya bukan akhir kalimat. Semua huruf kecil, dicocokkan
# case-insensitive terhadap token tepat sebelum titik.
_ABBREV: frozenset[str] = frozenset(
    {
        # Indonesia
        "dll", "dsb", "dsj", "dst", "hlm", "hal", "vol", "no", "thn", "tgl",
        "bab", "subbab", "gbr", "tbl", "pers", "cm", "mm", "kg", "km", "lt",
        "ml", "dr", "prof", "spp", "ed", "eds", "jr", "sr", "dt", "sd", "sm",
        "sma", "smk", "pt", "cv", "tbk", "ud", "nip", "nim", "nisn", "sks",
        "ipk", "fak", "univ", "jl", "kec", "kel", "kab", "prov", "ri", "uu",
        "pp", "permen", "sk", "st", "mt", "sh", "mh", "mm", "ma", "mph",
        # Latin/akademik
        "al", "e.g", "i.e", "vs", "cf", "ibid", "op", "cit", "spp", "seq",
        "fig", "tab", "eq", "ref", "refs", "sec", "ch", "pp", "p",
        # satuan / umum
        "etc", "approx", "min", "max", "avg", "std",
    }
)

# Token yang diikuti titik tapi bukan akhir kalimat bila diikuti angka.
_NUMERIC_ABBREV = frozenset({"no", "vol", "hlm", "hal", "bab", "eq", "p", "pp"})

_SENT_END = re.compile(r"[.!?]+[\"'”’)\]]*\s+")


def _looks_like_abbrev(prefix: str) -> bool:
    """True bila token sebelum titik adalah singkatan, bukan akhir kalimat."""
    prefix = prefix.rstrip()
    tail = re.search(r"([A-Za-z][\w.]*)\.$", prefix)
    if not tail:
        return False
    tok = tail.group(1)
    low = tok.lower().rstrip(".")
    if low in _ABBREV:
        return True
    if low in _NUMERIC_ABBREV:
        return True
    # Inisial: "J. Smith", "A.B. Santoso"
    if len(tok) == 1 and tok.isupper():
        return True
    if re.fullmatch(r"(?:[A-Z]\.)+[A-Z]?", tok):
        return True
    return False


def split_sentences(paragraph: str, base_line: int, para_index: int,
                    start_index: int) -> list[Sentence]:
    """Pecah satu paragraf menjadi kalimat dengan pelacakan posisi."""
    out: list[Sentence] = []
    pos = 0
    n = len(paragraph)
    idx = start_index

    while pos < n:
        # lewati spasi pembuka
        while pos < n and paragraph[pos].isspace():
            pos += 1
        if pos >= n:
            break

        end = n
        for m in _SENT_END.finditer(paragraph, pos):
            cand_end = m.end()
            prefix = paragraph[pos:cand_end]
            if _looks_like_abbrev(prefix):
                continue
            # titik diikuti huruf kecil -> bukan akhir kalimat
            after = paragraph[cand_end:cand_end + 1]
            if after and after.islower():
                continue
            end = cand_end
            break

        chunk = paragraph[pos:end].strip()
        if chunk:
            line = base_line + paragraph.count("\n", 0, pos)
            nl = paragraph.rfind("\n", 0, pos)
            col = (pos - nl) if nl >= 0 else pos + 1
            out.append(Sentence(text=chunk, line=line, col=col,
                                index=idx, para_index=para_index))
            idx += 1
        pos = end

    return out


# --------------------------------------------------------------------------
# Ekstraktor per format
# --------------------------------------------------------------------------


def _read_text(path: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def _docx_lines(path: Path) -> tuple[list[str], list[str]]:
    """Ambil teks .docx via ZIP+XML. Melewati teks yang dihapus Track Changes."""
    warns: list[str] = []
    try:
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8", errors="replace")
    except (zipfile.BadZipFile, KeyError) as exc:
        raise SystemExit(f"bukan .docx yang valid: {path} ({exc})") from exc

    # Buang blok <w:del> (teks yang dihapus) supaya tidak ikut dinilai.
    xml = re.sub(r"<w:del\b[^>]*>.*?</w:del>", "", xml, flags=re.S)

    # Rumus/field kadang cuma noise; tandai supaya pengguna tahu.
    if "<m:oMath" in xml:
        warns.append("dokumen mengandung rumus OMML; teks rumus dilewati")

    paragraphs: list[str] = []
    for p_match in re.finditer(r"<w:p\b[^>]*>(.*?)</w:p>", xml, flags=re.S):
        body = p_match.group(1)
        parts: list[str] = []
        for t_match in re.finditer(r"<w:t\b[^>]*>(.*?)</w:t>", body, flags=re.S):
            parts.append(_unescape_xml(t_match.group(1)))
        # <w:br/> dan <w:tab/> jadi pemisah
        if re.search(r"<w:(br|tab)\b", body) and not parts:
            parts.append("")
        paragraphs.append("".join(parts))

    lines = "\n".join(paragraphs).split("\n")
    return lines, warns


def _unescape_xml(s: str) -> str:
    return (
        s.replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
        .replace("&apos;", "'")
        .replace("&amp;", "&")
    )


_TEX_STRIP_CMDS = re.compile(
    r"\\(?:cite[a-z]*|ref|label|footnote|url|href|includegraphics|"
    r"bibliography|bibliographystyle|usepackage|documentclass|pagestyle|"
    r"setlength|geometry|newcommand|renewcommand|graphicspath|caption\*?)"
    r"\s*(?:\[[^\]]*\])?\s*(?:\{[^{}]*\}){0,3}",
    re.I,
)


def _tex_text(raw: str) -> str:
    """,.tex -> teks kasar. Cukup baik untuk lint; bukan parser penuh."""
    txt = raw
    # hapus komentar (bukan \%)
    txt = re.sub(r"(?<!\\)%.*$", "", txt, flags=re.M)
    # blok matematika -> placeholder
    txt = re.sub(r"\$\$.*?\$\$", " [RUMUS] ", txt, flags=re.S)
    txt = re.sub(r"\$[^$]*\$", " [RUMUS] ", txt, flags=re.S)
    txt = re.sub(r"\\begin\{(equation|align|eqnarray|gather)\*?\}.*?"
                 r"\\end\{\1\*?\}", " [RUMUS] ", txt, flags=re.S)
    # perintah umum yang membawa argumen teks -> ambil argumennya
    txt = re.sub(r"\\(?:section|subsection|subsubsection|chapter|paragraph|"
                 r"textbf|textit|emph|underline|text|title|author|"
                 r"caption)\*?\{([^{}]*)\}", r"\1", txt)
    txt = _TEX_STRIP_CMDS.sub("", txt)
    # blok yang tidak boleh dilint
    txt = re.sub(r"\\begin\{(table|figure|tabular|lstlisting|verbatim|"
                 r"algorithm)\*?\}.*?\\end\{\1\*?\}", " [BLOK] ", txt,
                 flags=re.S)
    # sisa perintah
    txt = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?", "", txt)
    txt = txt.replace("{", "").replace("}", "")
    # rapikan
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt


_CODE_FENCE = re.compile(r"^```.*?^```", re.M | re.S)


def load(path: str | Path) -> Document:
    """Muat dokumen dari path. Mendukung .txt .md .markdown .tex .docx."""
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"file tidak ditemukan: {p}")

    suffix = p.suffix.lower()
    warns: list[str] = []

    if suffix == ".docx":
        lines, warns = _docx_lines(p)
        fmt = "docx"
    elif suffix in (".tex", ".latex"):
        lines = _tex_text(_read_text(p)).split("\n")
        fmt = "tex"
    elif suffix in (".md", ".markdown"):
        raw = _read_text(p)
        # ganti blok kode dengan penanda agar tidak dilint sebagai prosa
        raw = _CODE_FENCE.sub("[KODE]", raw)
        lines = raw.split("\n")
        fmt = "md"
    else:
        lines = _read_text(p).split("\n")
        fmt = "txt"

    doc = Document(path=p, fmt=fmt, lines=lines, warnings=warns)

    # paragraf: pisahkan pada baris kosong
    para_buf: list[str] = []
    para_line = 1
    para_idx = 0
    sent_idx = 0

    def flush(line_no: int) -> None:
        nonlocal para_buf, para_idx, sent_idx, para_line
        if not para_buf:
            return
        body = "\n".join(para_buf).strip()
        para_buf = []
        if not body:
            return
        para = Paragraph(text=body, line=para_line, index=para_idx)
        sents = split_sentences(body, para_line, para_idx, sent_idx)
        sent_idx += len(sents)
        para.sentences = sents
        doc.paragraphs.append(para)
        doc.sentences.extend(sents)
        para_idx += 1

    for i, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            flush(i)
            continue
        if not para_buf:
            para_line = i
        # heading markdown tidak dianggap bagian paragraf prosa
        if fmt == "md" and re.match(r"^#{1,6}\s", stripped):
            flush(i)
            continue
        if fmt == "md" and re.match(r"^([-*+]|\d+\.)\s", stripped):
            flush(i)
            para_buf.append(stripped)
            flush(i + 1)
            continue
        if stripped == "[KODE]":
            flush(i)
            continue
        para_buf.append(stripped)
    flush(len(lines) + 1)

    return doc


# --------------------------------------------------------------------------
# Helper teks
# --------------------------------------------------------------------------

_CJK = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")


def has_cjk(text: str) -> bool:
    return bool(_CJK.search(text))


def strip_markdown_links(text: str) -> str:
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)