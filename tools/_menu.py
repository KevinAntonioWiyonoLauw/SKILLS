"""_menu.py -- menu interaktif saat skill sudah terpasang.

Dipanggil install.py ketika pengguna menjalankan perintah yang sama untuk
kedua kalinya. Tidak ada cron, tidak ada daemon: status dan pilihan muncul
di tempat yang sama dengan pemasangan.

Non-interaktif (dipipe, CI, `irm | iex`) tetap dapat ringkasan status dan
perintah yang bisa dijalankan, tanpa menggantung menunggu input.
"""

from __future__ import annotations

import sys
from pathlib import Path

import _manifest
import update
import verify


def interactive() -> bool:
    """True bila ada terminal sungguhan untuk bertanya."""
    try:
        return sys.stdin is not None and sys.stdin.isatty()
    except (AttributeError, ValueError, OSError):
        return False


def status_table(source: str, recorded: dict[str, str]) -> tuple[list[dict],
                                                                str]:
    index = _manifest.index_of(source)
    available = _manifest.versions_of(index)
    if not available:
        return [], "katalog tidak terbaca"
    rows = update.compare(recorded, available)
    note = ""
    if not source.startswith(("http://", "https://")):
        behind, msg = update.git_behind(source)
        if behind:
            note = f"repo tertinggal {behind} commit"
        elif behind == 0:
            note = "repo terkini"
    return rows, note


def render_status(source: str, rows: list[dict], note: str) -> str:
    out = [f"sumber   : {source}"]
    if note:
        out.append(f"           {note}")

    if not rows:
        out.append("           (katalog tidak terbaca)")
        return "\n".join(out)

    width = max(len(r["skill"]) for r in rows + [{"skill": "SKILL"}])
    out.append("")
    out.append(f"  {'SKILL':<{width}}  {'TERPASANG':<20} "
               f"{'TERSEDIA':<20} STATUS")
    for r in rows:
        out.append(f"  {r['skill']:<{width}}  "
                   f"{r['recorded'] or '-':<20} "
                   f"{r['available'] or '-':<20} {r['status']}")

    changed = sum(1 for r in rows if r["changed"])
    out.append("")
    if changed:
        out.append(f"  {changed} dari {len(rows)} skill punya pembaruan.")
    else:
        out.append(f"  {len(rows)} skill mutakhir.")
    return "\n".join(out)


def print_menu(has_update: bool) -> None:
    print()
    print("  Pilih:")
    if has_update:
        print("    [1] Perbarui sekarang")
    else:
        print("    [1] Perbarui (belum ada yang baru)")
    print("    [2] Periksa keutuhan berkas")
    print("    [3] Perbaiki kalau ada yang rusak")
    print("    [4] Cabut pemasangan")
    print("    [5] Batal")
    print()


def _pause() -> None:
    try:
        input("  tekan Enter untuk kembali ke menu… ")
    except (EOFError, KeyboardInterrupt):
        pass


def _do_update(source: str, mpath: Path) -> None:
    print()
    if source.startswith(("http://", "https://")):
        print("  katalog HTTP: OpenCode mengunduh ulang sendiri.")
        print("  jalankan /reload di OpenCode untuk memuat versi terbaru.")
    else:
        ok, msg = update.git_pull(source)
        print(f"  git pull : {msg}")
        if ok:
            ok2, msg2 = update.rebuild_index(source)
            print(f"  index    : {msg2}")

    index = _manifest.index_of(source)
    versions = _manifest.versions_of(index)
    if versions:
        data = _manifest.load(mpath)
        _manifest.record(data, source, versions)
        _manifest.save(mpath, data)
        print(f"  catatan  : {mpath.name} disegarkan")
    print("  jalankan /reload di OpenCode agar skill dimuat ulang.")


def _do_verify(source: str) -> None:
    print()
    result = verify.verify_source(source)
    print("  " + verify.render(result).replace("\n", "\n  "))
    if result["ok"]:
        print("  semua berkas utuh.")


def _do_repair(source: str, mpath: Path) -> None:
    print()
    result = verify.verify_source(source)
    if result["ok"]:
        print("  tidak ada kerusakan; tetap menyegarkan catatan.")
    else:
        print("  kerusakan ditemukan:")
        for s in result.get("skills", []):
            for issue in s["issues"]:
                print(f"    - {s['skill']}: {issue}")

    rep = verify.repair_source(source)
    for a in rep.get("actions", []):
        print(f"  {a}")

    index = _manifest.index_of(source)
    versions = _manifest.versions_of(index)
    if versions:
        data = _manifest.load(mpath)
        _manifest.record(data, source, versions)
        _manifest.save(mpath, data)
        print(f"  catatan  : {mpath.name} disegarkan")

    after = verify.verify_source(source)
    print("  hasil    : " + ("utuh" if after["ok"] else "masih ada masalah"))


def run(config_path: Path, source: str, remove_fn) -> int:
    """Tampilkan status, lalu menu bila memungkinkan.

    remove_fn(source) -> bool  : pencabutan entri config, disediakan
                                 install.py agar menu tidak menyentuh
                                 penulisan config sendiri.
    """
    mpath = _manifest.path_for(config_path)
    data = _manifest.load(mpath)
    recorded = data["sources"].get(_manifest.normalise(source), {}).get(
        "skills", {})

    rows, note = status_table(source, recorded)
    print(render_status(source, rows, note))

    has_update = any(r["changed"] for r in rows) or "tertinggal" in note

    if not interactive():
        print()
        print("  perintah lanjutan:")
        if has_update:
            print("    python tools/update.py --apply    # tarik pembaruan")
        print("    python tools/verify.py --all            # periksa berkas")
        print("    python tools/verify.py --all --repair   # perbaiki")
        print("    python tools/install.py --remove        # cabut")
        return 0

    while True:
        print_menu(has_update)
        try:
            choice = input("  pilihan [1-5]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if choice == "1":
            _do_update(source, mpath)
            _pause()
            rows, note = status_table(source, recorded)
            has_update = False
        elif choice == "2":
            _do_verify(source)
            _pause()
        elif choice == "3":
            _do_repair(source, mpath)
            rows, note = status_table(source, recorded)
            _pause()
        elif choice == "4":
            try:
                sure = input("  cabut pemasangan? [y/N]: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
            if sure in ("y", "ya", "yes"):
                if remove_fn(source):
                    print("  dicabut. jalankan /reload di OpenCode.")
                else:
                    print("  tidak ada yang dicabut.")
                return 0
            print("  dibatalkan.")
            _pause()
        elif choice in ("5", "q", ""):
            print("  batal.")
            return 0
        else:
            print("  pilihan tidak dikenal.")
            _pause()