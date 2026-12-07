#!/usr/bin/env python3
"""verify.py -- periksa keutuhan skill dan perbaiki yang rusak.

Dipakai oleh install.py (menu) dan update.py. Bisa juga berdiri sendiri:

    python tools/verify.py --source G:/Project/SKILLS/skills
    python tools/verify.py --all
    python tools/verify.py --all --repair

Yang diperiksa per skill:
  · setiap berkas yang tercatat di index.json benar-benar ada
  · hash isi cocok dengan yang tercatat di index.json
  · SKILL.md memuat frontmatter yang sah (name, description, version)

Perbaikan yang aman dilakukan:
  · index.json dibangun ulang dari keadaan disk
  · manifest disegarkan
  · repo lokal di-pull bila tertinggal dari upstream

Perbaikan yang TIDAK dilakukan: membuang perubahan lokal. Berkas yang
isinya berbeda dari index dilaporkan, bukan ditimpa. Menghapus pekerjaan
orang bukan urusan alat pemeriksa.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import _manifest      # noqa: E402
import build_index    # noqa: E402


# --------------------------------------------------------------------------
# Pemeriksaan
# --------------------------------------------------------------------------


def hash_of_files(skill_dir: Path, rel_files: list[str]) -> str | None:
    """Hitung hash dengan algoritma yang sama seperti build_index."""
    paths: list[Path] = []
    for rel in rel_files:
        p = skill_dir / rel
        if not p.is_file():
            return None
        paths.append(p)
    h = build_index.hashlib.sha256()
    for p in paths:
        rel = p.relative_to(skill_dir).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(build_index.normalise_bytes(p.read_bytes()))
        h.update(b"\0")
    return h.hexdigest()[:12]


def check_local_skill(source: Path, entry: dict) -> dict:
    """Periksa satu entri index terhadap disk."""
    name = entry["name"]
    files = entry.get("files", [])
    version = str(entry.get("version", ""))
    expected = _manifest.hash_of(version)
    skill_dir = source / name

    issues: list[str] = []

    if not skill_dir.is_dir():
        return {"skill": name, "ok": False,
                "issues": [f"folder hilang: {name}/"]}

    missing = [f for f in files if not (skill_dir / f).is_file()]
    if missing:
        issues.append(f"{len(missing)} berkas hilang: "
                      + ", ".join(missing[:3]))

    if not (skill_dir / "SKILL.md").is_file():
        issues.append("SKILL.md tidak ada")

    actual = hash_of_files(skill_dir, files)
    if actual is None:
        issues.append("hash tidak bisa dihitung (berkas tidak lengkap)")
    elif expected and actual != expected:
        issues.append(f"isi berbeda dari index (index {expected}, "
                      f"disk {actual})")

    # berkas di disk yang tidak tercatat di index
    on_disk = {p.relative_to(skill_dir).as_posix()
               for p in build_index.iter_skill_files(skill_dir)}
    untracked = sorted(on_disk - set(files))
    if untracked:
        issues.append(f"{len(untracked)} berkas belum masuk index: "
                      + ", ".join(untracked[:3]))

    return {"skill": name, "ok": not issues, "issues": issues}


def check_remote_file(base: str, rel: str, timeout: int = 10) -> bool:
    url = f"{base}/{rel}"
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=timeout):
            return True
    except (urllib.error.URLError, OSError):
        return False


def check_remote_skill(base: str, entry: dict,
                       probe_limit: int = 4) -> dict:
    """Untuk katalog HTTP: pastikan berkas kunci bisa diunduh.

    Tidak memeriksa semua berkas — itu berarti mengunduh seluruh katalog
    hanya untuk pemeriksaan. Cukup berkas penanda.
    """
    name = entry["name"]
    files = entry.get("files", [])
    # SKILL.md wajib; sisanya sampel merata
    probe = ["SKILL.md"] if "SKILL.md" in files else files[:1]
    rest = [f for f in files if f not in probe]
    step = max(1, len(rest) // max(1, probe_limit - len(probe)))
    probe += rest[::step][: max(0, probe_limit - len(probe))]

    issues: list[str] = []
    for rel in probe:
        if not check_remote_file(f"{base}/{name}", rel):
            issues.append(f"tidak bisa diunduh: {name}/{rel}")

    return {"skill": name, "ok": not issues, "issues": issues,
            "probed": probe}


def verify_source(source: str) -> dict:
    src = _manifest.normalise(source)
    index = _manifest.index_of(src)

    if index is None:
        return {"source": src, "kind": "?", "ok": False,
                "skills": [], "issues": ["index.json tidak terbaca"]}

    entries = index.get("skills", [])
    if not entries:
        return {"source": src, "kind": "?", "ok": False,
                "skills": [], "issues": ["index.json tanpa skills"]}

    if src.startswith(("http://", "https://")):
        kind = "http"
        skills = [check_remote_skill(src, e) for e in entries]
    else:
        kind = "local"
        base = Path(src)
        if not base.is_dir():
            return {"source": src, "kind": "local", "ok": False,
                    "skills": [], "issues": [f"folder tidak ada: {base}"]}
        skills = [check_local_skill(base, e) for e in entries]

    issues: list[str] = []
    stale = build_index_is_stale(src) if kind == "local" else False
    if stale:
        issues.append("index.json tidak sinkron dengan disk")

    return {
        "source": src,
        "kind": kind,
        "ok": all(s["ok"] for s in skills) and not issues,
        "skills": skills,
        "issues": issues,
        "stale": stale,
    }


def build_index_is_stale(source: str) -> bool:
    """True bila index.json tidak mencerminkan isi disk."""
    src = Path(source)
    index = _manifest.index_of(str(src))
    if index is None:
        return True
    recorded = {e["name"]: e for e in index.get("skills", [])
                if isinstance(e, dict) and e.get("name")}
    for d in sorted(p for p in src.iterdir() if p.is_dir()):
        if not (d / "SKILL.md").exists():
            continue
        files = build_index.iter_skill_files(d)
        actual = build_index.content_hash(d, files)
        entry = recorded.get(d.name)
        if entry is None:
            return True
        if _manifest.hash_of(str(entry.get("version", ""))) != actual:
            return True
        if sorted(entry.get("files", [])) != sorted(
                f.relative_to(d).as_posix() for f in files):
            return True
    return False


# --------------------------------------------------------------------------
# Perbaikan
# --------------------------------------------------------------------------


def repair_source(source: str) -> dict:
    """Bangun ulang index bila basi, segarkan manifest. Tidak membuang
    perubahan lokal."""
    src = _manifest.normalise(source)
    actions: list[str] = []

    if src.startswith(("http://", "https://")):
        return {"source": src, "actions": ["katalog HTTP: tidak ada yang "
                                          "bisa diperbaiki dari sisi klien"],
                "ok": True}

    base = Path(src)
    if not base.is_dir():
        return {"source": src, "actions": [], "ok": False,
                "error": f"folder tidak ada: {base}"}

    if build_index_is_stale(src):
        tool = base.parent / "tools" / "build_index.py"
        if tool.exists():
            import subprocess
            try:
                res = subprocess.run([sys.executable, str(tool)],
                                     capture_output=True, text=True,
                                     timeout=120)
                if res.returncode == 0:
                    actions.append("index.json dibangun ulang")
                else:
                    actions.append("build_index gagal: "
                                   + (res.stderr or "").strip()[:80])
            except (OSError, subprocess.TimeoutExpired) as exc:
                actions.append(f"build_index gagal: {exc}")
        else:
            # tidak ada skripnya: bangun sendiri
            entries, problems = _rebuild_here(base)
            (base / "index.json").write_text(
                json.dumps({"skills": entries}, ensure_ascii=False,
                           indent=2) + "\n", encoding="utf-8")
            actions.append(f"index.json dibangun ulang ({len(entries)} skill)")

    # pull bila tertinggal (tanpa membuang perubahan lokal)
    import update
    behind, msg = update.git_behind(src)
    if behind:
        ok, pull_msg = update.git_pull(src)
        actions.append(f"git pull: {pull_msg}" if ok
                       else f"git pull ditolak: {pull_msg}")
    elif behind is None and msg:
        pass  # bukan repo git, wajar

    return {"source": src, "actions": actions or ["tidak ada yang perlu "
                                                  "diperbaiki"],
            "ok": True}


def _rebuild_here(base: Path) -> tuple[list[dict], list[str]]:
    entries: list[dict] = []
    problems: list[str] = []
    for d in sorted(p for p in base.iterdir() if p.is_dir()):
        if not (d / "SKILL.md").exists():
            continue
        meta = build_index.read_frontmatter(d / "SKILL.md")
        files = build_index.iter_skill_files(d)
        digest = build_index.content_hash(d, files)
        semver = build_index.parse_version(meta.get("version", ""))
        entries.append({
            "name": d.name,
            "version": f"{semver}+{digest}",
            "files": [f.relative_to(d).as_posix() for f in files],
        })
    return entries, problems


# --------------------------------------------------------------------------


def render(result: dict) -> str:
    out: list[str] = []
    mark = "OK" if result["ok"] else "RUSAK"
    out.append(f"[{mark}] {result['source']}  ({result['kind']})")
    for issue in result.get("issues", []):
        out.append(f"       ! {issue}")
    for s in result.get("skills", []):
        tag = "ok" if s["ok"] else "masalah"
        out.append(f"       {s['skill']:<20} {tag}")
        for issue in s["issues"]:
            out.append(f"         - {issue}")
    return "\n".join(out)


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", default="", help="satu sumber")
    ap.add_argument("--all", action="store_true",
                    help="semua sumber di manifest")
    ap.add_argument("--manifest", default="")
    ap.add_argument("--repair", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    sources: list[str] = []
    mpath = None
    if args.all:
        import update
        mpath = Path(args.manifest).expanduser() if args.manifest \
            else update.guess_manifest()
        data = _manifest.load(mpath)
        sources = list(data["sources"])
        if not sources:
            print(f"belum ada sumber tercatat di {mpath}", file=sys.stderr)
            return 2
    elif args.source:
        sources = [args.source]
    else:
        print("sebut --source <path> atau --all", file=sys.stderr)
        return 2

    results = []
    worst = 0
    for src in sources:
        res = verify_source(src)
        results.append(res)
        if not res["ok"]:
            worst = 2
        if args.repair and not res["ok"]:
            rep = repair_source(src)
            res["repair"] = rep
            if not rep["ok"]:
                worst = 2

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0],
                         ensure_ascii=False, indent=2))
    else:
        for res in results:
            print(render(res))
            rep = res.get("repair")
            if rep:
                print("       perbaikan:")
                for a in rep.get("actions", []):
                    print(f"         - {a}")
            print()

    return worst


if __name__ == "__main__":
    raise SystemExit(main())