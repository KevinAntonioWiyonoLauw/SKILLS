#!/usr/bin/env python3
"""build_index.py -- hasilkan skills/index.json untuk katalog HTTP OpenCode.

Setiap kali skill ditambah, diubah, atau dihapus, jalankan ini. `version`
diturunkan dari hash isi berkas, jadi otomatis berubah saat konten berubah
dan cache OpenCode ikut di-refresh.

Pemakaian:
    python tools/build_index.py
    python tools/build_index.py --check    # exit 2 bila index.json basi
    python tools/build_index.py --json     # cetak saja, jangan tulis
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
INDEX = SKILLS_DIR / "index.json"

# Berkas yang tidak ikut katalog: cache, hasil uji, berkas OS.
SKIP_DIRS = {"__pycache__", ".git", ".pytest_cache", "node_modules", ".venv"}
SKIP_FILES = {".DS_Store", "Thumbs.db", "index.json"}
SKIP_SUFFIX = {".pyc", ".pyo"}

ID_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def sort_key(path: Path, base: Path) -> str:
    """Kunci urut berbasis POSIX relatif, bukan objek Path.

    Path Windows mengurutkan tanpa peduli huruf besar/kecil, Path POSIX peka
    huruf. Tanpa kunci ini, urutan berkas (dan karena itu hash isi) berbeda
    antara Windows dan Linux — CI langsung melihat index.json "basi".
    """
    return path.relative_to(base).as_posix()


def iter_skill_files(skill_dir: Path) -> list[Path]:
    out: list[Path] = []
    for p in sorted(skill_dir.rglob("*"), key=lambda q: sort_key(q, skill_dir)):
        if not p.is_file():
            continue
        rel = p.relative_to(skill_dir)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if p.name in SKIP_FILES or p.suffix in SKIP_SUFFIX:
            continue
        out.append(p)
    return out


def read_frontmatter(path: Path) -> dict:
    """Baca blok YAML di antara dua '---'. Cukup untuk name/description."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    block = text[3:end]
    meta: dict[str, str] = {}
    key = None
    buf: list[str] = []
    for raw in block.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if re.match(r"^[A-Za-z][\w/-]*\s*:", line):
            if key and buf:
                meta[key] = " ".join(x.strip() for x in buf).strip()
            key, _, rest = line.partition(":")
            key = key.strip()
            buf = [rest.strip().lstrip(">|").strip()]
        elif key:
            buf.append(line)
    if key and buf:
        meta[key] = " ".join(x.strip() for x in buf).strip()
    return {k: v for k, v in meta.items() if v}


def normalise_bytes(data: bytes) -> bytes:
    """Seragamkan akhir baris sebelum hashing.

    Tanpa ini, hash berubah hanya karena Git menulis CRLF di Windows dan LF
    di Linux — pengguna akan melihat "isi berubah" padahal isinya sama.
    """
    return data.replace(b"\r\n", b"\n")


def content_hash(skill_dir: Path, files: list[Path]) -> str:
    h = hashlib.sha256()
    for f in files:
        rel = f.relative_to(skill_dir).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(normalise_bytes(f.read_bytes()))
        h.update(b"\0")
    return h.hexdigest()[:12]


SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def parse_version(frontmatter_version: str) -> str:
    """Ambil semver dari frontmatter. Default 0.0.0 bila kosong/tak sah."""
    v = (frontmatter_version or "").strip()
    if SEMVER.match(v):
        return v
    return "0.0.0"


def split_version(version: str) -> tuple[str, str]:
    """'1.2.3+abc123' -> ('1.2.3', 'abc123')"""
    if "+" in version:
        semver, _, digest = version.partition("+")
        return semver, digest
    return version, ""


def collect() -> tuple[list[dict], list[str]]:
    entries: list[dict] = []
    problems: list[str] = []

    if not SKILLS_DIR.is_dir():
        return entries, ["folder skills/ tidak ada"]

    for d in sorted((p for p in SKILLS_DIR.iterdir() if p.is_dir()),
                    key=lambda p: p.name):
        name = d.name
        if name in SKIP_DIRS:
            continue
        skill_md = d / "SKILL.md"
        if not skill_md.exists():
            # folder tanpa SKILL.md bukan skill, tapi patut dilaporkan
            if any(d.iterdir()):
                problems.append(f"{name}/ tidak punya SKILL.md — dilewati")
            continue

        meta = read_frontmatter(skill_md)
        if not meta.get("description"):
            problems.append(f"{name}/ tanpa description — tidak akan "
                            f"diiklankan ke model")
        if not ID_PATTERN.match(name):
            problems.append(f"{name}/ bukan kebab-case; ID portabel "
                            f"disarankan ^[a-z0-9]+(-[a-z0-9]+)*$")

        raw_version = meta.get("version", "")
        semver = parse_version(raw_version)
        if raw_version and semver == "0.0.0" and raw_version != "0.0.0":
            problems.append(
                f"{name}/ version tidak sah: {raw_version!r} — pakai "
                f"MAJOR.MINOR.PATCH, mis. 1.0.0")

        files = iter_skill_files(d)
        digest = content_hash(d, files)
        entries.append({
            "name": name,
            # semver untuk manusia, hash untuk cache-busting OpenCode.
            # Perubahan isi selalu mengubah version, jadi cache tak pernah basi
            # meski lupa menaikkan semver.
            "version": f"{semver}+{digest}",
            "files": [f.relative_to(d).as_posix() for f in files],
        })

    return entries, problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true",
                    help="exit 2 bila index.json tidak sinkron")
    ap.add_argument("--json", action="store_true",
                    help="cetak, jangan tulis berkas")
    args = ap.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    entries, problems = collect()
    payload = {"skills": entries}
    rendered = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"

    for p in problems:
        print(f"! {p}", file=sys.stderr)

    if args.json:
        print(rendered, end="")
        return 0

    if args.check:
        current = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
        if current != rendered:
            print("BASI: skills/index.json tidak sinkron. "
                  "Jalankan: python tools/build_index.py", file=sys.stderr)
            return 2
        print(f"sinkron: {len(entries)} skill")
        return 0

    INDEX.write_text(rendered, encoding="utf-8")
    total = sum(len(e["files"]) for e in entries)
    print(f"ditulis: {INDEX.relative_to(ROOT)}")
    print(f"  {len(entries)} skill, {total} berkas")
    for e in entries:
        print(f"  {e['name']:<20} v{e['version']}  {len(e['files'])} berkas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())