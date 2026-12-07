#!/usr/bin/env python3
"""manuscript_check.py -- orkestrator: lint + slop + specificity dalam satu laporan.

Menghasilkan ringkasan per berkas dan, bila lolos, sebuah *receipt* JSON
bertanda tangan SHA-256. Receipt itu syarat untuk docx_track_changes.py --
tanpa receipt PASS yang hash-nya cocok, tidak ada tulisan ke .docx.

Pemakaian:
    python manuscript_check.py naskah.docx
    python manuscript_check.py bab1.md bab2.md --stage final
    python manuscript_check.py draf/ --json --out laporan.json
    python manuscript_check.py naskah.docx --receipt-out receipt.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import engine              # noqa: E402
import rules_id            # noqa: E402,F401
import slop_scan           # noqa: E402
import specificity_gate    # noqa: E402
import textio              # noqa: E402

SUPPORTED = {".txt", ".md", ".markdown", ".tex", ".latex", ".docx"}


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if (f.is_file() and f.suffix.lower() in SUPPORTED
                        and not any(part.startswith(".") for part in f.parts)):
                    out.append(f)
        elif p.is_file():
            out.append(p)
    return out


def assess(path: Path, stage: str, slop_max: float,
           strict_info: bool) -> dict:
    doc = textio.load(path)

    findings = engine.run(doc, stage=stage, lang="id")
    rep = engine.Report(findings, doc, stage)
    counts = rep.counts()

    cat = slop_scan.load_catalog()
    slop = slop_scan.scan(doc, cat)

    spec = specificity_gate.scan(doc)

    blocking = counts["ERROR"] + counts["WARN"]
    if strict_info:
        blocking += counts["INFO"]

    reasons: list[str] = []
    if counts["ERROR"]:
        reasons.append(f"{counts['ERROR']} error lint")
    if counts["WARN"]:
        reasons.append(f"{counts['WARN']} peringatan lint")
    if strict_info and counts["INFO"]:
        reasons.append(f"{counts['INFO']} info lint (mode ketat)")
    if slop["score"] > slop_max:
        reasons.append(f"skor slop {slop['score']:.1f} > {slop_max}")
    if spec["verdict"] != "PASS":
        reasons.append(f"{spec['unverified']} klaim tanpa rujukan")

    status = "PASS" if not reasons else "FAIL"

    return {
        "file": str(path.resolve()),
        "name": path.name,
        "format": doc.fmt,
        "sha256": sha256_of(path),
        "stage": stage,
        "status": status,
        "reasons": reasons,
        "words": doc.word_count,
        "lint": {
            "counts": counts,
            "categories": rep.by_category(),
            "top_codes": _top_codes(findings),
        },
        "slop": {
            "score": slop["score"],
            "band": slop["band"],
            "raw_hits": slop["raw_hits"],
            "per_1000_words": slop["per_1000_words"],
            "worst_paragraphs": slop["worst_paragraphs"][:3],
        },
        "specificity": {
            "verdict": spec["verdict"],
            "unverified": spec["unverified"],
            "claim_sentences": spec["claim_sentences"],
            "ratio": spec["unverified_ratio"],
        },
        "_findings": findings,
        "_spec_items": spec["items"],
    }


def _top_codes(findings) -> list[dict]:
    from collections import Counter
    c = Counter(f.code for f in findings)
    return [{"code": k, "n": v} for k, v in c.most_common(6)]


def render(results: list[dict], verbose: bool) -> str:
    out: list[str] = []
    out.append("=" * 78)
    out.append("  PEMERIKSAAN NASKAH")
    out.append("=" * 78)
    for r in results:
        mark = "PASS" if r["status"] == "PASS" else "FAIL"
        out.append("")
        out.append(f"[{mark}] {r['name']}   ({r['format']}, {r['words']} kata)")
        if r["reasons"]:
            out.append("        alasan: " + "; ".join(r["reasons"]))
        c = r["lint"]["counts"]
        out.append(f"        lint     : {c['ERROR']} error - {c['WARN']} warn "
                   f"- {c['INFO']} info")
        out.append(f"        slop     : {r['slop']['score']:.1f}/100 "
                   f"[{r['slop']['band']}] "
                   f"({r['slop']['raw_hits']} kemunculan)")
        out.append(f"        klaim    : {r['specificity']['verdict']} "
                   f"-- {r['specificity']['unverified']} tanpa rujukan dari "
                   f"{r['specificity']['claim_sentences']} kalimat berklaim")
        top = ", ".join(f"{t['code']}x{t['n']}" for t in r["lint"]["top_codes"])
        if top:
            out.append(f"        tersering: {top}")

        if verbose and r["_findings"]:
            out.append("")
            for f in r["_findings"][:40]:
                out.append(f"        {f.code} {f.severity:<5} "
                           f"{f.line}:{f.col:<5} {f.message}")
        if verbose and r["_spec_items"]:
            out.append("")
            for it in r["_spec_items"]:
                out.append(f"        UNVERIFIED {it['line']}:{it['col']:<5} "
                           f"[{'+'.join(it['claim_types'])}] "
                           f"{it['sentence'][:64]}")

    total = len(results)
    passed = sum(1 for r in results if r["status"] == "PASS")
    out.append("")
    out.append("-" * 78)
    out.append(f"  {passed}/{total} berkas lolos")
    return "\n".join(out)


def make_receipt(results: list[dict], stage: str,
                 slop_max: float) -> dict:
    all_pass = all(r["status"] == "PASS" for r in results)
    return {
        "version": 1,
        "tool": "manuscript_check.py",
        "generated": datetime.now(timezone.utc).isoformat(),
        "stage": stage,
        "slop_max": slop_max,
        "status": "PASS" if all_pass else "FAIL",
        "files": [
            {
                "file": r["file"],
                "sha256": r["sha256"],
                "status": r["status"],
                "lint": r["lint"]["counts"],
                "slop_score": r["slop"]["score"],
                "specificity": r["specificity"]["verdict"],
            }
            for r in results
        ],
    }


def main(argv=None) -> int:
    engine.guard_stdout()
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--stage", choices=("draft", "revise", "final"),
                    default="revise")
    ap.add_argument("--slop-max", type=float, default=25.0,
                    help="ambang skor slop yang ditoleransi (default 25)")
    ap.add_argument("--strict-info", action="store_true",
                    help="hitung temuan INFO sebagai penghalang")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default="", help="tulis laporan JSON ke berkas")
    ap.add_argument("--receipt-out", default="",
                    help="tulis receipt verifikasi ke berkas")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args(argv)

    files = collect(args.paths)
    if not files:
        print("tidak ada berkas yang bisa diperiksa.", file=sys.stderr)
        return 2

    results = [assess(f, args.stage, args.slop_max, args.strict_info)
               for f in files]

    if args.json:
        clean = [{k: v for k, v in r.items() if not k.startswith("_")}
                 for r in results]
        payload = json.dumps(clean if len(clean) > 1 else clean[0],
                             ensure_ascii=False, indent=2)
        print(payload)
        if args.out:
            Path(args.out).write_text(payload, encoding="utf-8")
    else:
        print(render(results, args.verbose))
        if args.out:
            clean = [{k: v for k, v in r.items() if not k.startswith("_")}
                     for r in results]
            Path(args.out).write_text(
                json.dumps(clean, ensure_ascii=False, indent=2),
                encoding="utf-8")

    if args.receipt_out:
        rc = make_receipt(results, args.stage, args.slop_max)
        Path(args.receipt_out).write_text(
            json.dumps(rc, ensure_ascii=False, indent=2), encoding="utf-8")
        if not args.json:
            print(f"\nreceipt: {args.receipt_out} [{rc['status']}]")

    return 0 if all(r["status"] == "PASS" for r in results) else 2


if __name__ == "__main__":
    raise SystemExit(main())