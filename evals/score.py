#!/usr/bin/env python3
"""score.py -- eval: apakah perkakas membedakan naskah manusia dari naskah mesin.

Setiap pasangan di evals/pairs/<nama>/ berisi:
    manusia.md   tulisan akademik sungguhan (dari jurnal/koran ilmiah)
    mesin.md     versi yang dihasilkan model dari prompt yang sama

Metrik yang diharapkan bergerak ke arah benar:

    skor slop        mesin > manusia
    klaim UNVERIFIED mesin > manusia
    error lint       mesin > manusia

Jalankan:
    python evals/score.py
    python evals/score.py --json
    python evals/score.py --pairs evals/pairs --fail-under 0.8
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "nulis-id" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import engine              # noqa: E402
import rules_id            # noqa: E402,F401
import slop_scan           # noqa: E402
import specificity_gate    # noqa: E402
import textio              # noqa: E402


def measure(path: Path) -> dict:
    doc = textio.load(path)
    findings = engine.run(doc, stage="revise")
    counts = {"ERROR": 0, "WARN": 0, "INFO": 0}
    for f in findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    cat = slop_scan.load_catalog()
    slop = slop_scan.scan(doc, cat)
    spec = specificity_gate.scan(doc)
    return {
        "file": path.name,
        "words": doc.word_count,
        "errors": counts["ERROR"],
        "warns": counts["WARN"],
        "slop_score": slop["score"],
        "slop_band": slop["band"],
        "unverified": spec["unverified"],
        "claim_sentences": spec["claim_sentences"],
        "unverified_ratio": spec["unverified_ratio"],
        "verdict": spec["verdict"],
    }


def evaluate_pair(pair_dir: Path) -> dict | None:
    human = next(iter(pair_dir.glob("manusia.*")), None)
    machine = next(iter(pair_dir.glob("mesin.*")), None)
    if not human or not machine:
        return None

    h = measure(human)
    m = measure(machine)

    checks = {
        "slop": m["slop_score"] > h["slop_score"],
        "unverified": m["unverified"] >= h["unverified"],
        "errors": m["errors"] >= h["errors"],
    }
    passed = sum(checks.values())
    return {
        "pair": pair_dir.name,
        "human": h,
        "machine": m,
        "checks": checks,
        "passed": passed,
        "total": len(checks),
        "all_pass": passed == len(checks),
        "slop_delta": round(m["slop_score"] - h["slop_score"], 1),
    }


def render(results: list[dict]) -> str:
    out = []
    out.append("=" * 84)
    out.append("  EVAL: diskriminasi manusia vs mesin")
    out.append("=" * 84)
    out.append("")
    out.append(f"{'PASANGAN':<18} {'SLOP mns':>9} {'mesin':>7} {'Δ':>7}  "
               f"{'UNVER':>6}  {'ERR':>5}  HASIL")
    out.append("-" * 84)

    total_pass = 0
    total_checks = 0
    for r in results:
        h, m = r["human"], r["machine"]
        mark = "OK" if r["all_pass"] else f"{r['passed']}/{r['total']}"
        out.append(
            f"{r['pair']:<18} {h['slop_score']:>9.1f} {m['slop_score']:>7.1f} "
            f"{r['slop_delta']:>+7.1f}  "
            f"{h['unverified']:>2}/{m['unverified']:<3}  "
            f"{h['errors']:>2}/{m['errors']:<2}  {mark}"
        )
        total_pass += r["passed"]
        total_checks += r["total"]

    out.append("-" * 84)
    out.append(f"  {total_pass}/{total_checks} cek lolos "
               f"({total_pass / max(1, total_checks) * 100:.0f}%)")
    out.append("")
    out.append("  Catatan: 'UNVER' dan 'ERR' ditulis manusia/mesin.")
    out.append("  Yang diharapkan: angka mesin >= manusia.")
    return "\n".join(out)


def main(argv=None) -> int:
    engine.guard_stdout()
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pairs", default=str(ROOT / "evals" / "pairs"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-under", type=float, default=0.0,
                    help="exit 2 bila rasio lolos di bawah ini (0..1)")
    args = ap.parse_args(argv)

    root = Path(args.pairs)
    if not root.is_dir():
        print(f"folder pasangan tidak ada: {root}", file=sys.stderr)
        return 2

    results = []
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        r = evaluate_pair(d)
        if r:
            results.append(r)

    if not results:
        print("tidak ada pasangan yang bisa dievaluasi.", file=sys.stderr)
        print("setiap subfolder butuh manusia.* dan mesin.*", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(render(results))

    passed = sum(r["passed"] for r in results)
    checks = sum(r["total"] for r in results)
    ratio = passed / max(1, checks)
    if args.fail_under > 0 and ratio < args.fail_under:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())