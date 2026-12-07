#!/usr/bin/env python3
"""install.py -- pasang koleksi skill ini ke OpenCode, di mesin mana pun.

Tidak butuh drive atau path tertentu. Dua mode sumber:

  · --url     katalog HTTP (butuh GitHub Pages)  -> tanpa clone sama sekali
  · --source  folder lokal berisi <id>/SKILL.md  -> butuh clone, tanpa jaringan

Pemakaian:
    python tools/install.py                      # global, sumber = repo ini
    python tools/install.py --project            # config proyek (./opencode.json)
    python tools/install.py --url https://user.github.io/repo/skills/
    python tools/install.py --source /opt/skills
    python tools/install.py --print              # tampilkan cuplikan, jangan tulis
    python tools/install.py --remove             # cabut entri yang dipasang
    python tools/install.py --dry-run

Aman:
    · selalu membuat cadangan opencode.json sebelum menulis
    · menolak menyunting berkas yang memuat komentar atau koma menggantung,
      karena menulis ulang akan menghapus komentar pengguna
    · tidak menghapus entri `skills` lain yang sudah ada

Setelah dipasang: jalankan /reload di OpenCode, atau simpan berkas config
(konfigurasi dimuat ulang otomatis tanpa restart).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

import _manifest

# --------------------------------------------------------------------------
# Lokasi config
# --------------------------------------------------------------------------


def global_config_candidates() -> list[Path]:
    home = Path.home()
    out: list[Path] = []
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        base = Path(xdg) / "opencode"
        out += [base / "opencode.json", base / "opencode.jsonc"]
    base = home / ".config" / "opencode"
    out += [base / "opencode.json", base / "opencode.jsonc"]
    return out


def project_config_candidates() -> list[Path]:
    cwd = Path.cwd()
    return [
        cwd / "opencode.json",
        cwd / "opencode.jsonc",
        cwd / ".opencode" / "opencode.json",
        cwd / ".opencode" / "opencode.jsonc",
    ]


def resolve_config(explicit: str, project: bool) -> Path:
    if explicit:
        return Path(explicit).expanduser()

    candidates = project_config_candidates() if project else \
        global_config_candidates()

    for c in candidates:
        if c.exists():
            return c

    # tidak ada: pilih yang pertama sebagai tujuan pembuatan
    return candidates[0]


# --------------------------------------------------------------------------
# Parsing aman
# --------------------------------------------------------------------------


class CommentedConfig(Exception):
    """Config memuat komentar/koma menggantung; jangan disunting otomatis."""


def read_config(path: Path) -> dict:
    text = path.read_text(encoding="utf-8-sig")
    if not text.strip():
        return {}
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        # Coba bersihkan komentar untuk membedakan "JSONC" dari "JSON rusak".
        stripped = _strip_jsonc(text)
        try:
            json.loads(stripped)
        except json.JSONDecodeError:
            raise SystemExit(
                f"config bukan JSON sah dan bukan JSONC yang bisa dimengerti:\n"
                f"  {path}\n  {exc}") from exc
        raise CommentedConfig(str(path)) from exc
    if not isinstance(data, dict):
        raise SystemExit(f"config bukan objek JSON: {path}")
    return data


def _strip_jsonc(text: str) -> str:
    out: list[str] = []
    i, n = 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            continue
        out.append(c)
        i += 1
    # buang koma menggantung
    cleaned = "".join(out)
    import re
    cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)
    return cleaned


# --------------------------------------------------------------------------
# Sumber
# --------------------------------------------------------------------------


def default_source() -> str | None:
    """Folder skills repo ini, bila install.py dijalankan dari berkas."""
    here = globals().get("__file__")
    if not here:
        return None
    candidate = Path(here).resolve().parent.parent / "skills"
    return str(candidate) if candidate.is_dir() else None


def verify_source(source: str) -> tuple[bool, str]:
    if source.startswith(("http://", "https://")):
        url = source.rstrip("/") + "/index.json"
        try:
            with urllib.request.urlopen(url, timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            return False, f"tidak bisa mengambil {url}: {exc}"
        except (ValueError, OSError) as exc:
            return False, f"{url} bukan JSON sah: {exc}"
        skills = data.get("skills")
        if not isinstance(skills, list) or not skills:
            return False, f"{url} tidak memuat daftar skills"
        names = ", ".join(s.get("name", "?") for s in skills[:8])
        return True, f"{len(skills)} skill di katalog: {names}"

    p = Path(source).expanduser()
    if not p.is_dir():
        return False, f"folder tidak ada: {p}"
    found = [d.name for d in p.iterdir()
             if d.is_dir() and (d / "SKILL.md").exists()]
    if not found:
        return False, f"tidak ada <id>/SKILL.md di {p}"
    return True, f"{len(found)} skill: {', '.join(sorted(found)[:8])}"


# --------------------------------------------------------------------------
# Tulis
# --------------------------------------------------------------------------


def backup(path: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    dest = path.with_name(f"{path.name}.bak-{stamp}")
    shutil.copy2(path, dest)
    return dest


def normalise(entry: str) -> str:
    """Rapikan entri: buang garis miring akhir, seragamkan pemisah path.

    Windows: `G:\\Project\\SKILLS\\skills` -> `G:/Project/SKILLS/skills`
    supaya config bersih dan tidak perlu escape di JSON.
    """
    s = entry.strip()
    if not s.startswith(("http://", "https://")):
        s = s.replace("\\", "/")
    return s.rstrip("/")


def apply_entry(data: dict, source: str) -> tuple[dict, str]:
    entry = normalise(source)
    current = data.get("skills")
    if current is None:
        data["skills"] = [entry]
        return data, "ditambahkan (kunci baru)"
    if not isinstance(current, list):
        raise SystemExit(
            "kunci `skills` di config ada tapi bukan array. "
            "Perbaiki manual lalu jalankan lagi.")
    if any(normalise(str(x)) == entry for x in current):
        return data, "sudah terpasang"
    current.append(entry)
    return data, "ditambahkan ke array yang sudah ada"


def remove_entry(data: dict, source: str) -> tuple[dict, str]:
    entry = normalise(source)
    current = data.get("skills")
    if not isinstance(current, list):
        return data, "tidak ada entri skills"
    kept = [x for x in current if normalise(str(x)) != entry]
    if len(kept) == len(current):
        return data, "entri tidak ditemukan"
    if kept:
        data["skills"] = kept
    else:
        data.pop("skills", None)
    return data, "dicabut"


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
    ap.add_argument("--global", dest="is_global", action="store_true",
                    default=True, help="config global (default)")
    ap.add_argument("--project", action="store_true", help="config proyek")
    ap.add_argument("--config", default="", help="path config eksplisit")
    ap.add_argument("--source", default="", help="folder lokal berisi skill")
    ap.add_argument("--url", default="", help="URL katalog HTTP")
    ap.add_argument("--remove", action="store_true", help="cabut entri")
    ap.add_argument("--print", dest="print_only", action="store_true",
                    help="cetak cuplikan, jangan menyentuh berkas")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-menu", action="store_true",
                    help="jangan tampilkan menu walau sudah terpasang")
    ap.add_argument("--repair", action="store_true",
                    help="periksa dan perbaiki setelah pemasangan")
    args = ap.parse_args(argv)

    if args.source and args.url:
        print("! pilih salah satu: --source atau --url", file=sys.stderr)
        return 2

    source = args.url or args.source
    if not source:
        source = default_source()
        if not source:
            print("! jalankan dari berkas install.py, atau sebut --url / "
                  "--source secara eksplisit.\n"
                  "  Contoh: python install.py --url "
                  "https://user.github.io/repo/skills/", file=sys.stderr)
            return 2

    ok, detail = verify_source(source)
    print(f"sumber   : {source}")
    print(f"           {detail}")
    if not ok:
        return 2

    if args.print_only:
        snippet = json.dumps({"skills": [normalise(source)]},
                             ensure_ascii=False, indent=2)
        print("\ntambahkan ke opencode.json:\n")
        print(snippet)
        return 0

    config_path = resolve_config(args.config, args.project)
    print(f"config   : {config_path}"
          + ("" if config_path.exists() else "  (akan dibuat)"))

    try:
        data = read_config(config_path) if config_path.exists() else {}
    except CommentedConfig as exc:
        print(f"\nDITOLAK: {exc} memuat komentar.\n"
              "Menyuntingnya otomatis akan menghapus komentar Manuel. "
              "Tambahkan manual:\n", file=sys.stderr)
        print(json.dumps({"skills": [normalise(source)]},
                         ensure_ascii=False, indent=2), file=sys.stderr)
        return 2

    if args.remove:
        data, action = remove_entry(data, source)
    else:
        data, action = apply_entry(data, source)

    print(f"tindakan : {action}")

    if args.dry_run:
        print("\n(dry-run: tidak ada berkas ditulis)")
        return 0

    # Sudah terpasang: tampilkan status + menu, bukan sekadar keluar.
    if action == "sudah terpasang" and not args.no_menu:
        import _menu

        def remove_fn(src: str) -> bool:
            try:
                cur = read_config(config_path) if config_path.exists() else {}
            except CommentedConfig:
                print("! config berkomentar; cabut manual.", file=sys.stderr)
                return False
            cur, act = remove_entry(cur, src)
            if act != "dicabut":
                return False
            config_path.write_text(
                json.dumps(cur, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8")
            md = _manifest.load(_manifest.path_for(config_path))
            _manifest.forget(md, src)
            _manifest.save(_manifest.path_for(config_path), md)
            return True

        return _menu.run(config_path, source, remove_fn)

    wrote = False
    if action not in ("sudah terpasang", "entri tidak ditemukan",
                      "tidak ada entri skills"):
        if config_path.exists():
            saved = backup(config_path)
            print(f"cadangan : {saved.name}")

        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"ditulis  : {config_path}")
        wrote = True

    # Catat versi yang terpasang, supaya update.py bisa mendeteksi pembaruan.
    # Dijalankan juga saat "sudah terpasang" — pemasangan lama belum punya
    # catatan, dan manifest harus bisa dibuat tanpa mengubah config.
    mpath = _manifest.path_for(config_path)
    mdata = _manifest.load(mpath)
    if args.remove:
        _manifest.forget(mdata, source)
        action_m = "sumber dilupakan"
    else:
        versions = _manifest.versions_of(_manifest.index_of(source))
        if versions:
            _manifest.record(mdata, source, versions)
            action_m = f"{len(versions)} skill dicatat"
        else:
            action_m = "katalog tidak terbaca, catatan dilewati"
    _manifest.save(mpath, mdata)
    print(f"catatan  : {mpath} ({action_m})")

    if not wrote and not args.remove:
        if args.repair:
            import verify
            print()
            res = verify.verify_source(source)
            print(verify.render(res).replace("\n", "\n"))
            if not res["ok"]:
                rep = verify.repair_source(source)
                print("perbaikan:")
                for a in rep.get("actions", []):
                    print(f"  - {a}")
        return 0

    print()
    print("langkah berikutnya:")
    print("  1. jalankan /reload di OpenCode (atau simpan ulang config)")
    print("  2. panggil skill dengan @<id>, mis. @nulis-id")
    print("  3. cek pembaruan kapan saja: python tools/update.py --check")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())