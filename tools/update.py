#!/usr/bin/env python3
"""update.py -- deteksi dan terapkan pembaruan skill.

Membandingkan versi yang tercatat saat pemasangan dengan versi yang tersedia
di sumbernya. Sumber bisa folder lokal (hasil clone) atau katalog HTTP.

Pemakaian:
    python tools/update.py --check         # ada pembaruan? exit 2 bila ada
    python tools/update.py                 # laporan saja
    python tools/update.py --apply         # git pull + rebuild index
    python tools/update.py --record        # segarkan catatan tanpa memeriksa
    python tools/update.py --json
    python tools/update.py --manifest C:/path/skills-manifest.json

Batas yang perlu diketahui:
  · Sumber HTTP tidak bisa "diperbarui" dari sisi klien. OpenCode mengunduh
    ulang sendiri saat cache meleset. --apply hanya melaporkan itu, lalu
    menyarankan /reload.
  · --apply pada folder lokal menjalankan `git pull --ff-only`. Bila repo
    kotor atau bercabang, pull ditolak dan tidak ada yang diubah.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import _manifest  # noqa: E402


def guess_manifest() -> Path:
    """Tebak lokasi manifest dari config global OpenCode."""
    import os
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg) / "opencode" if xdg else Path.home() / ".config" / "opencode"
    return base / _manifest.NAME


def compare(recorded: dict[str, str],
            available: dict[str, str]) -> list[dict]:
    rows: list[dict] = []
    for name in sorted(set(recorded) | set(available)):
        was = recorded.get(name, "")
        now = available.get(name, "")
        if not was and now:
            status = "baru"
        elif was and not now:
            status = "hilang"
        elif was == now:
            status = "terkini"
        else:
            old_sem = _manifest.semver_of(was)
            new_sem = _manifest.semver_of(now)
            if old_sem != new_sem:
                status = f"versi {old_sem or '-'} -> {new_sem or '-'}"
            else:
                status = "isi berubah"
        rows.append({"skill": name, "recorded": was, "available": now,
                     "status": status,
                     "changed": was != now})
    return rows


def render(rows: list[dict], source: str, repo_note: str = "") -> str:
    out = [f"sumber: {source}"]
    if repo_note:
        out.append(f"        {repo_note}")
    if not rows:
        out.append("  (tidak ada skill tercatat maupun tersedia)")
        return "\n".join(out)

    width = max(len(r["skill"]) for r in rows + [{"skill": "SKILL"}])
    out.append(f"  {'SKILL':<{width}}  {'TERPASANG':<20} {'TERSEDIA':<20} STATUS")
    for r in rows:
        out.append(f"  {r['skill']:<{width}}  "
                   f"{r['recorded'] or '-':<20} "
                   f"{r['available'] or '-':<20} {r['status']}")
    if "tertinggal" in repo_note:
        out.append("")
        out.append("  Catatan: ada commit baru yang belum di-pull. Kolom "
                   "TERSEDIA masih")
        out.append("  mencerminkan salinan lokal. Jalankan --apply untuk "
                   "menariknya.")
    return "\n".join(out)


def git_fetch(source: str) -> tuple[bool, str]:
    """git fetch (tidak mengubah working tree) untuk melihat commit baru."""
    repo = Path(source).parent
    if not (repo / ".git").exists():
        return False, "bukan repo git"
    try:
        res = subprocess.run(
            ["git", "-C", str(repo), "fetch", "--quiet", "--prune"],
            capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"git fetch gagal: {exc}"
    if res.returncode != 0:
        detail = (res.stderr or res.stdout).strip().splitlines()
        return False, detail[0] if detail else "git fetch ditolak"
    return True, ""


def git_behind(source: str) -> tuple[int | None, str]:
    """Berapa commit lokal tertinggal dari upstream."""
    repo = Path(source).parent
    if not (repo / ".git").exists():
        return None, "bukan repo git"
    try:
        res = subprocess.run(
            ["git", "-C", str(repo), "rev-list", "--count", "HEAD..@{u}"],
            capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"git gagal: {exc}"
    if res.returncode != 0:
        return None, "tidak ada upstream terpasang"
    try:
        return int(res.stdout.strip()), ""
    except ValueError:
        return None, "output git tidak terbaca"


def git_pull(source: str) -> tuple[bool, str]:
    """Tarik perubahan pada repo lokal. Sumber = <repo>/skills."""
    src = Path(source)
    repo = src.parent
    if not (repo / ".git").exists():
        return False, f"bukan repo git: {repo}"
    try:
        res = subprocess.run(
            ["git", "-C", str(repo), "pull", "--ff-only"],
            capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"git gagal: {exc}"
    if res.returncode != 0:
        detail = (res.stderr or res.stdout).strip().splitlines()
        return False, detail[0] if detail else "git pull ditolak"
    summary = (res.stdout or "").strip().splitlines()
    return True, summary[-1] if summary else "sudah terbaru"


def rebuild_index(source: str) -> tuple[bool, str]:
    """Jalankan build_index.py milik repo bila ada."""
    src = Path(source)
    tool = src.parent / "tools" / "build_index.py"
    if not tool.exists():
        return False, "tidak ada tools/build_index.py di repo"
    try:
        res = subprocess.run([sys.executable, str(tool)],
                             capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"build_index gagal: {exc}"
    if res.returncode != 0:
        detail = (res.stderr or res.stdout).strip().splitlines()
        return False, detail[-1] if detail else "build_index gagal"
    return True, "index.json dibangun ulang"


# --------------------------------------------------------------------------


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", default="",
                    help="path skills-manifest.json (default: config global)")
    ap.add_argument("--check", action="store_true",
                    help="exit 2 bila ada pembaruan")
    ap.add_argument("--apply", action="store_true",
                    help="terapkan pembaruan (git pull + rebuild index)")
    ap.add_argument("--record", action="store_true",
                    help="segarkan catatan dari sumber, tanpa memeriksa")
    ap.add_argument("--only", default="", help="batasi ke satu sumber")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    mpath = Path(args.manifest).expanduser() if args.manifest \
        else guess_manifest()
    data = _manifest.load(mpath)

    sources = list(data["sources"])
    if args.only:
        target = _manifest.normalise(args.only)
        sources = [s for s in sources if s == target]
        if not sources:
            print(f"! sumber tidak tercatat: {target}", file=sys.stderr)
            return 2

    if not sources:
        print(f"belum ada catatan pemasangan di {mpath}", file=sys.stderr)
        print("pasang dulu: python tools/install.py --url <katalog>",
              file=sys.stderr)
        return 2

    report: list[dict] = []
    any_update = False

    for source in sources:
        repo_note = ""
        behind: int | None = None

        # Untuk sumber lokal, cek dulu apakah repo tertinggal dari upstream.
        # --check tidak boleh mengubah working tree, jadi hanya fetch.
        if not source.startswith(("http://", "https://")):
            if args.apply:
                pass  # pull dilakukan di blok --apply di bawah
            else:
                fetched, fetch_msg = git_fetch(source)
                if fetched:
                    behind, behind_msg = git_behind(source)
                    if behind:
                        repo_note = f"repo tertinggal {behind} commit"
                    elif behind == 0:
                        repo_note = "repo terkini"
                    else:
                        repo_note = behind_msg
                else:
                    repo_note = fetch_msg

        index = _manifest.index_of(source)
        available = _manifest.versions_of(index)
        recorded = data["sources"][source].get("skills", {})

        if not available:
            print(f"! tidak bisa membaca katalog: {source}", file=sys.stderr)
            continue

        if args.record:
            _manifest.record(data, source, available)
            print(f"dicatat: {source} ({len(available)} skill)")
            continue

        if args.apply:
            if source.startswith(("http://", "https://")):
                print(f"lewat   : {source} (katalog HTTP — OpenCode mengunduh "
                      f"ulang sendiri; jalankan /reload)")
            else:
                ok, msg = git_pull(source)
                print(f"pull    : {source} — {msg}")
                if ok:
                    ok2, msg2 = rebuild_index(source)
                    print(f"index   : {msg2}")
                available = _manifest.versions_of(
                    _manifest.index_of(source))

        rows = compare(recorded, available)
        report.append({"source": source, "rows": rows,
                       "repo": repo_note, "behind": behind})
        if any(r["changed"] for r in rows) or (behind or 0) > 0:
            any_update = True

        if args.apply:
            _manifest.record(data, source, available)

    if args.apply:
        _manifest.save(mpath, data)
        print(f"catatan : {mpath}")
        print()
        print("jalankan /reload di OpenCode agar skill dimuat ulang.")
        return 0

    if args.record:
        _manifest.save(mpath, data)
        print(f"catatan : {mpath}")
        return 0

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for block in report:
            print(render(block["rows"], block["source"], block.get("repo", "")))
            print()

    if any_update:
        print("ada pembaruan. terapkan dengan: python tools/update.py --apply")
        return 2 if args.check else 0

    print("semua skill terkini.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())