#!/usr/bin/env python3
"""new_skill.py -- buat kerangka skill baru di skills/<id>/.

Pemakaian:
    python tools/new_skill.py naskah-inggris
    python tools/new_skill.py naskah-inggris --dirs references,scripts
    python tools/new_skill.py naskah-inggris --dry-run

Setelah dibuat: isi SKILL.md, lalu jalankan tools/build_index.py.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

TEMPLATE = """---
name: {name}
version: 0.1.0
description: >
  TODO: satu-dua kalimat tentang apa skill ini dan KAPAN dipakai. Sebut
  pemicu konkret dalam bahasa yang dipakai pengguna. Skill tanpa description
  tidak akan diiklankan ke model. Contoh pemicu: {triggers}.
license: MIT
---

# {name}

TODO: satu paragraf — masalah apa yang dipecahkan skill ini, dan apa yang
membedakannya dari pendekatan biasa.

## Kapan dipakai

- TODO: situasi konkret 1
- TODO: situasi konkret 2

## Kapan TIDAK dipakai

- TODO: situasi yang mirip tapi sebaiknya pakai skill lain

## Alur kerja

1. TODO
2. TODO
3. TODO

## Aturan

- TODO: batasan yang tidak bisa ditawar

## Berkas pendukung

{berkas}

Path di dalam skill relatif terhadap folder yang memuat `SKILL.md`.
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id", help="ID skill, kebab-case (jadi nama folder)")
    ap.add_argument("--name", default="",
                    help="label tampilan (default: ID di-Title-Case)")
    ap.add_argument("--dirs", default="references,scripts",
                    help="subfolder yang dibuat (pisah koma, kosongkan dengan '')")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    sid = args.id.strip()
    if not ID_PATTERN.match(sid):
        print(f"! ID tidak sah: {sid!r}\n"
              "  harus kebab-case: huruf kecil, angka, tanda hubung. "
              "contoh: naskah-inggris", file=sys.stderr)
        return 2

    target = SKILLS_DIR / sid
    if target.exists():
        print(f"! sudah ada: {target.relative_to(ROOT)}", file=sys.stderr)
        return 2

    display = args.name or " ".join(w.capitalize() for w in sid.split("-"))
    subdirs = [d.strip() for d in args.dirs.split(",") if d.strip()]

    if subdirs:
        berkas = "\n".join(
            f"- `{d}/` — TODO: isi {d} ini apa" for d in subdirs)
    else:
        berkas = "- (belum ada berkas pendukung)"

    content = TEMPLATE.format(
        name=display,
        triggers=f"{sid}, TODO, TODO",
        berkas=berkas,
    )

    if args.dry_run:
        print(f"akan dibuat: {target.relative_to(ROOT)}/")
        for d in subdirs:
            print(f"  {d}/")
        print("  SKILL.md")
        return 0

    target.mkdir(parents=True)
    for d in subdirs:
        (target / d).mkdir()
    (target / "SKILL.md").write_text(content, encoding="utf-8")

    print(f"dibuat: {target.relative_to(ROOT)}/")
    for d in subdirs:
        print(f"  {d}/")
    print("  SKILL.md")
    print()
    print("langkah berikutnya:")
    print(f"  1. isi {target.relative_to(ROOT)}\\SKILL.md  (description wajib)")
    print("  2. python tools/build_index.py")
    print(f"  3. panggil dengan @{sid}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())