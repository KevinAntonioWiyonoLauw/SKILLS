#!/usr/bin/env python3
"""score_ui.py -- buktikan pemindai benar-benar memisahkan mesin dari manusia.

Untuk setiap pasangan di evals/ui/<topik>/:
    mesin.html   ditulis sengaja melanggar katalog
    manusia.html ditulis dengan aturan dipegang

Yang diharapkan: skor mesin JAUH lebih tinggi dari manusia. Kalau suatu saat
aturan dilonggarkan sampai pemindai buta, eval ini gagal dan itu terlihat.

Pemakaian:
    python evals/score_ui.py
    python evals/score_ui.py --min-gap 20
    python evals/score_ui.py --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS = ROOT / "skills" / "frontend-taste" / "scripts"


def _load(name: str, path: Path):
    """Muat modul dari path dengan nama unik.

    `slop_scan` juga dipakai skill nulis-id. Mengimpornya lewat sys.path akan
    saling menimpa kalau keduanya dijalankan dalam satu proses (mis. saat
    seluruh uji dijalankan). Nama unik mencegah tabrakan itu.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


rules_ui = _load("rules_ui_fe_eval", _SCRIPTS / "rules_ui.py")
sys.modules["rules_ui"] = rules_ui
slop_scan = _load("slop_scan_fe_eval", _SCRIPTS / "slop_scan.py")

PAIRS_DIR = Path(__file__).resolve().parent / "ui"

# Selisih minimum skor mesin terhadap manusia. Di bawah ini dianggap gagal:
# berarti pemindai tidak lagi membedakan keduanya.
DEFAULT_MIN_GAP = 15.0

# Batas atas skor untuk versi manusia. Di atas ini, contoh "manusia" sendiri
# masih terlalu berbau template dan perlu diperbaiki.
MAX_HUMAN_SCORE = 15.0


def discover_pairs() -> list[Path]:
    if not PAIRS_DIR.is_dir():
        return []
    return sorted((p for p in PAIRS_DIR.iterdir()
                   if p.is_dir() and (p / "mesin.html").exists()
                   and (p / "manusia.html").exists()),
                  key=lambda p: p.name)


def score_file(path: Path) -> dict:
    return slop_scan.scan(path)


def run(min_gap: float) -> dict:
    pairs = discover_pairs()
    if not pairs:
        return {"ok": False, "error": f"tidak ada pasangan di {PAIRS_DIR}",
                "rows": []}

    rows = []
    for d in pairs:
        machine = score_file(d / "mesin.html")
        human = score_file(d / "manusia.html")
        gap = round(machine["score"] - human["score"], 1)

        checks = {
            "mesin > manusia": machine["score"] > human["score"],
            f"selisih >= {min_gap:g}": gap >= min_gap,
            f"manusia <= {MAX_HUMAN_SCORE:g}": human["score"] <= MAX_HUMAN_SCORE,
        }
        rows.append({
            "pair": d.name,
            "mesin": machine["score"],
            "manusia": human["score"],
            "gap": gap,
            "mesin_band": machine["band"],
            "manusia_band": human["band"],
            "mesin_top": [f["id"] for f in machine["findings"][:5]],
            "manusia_top": [f["id"] for f in human["findings"][:5]],
            "checks": checks,
            "ok": all(checks.values()),
        })

    passed = sum(1 for r in rows if r["ok"])
    total_checks = sum(len(r["checks"]) for r in rows)
    passed_checks = sum(sum(1 for v in r["checks"].values() if v)
                        for r in rows)

    return {
        "ok": passed == len(rows),
        "rows": rows,
        "pairs": len(rows),
        "pairs_passed": passed,
        "checks": total_checks,
        "checks_passed": passed_checks,
        "min_gap": min_gap,
    }


def print_report(res: dict) -> None:
    if res.get("error"):
        print(f"! {res['error']}", file=sys.stderr)
        return

    print("=" * 84)
    print("  EVAL: diskriminasi UI mesin vs manusia")
    print("=" * 84)
    print()
    print(f"  {'PASANGAN':<16} {'MESIN':>7} {'MANUSIA':>8} {'SELISIH':>8}  HASIL")
    print("  " + "-" * 80)
    for r in res["rows"]:
        mark = "OK" if r["ok"] else "GAGAL"
        print(f"  {r['pair']:<16} {r['mesin']:>7.1f} {r['manusia']:>8.1f} "
              f"{r['gap']:>+8.1f}  {mark}")
    print()
    print(f"  {res['checks_passed']}/{res['checks']} cek lolos "
          f"({res['checks_passed'] / res['checks'] * 100:.0f}%)")

    failures = [r for r in res["rows"] if not r["ok"]]
    if failures:
        print()
        print("  Yang gagal:")
        for r in failures:
            bad = [k for k, v in r["checks"].items() if not v]
            print(f"    {r['pair']}: {', '.join(bad)}")
            print(f"      mesin   : {r['mesin_band']} "
                  f"({', '.join(r['mesin_top']) or '—'})")
            print(f"      manusia : {r['manusia_band']} "
                  f"({', '.join(r['manusia_top']) or '—'})")

    print()
    print("  Yang diharapkan: skor mesin jauh lebih tinggi, dan versi manusia")
    print("  sendiri tetap di bawah ambang bersih.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min-gap", type=float, default=DEFAULT_MIN_GAP,
                    help=f"selisih minimum (default {DEFAULT_MIN_GAP:g})")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    res = run(args.min_gap)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print_report(res)

    return 0 if res["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
