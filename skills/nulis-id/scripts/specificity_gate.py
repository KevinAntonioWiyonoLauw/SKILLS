#!/usr/bin/env python3
"""specificity_gate.py -- gerbang klaim: klaim tanpa rujukan ditandai UNVERIFIED.

Ini gate utama. Semua teks terasa mesin karena satu sebab: klaimnya tidak
punya rujukan. Kalimat dengan superlatif, kausalitas, atau generalisasi
wajib membawa angka + satuan, sitasi, rujukan tabel/gambar, atau penanda
eksplisit bahwa itu pendapat penulis.

Pemakaian:
    python specificity_gate.py naskah.docx
    python specificity_gate.py bab1.md --json
    python specificity_gate.py naskah.md --allow     # laporan saja, exit 0
    python specificity_gate.py naskah.md --explain   # tunjukkan cara meloloskan

Marka opt-out yang diterima di dalam kalimat:
    [penulis]   klaim penulis, bukan klaim empiris
    [opini]     sama
    [asumsi]    asumsi eksplisit
    [dugaan]    hipotesis
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import engine   # noqa: E402
import textio   # noqa: E402

# --------------------------------------------------------------------------
# Klasifikasi klaim
# --------------------------------------------------------------------------

CLAIM_PATTERNS: list[tuple[str, str, str]] = [
    (
        "superlatif",
        r"\b(paling|terbesar|tertinggi|terendah|terbaik|terburuk|tercepat|"
        r"terakurat|terdepan|terkemuka|terpenting|terluas|terbanyak)\b",
        "klaim peringkat ekstrem",
    ),
    (
        "komparatif",
        r"\b(lebih\s+\w+\s+(?:daripada|dibanding)|dibandingkan\s+dengan|"
        r"dibanding\b|sebanding\s+dengan)\b",
        "klaim perbandingan",
    ),
    (
        "kausal",
        r"\b(menyebabkan|mengakibatkan|berdampak\s+(?:pada|terhadap)|"
        r"disebabkan\s+oleh|berpengaruh\s+(?:signifikan|nyata|besar)|"
        r"mendorong\s+terjadinya|memengaruhi\s+secara)\b",
        "klaim sebab-akibat",
    ),
    (
        "kebaruan",
        r"\b(pertama\s+kali|belum\s+pernah|belum\s+ada|satu-satunya|"
        r"novel|new|state[- ]of[- ]the[- ]art|terobosan)\b",
        "klaim kebaruan",
    ),
    (
        "generalisasi",
        r"\b(semua|seluruh|setiap|selalu|tidak\s+pernah|mayoritas|"
        r"kebanyakan|hampir\s+semua|secara\s+umum)\b",
        "klaim generalisasi",
    ),
    (
        "efektivitas",
        r"\b(efektif|efisien|optimal|signifikan|akurat|handal|andal|"
        r"unggul|superior|lebih\s+baik)\b",
        "klaim mutu tanpa ukuran",
    ),
    (
        "kuantitatif",
        r"\b(?:naik|turun|meningkat|menurun|mencapai|sebesar|sebanyak|"
        r"menyumbang|menyumbangkan|berkontribusi)\b[^.]{0,40}\d",
        "klaim kuantitatif",
    ),
    (
        "evaluatif",
        r"\b(menunjukkan|membuktikan|menandakan|menegaskan|"
        r"mengindikasikan|mengonfirmasi|memperlihatkan)\s+bahwa\b",
        "klaim hasil",
    ),
    (
        "negasi-mutu",
        r"\b(tidaklah|bukanlah)\b",
        "klaim penilaian",
    ),
]

CLAIM_COMPILED = [(name, re.compile(pat, re.I), note)
                  for name, pat, note in CLAIM_PATTERNS]

# --------------------------------------------------------------------------
# Bukti yang meloloskan
# --------------------------------------------------------------------------

EVIDENCE: list[tuple[str, str]] = [
    ("angka+satuan", r"\d+(?:[.,]\d+)?\s*(?:%|persen|kali|kata|orang|"
                     r"responden|data|sampel|unit|detik|menit|jam|hari|"
                     r"tahun|bulan|ms|MB|GB|KB|mm|cm|m|km|kg|g|°C|lux|dB|"
                     r"piksel|bp|poin|skor|indeks)"),
    ("sitasi", r"\(\s*[A-ZÀ-Ý][^()]{1,80}?\d{4}[a-z]?\s*\)|"
               r"\(\s*\d{4}\s*\)|"
               r"\[\d+(?:\s*[,–-]\s*\d+)*\]|"
               r"\b[A-ZÀ-Ý]\w+\s+et\s+al\.,?\s*\d{4}"),
    ("rujukan-naskah", r"\b(?:Tabel|Gambar|Grafik|Lampiran|Persamaan|"
                       r"Subbab|Bab)\s+\d"),
    ("opt-out", r"\[(?:penulis|opini|asumsi|dugaan|hipotesis)\]"),
]

EVIDENCE_COMPILED = [(name, re.compile(pat, re.I)) for name, pat in EVIDENCE]

# Klaim peringkat/kebaruan menuntut bukti di kalimatnya sendiri; tidak boleh
# meminjam dari kalimat tetangga. Klaim lain boleh.
NEEDS_DIRECT_EVIDENCE = frozenset({"superlatif", "komparatif", "kebaruan"})

# Kalimat yang bukan klaim sama sekali
NON_CLAIM = re.compile(
    r"^\s*(?:\d+[.)]\s*)?(?:[A-Z][a-z]+\s+){0,4}(?:ini|berikut|tersebut)\s+"
    r"(?:adalah|merupakan)\s+(?:tabel|gambar|bagan|daftar|persamaan)",
    re.I,
)


@dataclass
class Unverified:
    line: int
    col: int
    claim_types: list[str]
    missing: str
    sentence: str
    paragraph: int

    def as_dict(self) -> dict:
        return {
            "line": self.line, "col": self.col,
            "claim_types": self.claim_types, "missing": self.missing,
            "sentence": self.sentence, "paragraph": self.paragraph,
        }


def evidence_found(text: str) -> set[str]:
    found = set()
    for name, rx in EVIDENCE_COMPILED:
        if rx.search(text):
            found.add(name)
    return found


def scan(doc: textio.Document) -> dict:
    per_para: dict[int, list] = {}
    results: list[Unverified] = []
    claim_sentences = 0

    for s in doc.sentences:
        if NON_CLAIM.search(s.text):
            continue
        types: list[str] = []
        for name, rx, _note in CLAIM_COMPILED:
            if rx.search(s.text):
                types.append(name)
        if not types:
            continue
        claim_sentences += 1

        ev = evidence_found(s.text)
        if ev:
            per_para.setdefault(s.para_index, []).append(s.index)
            continue

        # Klaim peringkat ("paling", "ter-") wajib membawa bukti di kalimatnya
        # sendiri. Klaim jenis lain boleh meminjam konteks dari tetangga
        # terdekat dalam paragraf yang sama:
        #   · kalimat sebelumnya — sitasi atau rujukan tabel/gambar
        #   · kalimat sesudahnya — angka + satuan, sitasi, atau rujukan naskah
        if not (NEEDS_DIRECT_EVIDENCE & set(types)):
            prev = next((t for t in doc.sentences
                         if t.para_index == s.para_index
                         and t.index == s.index - 1), None)
            nxt = next((t for t in doc.sentences
                        if t.para_index == s.para_index
                        and t.index == s.index + 1), None)
            borrowed: set[str] = set()
            if prev is not None:
                borrowed |= evidence_found(prev.text) & {"sitasi",
                                                        "rujukan-naskah"}
            if nxt is not None:
                borrowed |= evidence_found(nxt.text)
            if borrowed:
                per_para.setdefault(s.para_index, []).append(s.index)
                continue

        missing = "angka + satuan, sitasi, rujukan tabel/gambar, " \
                  "atau penanda [penulis]/[asumsi]"
        results.append(Unverified(
            line=s.line, col=s.col, claim_types=types, missing=missing,
            sentence=s.text, paragraph=s.para_index,
        ))

    total_claims = max(1, claim_sentences)
    unverified_ratio = len(results) / total_claims

    return {
        "file": str(doc.path),
        "words": doc.word_count,
        "claim_sentences": claim_sentences,
        "total_sentences": len(doc.sentences),
        "unverified": len(results),
        "unverified_ratio": round(unverified_ratio, 3),
        "verdict": ("PASS" if not results else "UNVERIFIED"),
        "items": [u.as_dict() for u in results],
    }


def render(res: dict, explain: bool = False) -> str:
    out = []
    out.append(f"== specificity {Path(res['file']).name}")
    out.append(f"   {res['words']} kata · {res['total_sentences']} kalimat · "
               f"{res['claim_sentences']} kalimat berklaim")
    out.append("")
    if res["verdict"] == "PASS":
        out.append("   PASS — semua klaim membawa rujukan.")
    else:
        out.append(f"   {res['unverified']} klaim tanpa rujukan "
                   f"({res['unverified_ratio']*100:.0f}% dari kalimat berklaim)")
        out.append("")
        for it in res["items"]:
            out.append(f"   {it['line']}:{it['col']:<5} "
                       f"[{'+'.join(it['claim_types'])}]")
            out.append(f"      “{_clip(it['sentence'], 96)}”")
        if explain:
            out.append("")
            out.append("   cara meloloskan gate:")
            out.append("     · tambahkan angka + satuan, mis. “meningkat 23% (n=120)”")
            out.append("     · tambahkan sitasi: (Santoso, 2024) atau [12]")
            out.append("     · rujuk naskah: “lihat Tabel 3”")
            out.append("     · tanda sebagai pendapat: [penulis] / [asumsi]")
            out.append("     · batasi klaim: buang superlatif atau generalisasi")
    return "\n".join(out)


def _clip(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def main(argv=None) -> int:
    engine.guard_stdout()
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--allow", action="store_true",
                    help="selalu exit 0 (laporan saja)")
    ap.add_argument("--explain", action="store_true",
                    help="tampilkan cara meloloskan gate")
    ap.add_argument("--max-ratio", type=float, default=0.0,
                    help="ambang rasio yang ditoleransi (default 0.0)")
    args = ap.parse_args(argv)

    results = []
    worst = 0
    for raw in args.paths:
        p = Path(raw)
        if not p.exists():
            print(f"! tidak ditemukan: {p}", file=sys.stderr)
            continue
        doc = textio.load(p)
        res = scan(doc)
        results.append(res)
        if not args.allow and res["unverified_ratio"] > args.max_ratio:
            worst = 2

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0],
                         ensure_ascii=False, indent=2))
    else:
        for res in results:
            print(render(res, args.explain))
            print()
    return worst


if __name__ == "__main__":
    raise SystemExit(main())