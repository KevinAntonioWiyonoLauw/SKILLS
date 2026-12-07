#!/usr/bin/env python3
"""terminology_ledger.py -- buku istilah terkunci per naskah.

Menjaga satu istilah dipakai konsisten dari abstrak sampai lampiran:
satu bentuk baku, varian yang ditoleransi, dan bentuk terlarang.

Pemakaian:
    python terminology_ledger.py init  --ledger istilah.json
    python terminology_ledger.py scan  naskah.docx --ledger istilah.json
    python terminology_ledger.py add   --ledger istilah.json \
        --term "cache" --variant "memori singgahan" --forbidden "cache memory" \
        --note "pakai bentuk Inggris; sudah lazim di literatur"
    python terminology_ledger.py check naskah.docx --ledger istilah.json
    python terminology_ledger.py list  --ledger istilah.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import engine   # noqa: E402
import textio   # noqa: E402

DEFAULT = Path("istilah.json")


# --------------------------------------------------------------------------
# Penyimpanan
# --------------------------------------------------------------------------


def load_ledger(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "terms": []}
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    data.setdefault("version", 1)
    data.setdefault("terms", [])
    return data


def save_ledger(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                    encoding="utf-8")


def find_term(data: dict, term: str) -> dict | None:
    low = term.strip().lower()
    for t in data["terms"]:
        if t["term"].strip().lower() == low:
            return t
    return None


# --------------------------------------------------------------------------
# Perintah
# --------------------------------------------------------------------------


def cmd_init(args) -> int:
    p = Path(args.ledger)
    if p.exists() and not args.force:
        print(f"! sudah ada: {p} (pakai --force untuk menimpa)")
        return 1
    save_ledger(p, {"version": 1, "terms": []})
    print(f"dibuat: {p}")
    return 0


def cmd_add(args) -> int:
    p = Path(args.ledger)
    data = load_ledger(p)
    t = find_term(data, args.term)
    if t is None:
        t = {"term": args.term.strip(), "locked": True,
             "variants": [], "forbidden": [], "note": ""}
        data["terms"].append(t)
    if args.variant:
        for v in args.variant:
            if v not in t["variants"]:
                t["variants"].append(v)
    if args.forbidden:
        for v in args.forbidden:
            if v not in t["forbidden"]:
                t["forbidden"].append(v)
    if args.note:
        t["note"] = args.note
    if args.unlock:
        t["locked"] = False
    save_ledger(p, data)
    print(f"tersimpan: {t['term']} "
          f"(varian {len(t['variants'])}, terlarang {len(t['forbidden'])})")
    return 0


def cmd_list(args) -> int:
    data = load_ledger(Path(args.ledger))
    if not data["terms"]:
        print("ledger kosong.")
        return 0
    for t in sorted(data["terms"], key=lambda x: x["term"].lower()):
        flag = "LOCK" if t.get("locked", True) else "free"
        print(f"[{flag}] {t['term']}")
        if t["variants"]:
            print(f"       varian    : {', '.join(t['variants'])}")
        if t["forbidden"]:
            print(f"       terlarang : {', '.join(t['forbidden'])}")
        if t["note"]:
            print(f"       catatan   : {t['note']}")
    return 0


def cmd_scan(args) -> int:
    """Usulkan istilah dari naskah: akronim, kata asing, gabungan berhubung."""
    doc = textio.load(args.manuscript)
    data = load_ledger(Path(args.ledger))
    known = {t["term"].lower() for t in data["terms"]}

    akronim: Counter[str] = Counter()
    for s in doc.sentences:
        for m in re.finditer(r"\b([A-Z]{2,6})\b", s.text):
            akronim[m.group(1)] += 1

    hubung: Counter[str] = Counter()
    for s in doc.sentences:
        for m in re.finditer(r"\b(\w{3,}-\w{3,})\b", s.text):
            hubung[m.group(1).lower()] += 1

    kandidat = []
    for tok, n in akronim.most_common():
        if n >= 2 and tok.lower() not in known:
            kandidat.append(("akronim", tok, n))
    for tok, n in hubung.most_common():
        if n >= 2 and tok not in known:
            kandidat.append(("gabungan", tok, n))

    if not kandidat:
        print("tidak ada kandidat baru.")
        return 0

    print(f"{'JENIS':<10} {'N':>3}  ISTILAH")
    for kind, tok, n in kandidat[:40]:
        print(f"{kind:<10} {n:>3}  {tok}")
    print()
    print("kunci dengan: python terminology_ledger.py add "
          f"--ledger {args.ledger} --term \"...\" --variant \"...\"")
    return 0


def cmd_check(args) -> int:
    doc = textio.load(args.manuscript)
    data = load_ledger(Path(args.ledger))
    if not data["terms"]:
        print("ledger kosong; tidak ada yang diperiksa.")
        return 0

    text = doc.text
    problems: list[str] = []
    worst = 0

    for t in data["terms"]:
        if not t.get("locked", True):
            continue
        base = t["term"]
        hits: list[tuple[str, int]] = []

        def count(phrase: str) -> int:
            return len(re.findall(
                r"(?<![A-Za-zÀ-ÿ])" + re.escape(phrase) + r"(?![A-Za-zÀ-ÿ])",
                text, re.I))

        n_base = count(base)
        for v in t["variants"]:
            n = count(v)
            if n:
                hits.append((v, n))
        for v in t["forbidden"]:
            n = count(v)
            if n:
                hits.append((v, n))
                problems.append(f'  ERROR  "{v}" terlarang; pakai "{base}" '
                                f"({n}x)")
                worst = max(worst, 2)

        if t["variants"] and hits:
            varian_dipakai = [(v, n) for v, n in hits
                              if v in t["variants"]]
            if varian_dipakai and n_base:
                detail = ", ".join(f'"{v}"x{n}' for v, n in varian_dipakai)
                problems.append(
                    f'  WARN   "{base}" dipakai {n_base}x tetapi varian juga '
                    f"muncul: {detail}")
                worst = max(worst, 1)

    if not problems:
        print(f"konsisten: {len(data['terms'])} istilah terkunci, "
              f"tidak ada penyimpangan.")
        return 0

    print(f"== istilah {Path(args.manuscript).name}")
    for p in problems:
        print(p)
    return worst


# --------------------------------------------------------------------------


def main(argv=None) -> int:
    engine.guard_stdout()
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", default=str(DEFAULT))
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="buat ledger baru")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_init)

    p = sub.add_parser("add", help="kunci satu istilah")
    p.add_argument("--term", required=True)
    p.add_argument("--variant", action="append", default=[])
    p.add_argument("--forbidden", action="append", default=[])
    p.add_argument("--note", default="")
    p.add_argument("--unlock", action="store_true")
    p.set_defaults(fn=cmd_add)

    p = sub.add_parser("list", help="tampilkan ledger")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("scan", help="usulkan istilah dari naskah")
    p.add_argument("manuscript")
    p.set_defaults(fn=cmd_scan)

    p = sub.add_parser("check", help="periksa konsistensi naskah")
    p.add_argument("manuscript")
    p.set_defaults(fn=cmd_check)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())