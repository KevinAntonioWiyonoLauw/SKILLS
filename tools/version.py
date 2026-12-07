#!/usr/bin/env python3
"""version.py -- lihat dan naikkan versi skill.

Versi disimpan di frontmatter `SKILL.md` sebagai semver MAJOR.MINOR.PATCH.
`index.json` menggabungkannya dengan hash isi menjadi `1.2.0+a3f9c2b1d4e5`,
sehingga cache OpenCode ikut segar setiap isi berubah, meski lupa menaikkan
semver manual.

Pemakaian:
    python tools/version.py list
    python tools/version.py bump nulis-id patch
    python tools/version.py bump nulis-id minor --note "aturan ID083"
    python tools/version.py set nulis-id 2.0.0
    python tools/version.py bump --all patch
    python tools/version.py check          # exit 2 bila ada yang tak sah

Aturan semver yang dipakai:
    patch  perbaikan yang tidak mengubah perilaku (typo, contoh, docs)
    minor  aturan/berkas baru, tetap kompatibel
    major  perubahan yang memutus pemakaian lama (kode aturan berubah arti,
           format berkas berubah, nama skill berubah)
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
FRONTMATTER_VERSION = re.compile(r"^(version\s*:\s*)([^\s#]+)", re.M)


def skill_dirs() -> list[Path]:
    if not SKILLS_DIR.is_dir():
        return []
    return sorted(d for d in SKILLS_DIR.iterdir()
                  if d.is_dir() and (d / "SKILL.md").exists())


def read_version(skill_md: Path) -> str | None:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    m = FRONTMATTER_VERSION.search(text[:end])
    return m.group(2).strip() if m else None


def write_version(skill_md: Path, version: str) -> None:
    text = skill_md.read_text(encoding="utf-8")
    end = text.find("\n---", 3)
    head, tail = text[:end], text[end:]
    if FRONTMATTER_VERSION.search(head):
        head = FRONTMATTER_VERSION.sub(lambda m: m.group(1) + version, head,
                                       count=1)
    else:
        head = head.rstrip() + f"\nversion: {version}"
    skill_md.write_text(head + tail, encoding="utf-8")


def bump(version: str, part: str) -> str:
    m = SEMVER.match(version)
    if not m:
        raise ValueError(f"versi tidak sah: {version!r}")
    major, minor, patch = (int(x) for x in m.groups())
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def find(name: str) -> Path:
    d = SKILLS_DIR / name
    if not (d / "SKILL.md").exists():
        raise SystemExit(f"skill tidak ditemukan: {name}")
    return d / "SKILL.md"


# --------------------------------------------------------------------------


def cmd_list(args) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    dirs = skill_dirs()
    if not dirs:
        print("tidak ada skill.")
        return 0

    print(f"{'SKILL':<22} {'VERSI':<10} {'STATUS'}")
    print("-" * 52)
    bad = 0
    for d in dirs:
        v = read_version(d / "SKILL.md")
        if v is None:
            print(f"{d.name:<22} {'-':<10} tanpa version di frontmatter")
            bad += 1
        elif not SEMVER.match(v):
            print(f"{d.name:<22} {v:<10} tidak sah (pakai MAJOR.MINOR.PATCH)")
            bad += 1
        else:
            print(f"{d.name:<22} {v:<10} ok")
    print()
    print(f"{len(dirs)} skill, {bad} bermasalah")
    return 2 if (bad and args.strict) else 0


def cmd_check(args) -> int:
    args.strict = True
    return cmd_list(args)


def do_bump(skill_md: Path, part: str, note: str) -> tuple[str, str]:
    current = read_version(skill_md) or "0.0.0"
    if not SEMVER.match(current):
        raise SystemExit(f"{skill_md.parent.name}: versi tidak sah {current!r}")
    new = bump(current, part)
    write_version(skill_md, new)
    if note:
        changelog = skill_md.parent / "CHANGELOG.md"
        with changelog.open("a", encoding="utf-8") as fh:
            if changelog.stat().st_size == 0:
                fh.write(f"# Changelog — {skill_md.parent.name}\n\n")
            fh.write(f"## {new}\n\n- {note}\n\n")
    return current, new


def cmd_bump(args) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    targets: list[Path] = []
    if args.all:
        targets = [d / "SKILL.md" for d in skill_dirs()]
    elif args.skill:
        targets = [find(args.skill)]
    else:
        raise SystemExit("sebut nama skill, atau --all")

    changed = 0
    for skill_md in targets:
        old, new = do_bump(skill_md, args.part, args.note)
        print(f"{skill_md.parent.name:<22} {old} -> {new}")
        changed += 1

    if not args.no_index:
        print()
        print("jalankan: python tools/build_index.py")
    return 0 if changed else 1


def cmd_set(args) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if not SEMVER.match(args.version):
        raise SystemExit(f"versi tidak sah: {args.version!r} "
                         "(harus MAJOR.MINOR.PATCH)")
    skill_md = find(args.skill)
    old = read_version(skill_md) or "0.0.0"
    write_version(skill_md, args.version)
    print(f"{args.skill:<22} {old} -> {args.version}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list", help="tabel versi semua skill")
    p.add_argument("--strict", action="store_true")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("check", help="exit 2 bila ada versi tak sah")
    p.set_defaults(fn=cmd_check, strict=True)

    p = sub.add_parser("bump", help="naikkan versi")
    p.add_argument("skill", nargs="?", default="")
    p.add_argument("part", nargs="?", default="patch",
                   choices=("patch", "minor", "major"))
    p.add_argument("--all", action="store_true")
    p.add_argument("--note", default="", help="tulis ke CHANGELOG.md skill")
    p.add_argument("--no-index", action="store_true",
                   help="jangan ingatkan rebuild index")
    p.set_defaults(fn=cmd_bump)

    p = sub.add_parser("set", help="set versi eksplisit")
    p.add_argument("skill")
    p.add_argument("version")
    p.set_defaults(fn=cmd_set)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())