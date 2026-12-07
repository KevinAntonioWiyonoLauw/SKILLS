#!/usr/bin/env python3
"""slop_scan.py -- skor densitas frasa khas teks mesin pada naskah Indonesia.

Bukan detektor AI. Ini pengukur kepadatan klise: frasa yang muncul karena
model menulis dari distribusi umum, bukan dari bukti spesifik.

Pemakaian:
    python slop_scan.py naskah.docx
    python slop_scan.py bab1.md --json
    python slop_scan.py naskah.md --top 5
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import engine   # noqa: E402
import textio   # noqa: E402

CATALOG = HERE.parent / "references" / "id" / "slop-katalog.json"

BANDS = [
    (15, "bersih", "tidak ada jejak klise yang berarti"),
    (35, "ringan", "beberapa klise; layak disunting"),
    (60, "sedang", "terasa mesin; perlu penulisan ulang argumentatif"),
    (85, "berat", "mayoritas kalimat berpola klise"),
    (101, "fatal", "teks mesin; bukan naskah, perlu ditulis dari nol"),
]


def load_catalog(path: Path = CATALOG) -> dict:
    if not path.exists():
        raise SystemExit(f"katalog tidak ditemukan: {path}")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def band_for(score: float) -> tuple[str, str]:
    for limit, label, note in BANDS:
        if score < limit:
            return label, note
    return "fatal", ""


def scan(doc: textio.Document, catalog: dict) -> dict:
    entries = catalog["entries"]
    full = catalog.get("scoring", {}).get("per_1000_words_full_score", 22)

    # pola per frasa, dengan batas kata
    compiled = []
    for e in entries:
        pat = re.compile(
            r"(?<![A-Za-zÀ-ÿ])" + re.escape(e["phrase"]) + r"(?![A-Za-zÀ-ÿ])",
            re.I,
        )
        compiled.append((e, pat))

    hits: list[dict] = []
    per_cat: Counter[str] = Counter()
    per_para: defaultdict[int, float] = defaultdict(float)
    weighted_total = 0.0

    low_paras = {p.index: p for p in doc.paragraphs}

    for s in doc.sentences:
        for e, pat in compiled:
            for m in pat.finditer(s.text):
                hits.append({
                    "phrase": e["phrase"],
                    "category": e["category"],
                    "weight": e["weight"],
                    "alternative": e.get("alternative", ""),
                    "line": s.line,
                    "col": s.col + m.start(),
                    "paragraph": s.para_index,
                    "excerpt": doc.text[:0] or _ctx(s.text, m.start(), m.end()),
                })
                per_cat[e["category"]] += e["weight"]
                per_para[s.para_index] += e["weight"]
                weighted_total += e["weight"]

    words = max(1, doc.word_count)
    # Pelicin: dokumen pendek (<300 kata) tidak cukup untuk menilai densitas,
    # jadi penyebutnya ditambah 300 kata sebagai prior.
    per_1000 = weighted_total / (words + 300) * 1000
    score = min(100.0, per_1000 / full * 100)
    label, note = band_for(score)

    # paragraf terpadat
    worst = []
    for idx, w in sorted(per_para.items(), key=lambda kv: -kv[1])[:8]:
        p = low_paras.get(idx)
        if not p:
            continue
        pw = max(1, len(p.text.split()))
        worst.append({
            "paragraph": idx + 1,
            "line": p.line,
            "weighted": round(w, 1),
            "per_100_words": round(w / pw * 100, 1),
            "opening": p.text[:90].replace("\n", " "),
        })

    # tic pembuka paragraf
    openers: Counter[str] = Counter()
    for p in doc.paragraphs:
        m = re.match(r"\W*(\w+(?:\s+\w+)?)", p.text)
        if m:
            openers[m.group(1).lower()] += 1
    tics = [(k, v) for k, v in openers.most_common(5)
            if v >= 3 and len(k) > 3]

    return {
        "file": str(doc.path),
        "words": doc.word_count,
        "sentences": len(doc.sentences),
        "paragraphs": len(doc.paragraphs),
        "weighted_hits": round(weighted_total, 1),
        "raw_hits": len(hits),
        "per_1000_words": round(per_1000, 2),
        "score": round(score, 1),
        "band": label,
        "band_note": note,
        "by_category": dict(per_cat.most_common()),
        "worst_paragraphs": worst,
        "opener_tics": [{"opener": k, "count": v} for k, v in tics],
        "hits": hits,
    }


def _ctx(text: str, a: int, b: int, pad: int = 28) -> str:
    lo, hi = max(0, a - pad), min(len(text), b + pad)
    s = text[lo:hi].strip()
    return ("..." if lo else "") + s + ("..." if hi < len(text) else "")


def render(res: dict, top: int = 0) -> str:
    out = []
    out.append(f"== slop {Path(res['file']).name}")
    out.append(f"   {res['words']} kata | {res['sentences']} kalimat")
    out.append("")
    out.append(f"   SKOR {res['score']:.1f}/100  [{res['band']}]")
    out.append(f"   {res['band_note']}")
    out.append(f"   {res['raw_hits']} kemunculan | bobot {res['weighted_hits']} "
               f"| {res['per_1000_words']} per 1000 kata")
    out.append("")

    if res["by_category"]:
        out.append("   per kategori (bobot):")
        for cat, w in res["by_category"].items():
            out.append(f"     {cat:<12} {w}")
        out.append("")

    if res["opener_tics"]:
        out.append("   tic pembuka paragraf:")
        for t in res["opener_tics"]:
            out.append(f'     "{t["opener"]}" x {t["count"]}')
        out.append("")

    if res["worst_paragraphs"]:
        out.append("   paragraf terpadat:")
        for p in res["worst_paragraphs"][:5]:
            out.append(f"     par.{p['paragraph']} baris {p['line']:<5} "
                       f"{p['per_100_words']:>5.1f}/100 kata  "
                       f"{p['opening'][:56]}")
        out.append("")

    shown = res["hits"] if top <= 0 else res["hits"][:top]
    if shown:
        out.append("   kemunculan:")
        for h in sorted(shown, key=lambda h: (h["line"], h["col"])):
            alt = f" -> {h['alternative']}" if h["alternative"] else ""
            out.append(f"     {h['line']}:{h['col']:<5} [{h['weight']}] "
                       f"{h['phrase']}{alt}")
    return "\n".join(out)


def main(argv=None) -> int:
    engine.guard_stdout()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--top", type=int, default=0,
                    help="batasi jumlah kemunculan yang dicetak")
    ap.add_argument("--fail-over", type=float, default=-1,
                    help="exit 2 bila skor melewati ambang ini")
    args = ap.parse_args(argv)

    catalog = load_catalog()
    results = []
    worst = 0
    for raw in args.paths:
        p = Path(raw)
        if not p.exists():
            print(f"! tidak ditemukan: {p}", file=sys.stderr)
            continue
        doc = textio.load(p)
        res = scan(doc, catalog)
        results.append(res)
        if args.fail_over >= 0 and res["score"] > args.fail_over:
            worst = max(worst, 2)

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0],
                         ensure_ascii=False, indent=2))
    else:
        for res in results:
            print(render(res, args.top))
            print()
    return worst


if __name__ == "__main__":
    raise SystemExit(main())