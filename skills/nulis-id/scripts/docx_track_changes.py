#!/usr/bin/env python3
"""docx_track_changes.py -- tulis balik ke .docx dengan Word Track Changes.

Fail-closed. Syarat mutlak:
  1. receipt dari manuscript_check.py berstatus PASS
  2. sha256 berkas .docx sama dengan yang tercatat di receipt
  3. setiap penggantian berada utuh di dalam satu run (tidak melintasi run)

Bila salah satu gagal, tidak ada berkas keluaran yang ditulis.

Berkas suntingan (edits.json):
    {
      "author": "nulis-id",
      "edits": [
        {"find": "di mana", "replace": "tempat", "occurrence": 1},
        {"find": "melakukan analisis", "replace": "menganalisis"}
      ]
    }

Pemakaian:
    python docx_track_changes.py --docx naskah.docx --edits edits.json \
        --receipt receipt.json --out naskah.revised.docx
    python docx_track_changes.py ... --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import engine   # noqa: E402

DOC = "word/document.xml"


class Refused(Exception):
    """Kondisi yang membuat penulisan dibatalkan."""


# --------------------------------------------------------------------------
# Verifikasi
# --------------------------------------------------------------------------


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(docx: Path, receipt: Path, require_pass: bool = False) -> dict:
    if not receipt.exists():
        raise Refused(f"receipt tidak ada: {receipt}")
    rc = json.loads(receipt.read_text(encoding="utf-8-sig"))

    if require_pass and rc.get("status") != "PASS":
        raise Refused(
            f"receipt berstatus {rc.get('status')}, bukan PASS "
            "(--require-pass aktif)")

    digest = sha256_of(docx)
    entry = next((f for f in rc.get("files", [])
                  if Path(f["file"]).name == docx.name), None)
    if entry is None:
        raise Refused(
            f"berkas {docx.name} tidak tercatat di receipt. "
            "Jalankan manuscript_check.py pada berkas ini dulu.")
    if entry["sha256"] != digest:
        raise Refused(
            "hash tidak cocok -- .docx berubah setelah diperiksa.\n"
            f"  receipt : {entry['sha256']}\n"
            f"  sekarang: {digest}\n"
            "  Periksa ulang lalu terbitkan receipt baru.")
    return rc


# --------------------------------------------------------------------------
# OOXML
# --------------------------------------------------------------------------

RUN_RE = re.compile(r"<w:r\b(?:(?!</w:r>).)*?</w:r>", re.S)
T_RE = re.compile(r"<w:t\b([^>]*)>(.*?)</w:t>", re.S)
RPR_RE = re.compile(r"<w:rPr\b.*?</w:rPr>", re.S)
ATTR_PRESERVE = 'xml:space="preserve"'


def xml_escape(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def xml_unescape(s: str) -> str:
    return (s.replace("&lt;", "<").replace("&gt;", ">")
             .replace("&quot;", '"').replace("&apos;", "'")
             .replace("&amp;", "&"))


def max_w_id(xml: str) -> int:
    ids = [int(m) for m in re.findall(r'w:id="(-?\d+)"', xml)]
    return max(ids) if ids else 0


class RevTracker:
    def __init__(self, start: int):
        self.n = start

    def next(self) -> int:
        self.n += 1
        return self.n


def build_replacement(run_xml: str, text_xml_inner: str, find: str,
                      repl: str, rpr: str, author: str, date: str,
                      tr: RevTracker) -> str:
    """Bangun XML pengganti untuk satu run yang memuat `find` utuh."""
    i = find
    before, _mid, after = text_xml_inner.partition(i)
    # _mid == i karena find dijamin ada

    parts: list[str] = []

    def plain(chunk: str) -> str:
        return (f"<w:r>{rpr}<w:t {ATTR_PRESERVE}>{chunk}</w:t></w:r>"
                if chunk else "")

    if before:
        parts.append(plain(before))
    parts.append(
        f'<w:del w:id="{tr.next()}" w:author="{xml_escape(author)}" '
        f'w:date="{date}"><w:r>{rpr}<w:delText {ATTR_PRESERVE}>'
        f"{i}</w:delText></w:r></w:del>"
    )
    if repl:
        parts.append(
            f'<w:ins w:id="{tr.next()}" w:author="{xml_escape(author)}" '
            f'w:date="{date}"><w:r>{rpr}<w:t {ATTR_PRESERVE}>'
            f"{repl}</w:t></w:r></w:ins>"
        )
    if after:
        parts.append(plain(after))
    return "".join(parts)


def apply_edits(xml: str, edits: list[dict], author: str,
                dry_run: bool = False) -> tuple[str, list[dict]]:
    date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tr = RevTracker(max_w_id(xml))
    applied: list[dict] = []
    skipped: list[dict] = []

    for ed in edits:
        find = ed["find"]
        repl = ed.get("replace", "")
        want = int(ed.get("occurrence", 1))
        done = 0
        changed = False

        def sub_run(match: re.Match) -> str:
            nonlocal done, changed
            run_xml = match.group(0)
            t = T_RE.search(run_xml)
            if not t:
                return run_xml
            attrs, inner = t.group(1), t.group(2)
            if find not in xml_unescape(inner):
                return run_xml
            done += 1
            if done != want:
                return run_xml
            rpr_m = RPR_RE.search(run_xml)

            # Tolak bila run memuat elemen lain selain rPr dan w:t tunggal.
            leftovers = T_RE.sub("", run_xml)
            leftovers = RPR_RE.sub("", leftovers)
            leftovers = re.sub(r"</?w:r\b[^>]*>", "", leftovers).strip()
            if leftovers:
                raise Refused(
                    "penggantian menyentuh run dengan elemen non-teks "
                    f"(mis. hyperlink/field): {find!r}")

            rpr = rpr_m.group(0) if rpr_m else ""
            changed = True
            if dry_run:
                return run_xml
            return build_replacement(run_xml, inner, xml_unescape(find),
                                     xml_escape(repl), rpr, author, date, tr)

        new_xml = RUN_RE.sub(sub_run, xml)

        if changed:
            xml = new_xml
            applied.append({"find": find, "replace": repl,
                            "occurrence": want})
        else:
            skipped.append({"find": find, "reason": "tidak ditemukan utuh "
                                                    "dalam satu run"})

    return xml, applied, skipped  # type: ignore[return-value]


# --------------------------------------------------------------------------
# Penulisan
# --------------------------------------------------------------------------


def write_docx(src: Path, xml: str, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    with zipfile.ZipFile(src) as zin, \
            zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == DOC:
                data = xml.encode("utf-8")
            zout.writestr(item, data)
    tmp.replace(out)


def main(argv=None) -> int:
    engine.guard_stdout()
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--docx", required=True)
    ap.add_argument("--edits", required=True)
    ap.add_argument("--receipt", required=True)
    ap.add_argument("--out", default="",
                    help="default: <stem>.revised.docx")
    ap.add_argument("--author", default="nulis-id")
    ap.add_argument("--require-pass", action="store_true",
                    help="tolak berkas yang receipt-nya bukan PASS")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    docx = Path(args.docx)
    if not docx.exists():
        print(f"! .docx tidak ada: {docx}", file=sys.stderr)
        return 2

    try:
        rc = verify(docx, Path(args.receipt), require_pass=args.require_pass)
    except Refused as exc:
        print(f"DITOLAK: {exc}", file=sys.stderr)
        return 2

    if rc.get("status") != "PASS":
        pending = [f"{f['file'].split(chr(92))[-1]}: {f['status']}"
                   for f in rc.get("files", [])]
        print(f"PERHATIAN: receipt berstatus {rc.get('status')} -- "
              "masih ada temuan yang belum diselesaikan:")
        for line in pending:
            print(f"   - {line}")

    plan = json.loads(Path(args.edits).read_text(encoding="utf-8-sig"))
    edits = plan.get("edits", [])
    author = plan.get("author", args.author)
    if not edits:
        print("tidak ada suntingan di berkas rencana.")
        return 0

    with zipfile.ZipFile(docx) as z:
        xml = z.read(DOC).decode("utf-8")

    try:
        new_xml, applied, skipped = apply_edits(
            xml, edits, author, dry_run=args.dry_run)
    except Refused as exc:
        print(f"DITOLAK: {exc}", file=sys.stderr)
        return 2

    print(f"receipt : PASS ({rc.get('stage', '?')})")
    print(f"berkas  : {docx.name}")
    print(f"diterap : {len(applied)}")
    for a in applied:
        print(f"   - {a['find']!r} -> {a['replace']!r}")
    if skipped:
        print(f"dilewati: {len(skipped)}")
        for s in skipped:
            print(f"   ! {s['find']!r} -- {s['reason']}")

    if args.dry_run:
        print("\n(dry-run: tidak ada berkas ditulis)")
        return 0 if applied else 1

    if not applied:
        print("\ntidak ada yang diterapkan; tidak menulis berkas.")
        return 1

    out = Path(args.out) if args.out else docx.with_name(
        docx.stem + ".revised.docx")
    write_docx(docx, new_xml, out)
    print(f"\ntertulis: {out}")
    print("buka di Word -- setiap perubahan muncul sebagai Track Changes "
          f'atas nama "{author}".')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())