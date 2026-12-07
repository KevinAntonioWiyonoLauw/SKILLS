#!/usr/bin/env python3
"""slop_scan.py -- skor kepadatan pola template pada kode antarmuka.

Bukan detektor AI. Ini penghitung keputusan desain yang tidak diambil:
kelas Tailwind, tag HTML, atribut aksesibilitas, dan pasangan warna yang
sama-sama muncul di mana-mana karena model menulis dari distribusi umum.

Pemakaian:
    python slop_scan.py ../path/ke/proyek
    python slop_scan.py src --json
    python slop_scan.py src --top 5
    python slop_scan.py src --fail-over 20
    python slop_scan.py --rules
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

import rules_ui  # noqa: E402

# Skor = kepadatan temuan berbobot per 100 baris, dikali faktor.
# Faktor dipilih supaya satu halaman 200 baris dengan 5 pelanggaran berat
# jatuh di band "sedang", bukan langsung "berat".
DENSITY_FACTOR = 12.0


def iter_files(root: Path):
    """Berkas yang dipindai, urut stabil lintas platform."""
    if root.is_file():
        if root.suffix.lower() in rules_ui.SCAN_SUFFIXES:
            yield root
        return
    found = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in rules_ui.SCAN_SUFFIXES:
            continue
        rel_parts = p.relative_to(root).parts
        if any(part in rules_ui.SKIP_DIRS for part in rel_parts):
            continue
        found.append(p)
    for p in sorted(found, key=lambda q: q.relative_to(root).as_posix()):
        yield p


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def is_token_file(path: Path, text: str) -> bool:
    """Berkas tempat heksadesimal wajar berada."""
    stem = path.stem.lower()
    if any(hint in stem for hint in rules_ui.TOKEN_FILE_HINTS):
        return True
    # berkas CSS yang isinya definisi custom property
    return "--color-" in text or "--brand-" in text


def strip_definition_lines(text: str) -> str:
    """Buang deklarasi custom property, termasuk yang sebaris.

    `--color-bg-white-0: var(--color-neutral-0)` bukan pemakaian kelas; ia
    definisi token. Tanpa ini, FT003/FT004 menuduh berkas token sendiri.
    Ditangani per-deklarasi, bukan per-baris, karena `:root { --a: #fff; }`
    yang sebaris akan lolos kalau hanya melihat awal baris.
    """
    return re.sub(r"--[\w-]+\s*:\s*[^;{}]+;?", "", text)


def scan_file(path: Path, root: Path,
              project_has: set[str] | None = None) -> tuple[Counter, dict]:
    """Temuan per aturan untuk satu berkas.

    `project_has` berisi id aturan berpasangan yang penawarnya ditemukan di
    berkas mana pun dalam proyek. Aturan berpasangan memang lintas berkas:
    `prefers-reduced-motion` biasanya ditulis sekali di CSS akar sementara
    animasinya tersebar di banyak komponen.
    """
    text = read_text(path)
    if not text:
        return Counter(), {}

    rel = path.relative_to(root).as_posix() if path != root else path.name
    hits: Counter = Counter()
    samples: dict[str, list[str]] = defaultdict(list)

    body = strip_definition_lines(text)
    token_file = is_token_file(path, text)

    for rule in rules_ui.RULES:
        if rule["id"] == "FT003" and token_file:
            continue
        skip_before = rule.get("skip_if_preceded")
        skip_after = rule.get("skip_if_followed")
        for m in re.finditer(rule["pattern"], body, re.IGNORECASE):
            if skip_before:
                before = body[max(0, m.start() - 32):m.start()]
                if re.search(skip_before, before, re.IGNORECASE):
                    continue
            if skip_after:
                after = body[m.end():m.end() + 64]
                if re.search(skip_after, after, re.IGNORECASE):
                    continue
            hits[rule["id"]] += 1
            if len(samples[rule["id"]]) < 2:
                frag = body[max(0, m.start() - 20):m.end() + 20]
                samples[rule["id"]].append(" ".join(frag.split()))

    for rule in rules_ui.PAIRED_RULES:
        if project_has and rule["id"] in project_has:
            continue
        triggers = len(re.findall(rule["trigger"], body, re.IGNORECASE))
        if triggers < rule["min_trigger"]:
            continue
        satisfied = len(re.findall(rule["requirement"], body, re.IGNORECASE))
        if satisfied:
            continue
        hits[rule["id"]] += triggers
        samples[rule["id"]].append(f"{triggers} pemakaian, 0 penawar di berkas ini")

    return hits, {"path": rel, "samples": dict(samples)}


def project_satisfied(files: list[Path]) -> set[str]:
    """Aturan berpasangan yang sudah punya penawar di suatu tempat."""
    found: set[str] = set()
    for rule in rules_ui.PAIRED_RULES:
        for f in files:
            if re.search(rule["requirement"], read_text(f), re.IGNORECASE):
                found.add(rule["id"])
                break
    return found


def scan(root: Path) -> dict:
    files = list(iter_files(root))
    if not files:
        return {"root": str(root), "files": 0, "lines": 0, "score": 0,
                "band": "kosong", "note": "tidak ada berkas yang dipindai",
                "findings": [], "error": "tidak ada berkas"}

    satisfied = project_satisfied(files)
    per_rule: Counter = Counter()
    per_file: dict[str, int] = {}
    samples: dict[str, list[str]] = defaultdict(list)
    lines = 0

    for f in files:
        text = read_text(f)
        lines += text.count("\n") + (1 if text else 0)
        hits, meta = scan_file(f, root, satisfied)
        if hits:
            per_file[meta["path"]] = sum(
                rules_ui.rule_by_id(rid)["weight"] * n
                for rid, n in hits.items())
            for rid, n in hits.items():
                per_rule[rid] += n
            for rid, frags in meta["samples"].items():
                for frag in frags:
                    if len(samples[rid]) < 3:
                        samples[rid].append(f"{meta['path']}: {frag}")

    weighted = sum(rules_ui.rule_by_id(rid)["weight"] * n
                   for rid, n in per_rule.items())
    density = (weighted / lines * 100) if lines else 0.0
    score = min(100.0, density * DENSITY_FACTOR)
    label, note = rules_ui.band_for(score)

    findings = []
    for rid, n in per_rule.most_common():
        rule = rules_ui.rule_by_id(rid) or {}
        findings.append({
            "id": rid,
            "title": rule.get("title", ""),
            "count": n,
            "weight": rule.get("weight", 1),
            "message": rule.get("message", ""),
            "fix": rule.get("fix", ""),
            "samples": samples.get(rid, []),
        })

    worst = sorted(per_file.items(), key=lambda kv: -kv[1])[:5]

    return {
        "root": str(root),
        "files": len(files),
        "lines": lines,
        "score": round(score, 1),
        "band": label,
        "note": note,
        "weighted_hits": weighted,
        "findings": findings,
        "worst_files": [{"path": p, "weight": w} for p, w in worst],
        "manual_only": [r["id"] for r in rules_ui.MANUAL_ONLY],
    }


def print_report(res: dict, top: int = 0) -> None:
    if res.get("error"):
        print(f"! {res['error']}: {res['root']}", file=sys.stderr)
        return

    print(f"sumber : {res['root']}")
    print(f"berkas : {res['files']}   baris : {res['lines']}")
    print(f"skor   : {res['score']}  ({res['band']}) -- {res['note']}")
    print()

    findings = res["findings"]
    if not findings:
        print("  tidak ada temuan yang bisa dipindai.")
    else:
        shown = findings[:top] if top else findings
        print(f"  {'ATURAN':<8} {'N':>4}  {'BOBOT':>5}  KETERANGAN")
        print("  " + "-" * 72)
        for f in shown:
            print(f"  {f['id']:<8} {f['count']:>4}  {f['weight']:>5}  "
                  f"{f['title']}")
        if top and len(findings) > top:
            print(f"  … {len(findings) - top} aturan lain")

        print()
        print("  Perbaikan yang disarankan:")
        for f in (findings[:top] if top else findings):
            print(f"    {f['id']}  {f['fix']}")
            for s in f["samples"][:2]:
                print(f"          {s}")

    if res["worst_files"]:
        print()
        print("  Berkas terpadat:")
        for w in res["worst_files"]:
            print(f"    {w['weight']:>3}  {w['path']}")

    print()
    print("  Tidak bisa dipindai mesin (periksa manual):")
    print("    " + " ".join(res["manual_only"]))
    print()
    print("  Skor rendah bukan izin berhenti berpikir: arah, hierarki, dan")
    print("  ritme tetap tugas manusia. Lihat references/gate.md.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", nargs="?", default=".",
                    help="folder atau berkas yang dipindai")
    ap.add_argument("--json", action="store_true", help="keluaran JSON")
    ap.add_argument("--top", type=int, default=0,
                    help="tampilkan hanya N aturan teratas")
    ap.add_argument("--fail-over", type=float, default=None,
                    help="exit 2 bila skor melebihi ambang ini")
    ap.add_argument("--rules", action="store_true",
                    help="daftar aturan yang dipakai pemindai")
    args = ap.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if args.rules:
        print(f"  {'ATURAN':<8} {'BOBOT':>5}  JUDUL")
        print("  " + "-" * 68)
        for r in rules_ui.RULES + rules_ui.PAIRED_RULES:
            print(f"  {r['id']:<8} {r['weight']:>5}  {r['title']}")
        print()
        print("  Hanya manual:")
        for r in rules_ui.MANUAL_ONLY:
            print(f"  {r['id']:<8} {'-':>5}  {r['title']}")
        return 0

    target = Path(args.target).expanduser().resolve()
    if not target.exists():
        print(f"! tidak ditemukan: {target}", file=sys.stderr)
        return 1

    res = scan(target)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print_report(res, top=args.top)

    if args.fail_over is not None and res.get("score", 0) > args.fail_over:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
