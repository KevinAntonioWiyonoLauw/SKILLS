#!/usr/bin/env python3
"""lint_id.py -- pemeriksa naskah Bahasa Indonesia (EYD V, laras akademik).

Pemakaian:
    python lint_id.py naskah.docx
    python lint_id.py bab1.md --stage draft
    python lint_id.py folder/ --json > hasil.json
    python lint_id.py naskah.md --only ID001,ID030
    python lint_id.py --list

Keluar: 0 bersih, 1 ada temuan di bawah ambang, 2 gagal ambang stage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import engine          # noqa: E402
import rules_id        # noqa: E402,F401  (impor untuk registrasi aturan)
import textio          # noqa: E402

SUPPORTED = {".txt", ".md", ".markdown", ".tex", ".latex", ".docx"}

SEV_BY_STAGE = {
    "draft": ("ERROR",),
    "revise": ("ERROR", "WARN"),
    "final": ("ERROR", "WARN", "INFO"),
}


def collect(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.suffix.lower() in SUPPORTED:
                    if any(part.startswith(".") for part in f.parts):
                        continue
                    out.append(f)
        elif p.is_file():
            out.append(p)
        else:
            print(f"! lewati, tidak ditemukan: {p}", file=sys.stderr)
    return out


def parse_codes(s: str | None) -> set[str]:
    if not s:
        return set()
    return {c.strip().upper() for c in s.split(",") if c.strip()}


def list_rules() -> None:
    print(f"{'KODE':<7} {'SEV':<6} {'KAT':<10} {'CONF':<7} RINGKASAN")
    print("-" * 88)
    for r in sorted(engine.RULES, key=lambda r: r.code):
        summary = r.summary or r.slug
        print(f"{r.code:<7} {r.severity:<6} {r.category:<10} "
              f"{r.confidence:<7} {summary}")
    print(f"\n{len(engine.RULES)} aturan terdaftar.")


def main(argv: list[str] | None = None) -> int:
    engine.guard_stdout()
    ap = argparse.ArgumentParser(
        description="Lint naskah Bahasa Indonesia: EYD V + laras akademik.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("paths", nargs="*", help="file atau folder")
    ap.add_argument("--stage", choices=("draft", "revise", "final"),
                    default="revise", help="ambang ketat (default: revise)")
    ap.add_argument("--lang", default="id", choices=("id", "en"))
    ap.add_argument("--json", action="store_true", help="keluaran JSON")
    ap.add_argument("--compact", action="store_true",
                    help="satu baris per temuan (TSV)")
    ap.add_argument("--only", default="", help="hanya kode ini (pisah koma)")
    ap.add_argument("--skip", default="", help="lewati kode ini (pisah koma)")
    ap.add_argument("--list", action="store_true", help="daftar aturan")
    ap.add_argument("--max-findings", type=int, default=0,
                    help="batasi jumlah temuan per file (0 = semua)")
    args = ap.parse_args(argv)

    if args.list:
        list_rules()
        return 0

    if not args.paths:
        ap.print_help()
        return 0

    files = collect(args.paths)
    if not files:
        print("tidak ada file yang bisa diperiksa.", file=sys.stderr)
        return 2

    worst = 0
    json_parts: list[str] = []

    for f in files:
        doc = textio.load(f)
        findings = engine.run(
            doc,
            stage=args.stage,
            lang=args.lang,
            enable=parse_codes(args.only),
            disable=parse_codes(args.skip),
        )
        if args.max_findings:
            findings = findings[: args.max_findings]
        rep = engine.Report(findings, doc, args.stage)

        if args.json:
            json_parts.append(rep.render_json())
        elif args.compact:
            header = f"# {f}"
            body = rep.render_compact()
            print(header)
            if body:
                print(body)
        else:
            print(rep.render_text())
            print()

        worst = max(worst, rep.exit_code())

    if args.json:
        if len(json_parts) == 1:
            print(json_parts[0])
        else:
            print("[\n" + ",\n".join(json_parts) + "\n]")

    return worst


if __name__ == "__main__":
    raise SystemExit(main())