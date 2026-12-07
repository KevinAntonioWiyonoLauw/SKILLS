"""engine.py -- inti mesin aturan: Finding, Context, registry, pelaporan."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import Callable, Iterable, Iterator

import textio

SEVERITIES = ("ERROR", "WARN", "INFO")
SEV_RANK = {"ERROR": 0, "WARN": 1, "INFO": 2}


# --------------------------------------------------------------------------
# Temuan
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str        # ERROR | WARN | INFO
    category: str
    line: int
    col: int
    excerpt: str
    message: str
    suggestion: str = ""
    confidence: str = "high"   # high | medium | low

    def sort_key(self) -> tuple:
        return (self.line, self.col, SEV_RANK.get(self.severity, 9), self.code)

    def as_dict(self) -> dict:
        return asdict(self)


# --------------------------------------------------------------------------
# Registry
# --------------------------------------------------------------------------


@dataclass
class Rule:
    code: str
    slug: str
    severity: str
    category: str
    confidence: str
    fn: Callable[["Context"], Iterable[Finding]]
    lang: str = "id"
    summary: str = ""


RULES: list[Rule] = []


def rule(code: str, slug: str, severity: str, category: str,
         lang: str = "id", confidence: str = "high", summary: str = ""):
    """Dekorator pendaftaran aturan."""

    def deco(fn: Callable[["Context"], Iterable[Finding]]):
        RULES.append(Rule(code=code, slug=slug, severity=severity,
                          category=category, confidence=confidence,
                          fn=fn, lang=lang, summary=summary))
        return fn

    return deco


# --------------------------------------------------------------------------
# Konteks
# --------------------------------------------------------------------------


class Context:
    """Wadah state lintas aturan, plus cache yang dihitung sekali."""

    def __init__(self, doc: textio.Document, stage: str = "revise",
                 lang: str = "id", enable: set[str] | None = None,
                 disable: set[str] | None = None):
        self.doc = doc
        self.stage = stage
        self.lang = lang
        self._enable = enable or set()
        self._disable = disable or set()

        self._sentence_lower: list[str] = [s.text.lower() for s in doc.sentences]
        self._para_lower: list[str] = [p.text.lower() for p in doc.paragraphs]
        self._word_freq: Counter[str] | None = None

        # hitung sekali: jumlah kalimat per paragraf
        self._sig_cache: dict[str, object] = {}

    # -- seleksi aturan ----------------------------------------------------

    def wants(self, r: Rule) -> bool:
        if r.lang != self.lang and r.lang != "*":
            return False
        if self._enable and r.code not in self._enable:
            return False
        if r.code in self._disable:
            return False
        return True

    # -- akses dokumen -----------------------------------------------------

    @property
    def sentences(self) -> list[textio.Sentence]:
        return self.doc.sentences

    @property
    def paragraphs(self) -> list[textio.Paragraph]:
        return self.doc.paragraphs

    def sentence_texts(self) -> list[str]:
        return [s.text for s in self.doc.sentences]

    def iter_pairs(self) -> Iterator[tuple[textio.Sentence, textio.Sentence]]:
        for a, b in zip(self.doc.sentences, self.doc.sentences[1:]):
            yield a, b

    # -- helper ------------------------------------------------------------

    def excerpt(self, text: str, start: int, end: int, pad: int = 30) -> str:
        lo = max(0, start - pad)
        hi = min(len(text), end + pad)
        s = text[lo:hi].replace("\n", " ").strip()
        if lo > 0:
            s = "…" + s
        if hi < len(text):
            s = s + "…"
        return s

    def make(self, code: str, severity: str, category: str,
             line: int, col: int, excerpt: str, message: str,
             suggestion: str = "", confidence: str = "high") -> Finding:
        return Finding(code=code, severity=severity, category=category,
                       line=line, col=col, excerpt=excerpt,
                       message=message, suggestion=suggestion,
                       confidence=confidence)

    def word_frequency(self) -> Counter[str]:
        if self._word_freq is None:
            c: Counter[str] = Counter()
            for s in self.doc.sentences:
                for w in re.findall(r"[a-zà-ÿ]+", s.text.lower()):
                    if len(w) > 3:
                        c[w] += 1
            self._word_freq = c
        return self._word_freq


# --------------------------------------------------------------------------
# Cek umum yang dipakai banyak aturan
# --------------------------------------------------------------------------

_ABBREV_TAIL = re.compile(r"([A-Za-z][\w.]*)\.$")


def is_abbreviation(text: str, dot_pos: int) -> bool:
    prefix = text[: dot_pos + 1]
    m = _ABBREV_TAIL.search(prefix)
    if not m:
        return False
    tok = m.group(1)
    if len(tok) == 1 and tok.isupper():
        return True
    return tok.lower() in textio._ABBREV


def sentence_of_safe_region(text: str) -> list[textio.Sentence]:
    return []


# --------------------------------------------------------------------------
# Pelaporan
# --------------------------------------------------------------------------


class Report:
    def __init__(self, findings: list[Finding], doc: textio.Document,
                 stage: str):
        self.findings = sorted(findings, key=lambda f: f.sort_key())
        self.doc = doc
        self.stage = stage

    def counts(self) -> dict[str, int]:
        c: Counter[str] = Counter(f.severity for f in self.findings)
        return {s: c.get(s, 0) for s in SEVERITIES}

    def by_category(self) -> dict[str, int]:
        return dict(Counter(f.category for f in self.findings))

    def exit_code(self) -> int:
        c = self.counts()
        if self.stage == "draft":
            return 2 if c["ERROR"] else (1 if c["WARN"] else 0)
        if self.stage == "revise":
            return 2 if (c["ERROR"] or c["WARN"]) else 0
        # final: apa pun temuan = gagal
        return 2 if self.findings else 0

    # -- keluaran ----------------------------------------------------------

    def render_text(self, width: int = 92) -> str:
        out: list[str] = []
        c = self.counts()
        d = self.doc
        rel = d.path.name
        out.append(f"== lint {rel}  [{d.fmt}, {self.stage}]")
        out.append(f"   {d.word_count} kata · {len(d.sentences)} kalimat · "
                   f"{len(d.paragraphs)} paragraf")
        for w in d.warnings:
            out.append(f"   ! {w}")
        out.append("")

        if not self.findings:
            out.append("   bersih. tidak ada temuan.")
            return "\n".join(out)

        last_line = None
        for f in self.findings:
            if last_line is not None and f.line != last_line:
                out.append("")
            last_line = f.line
            tag = f"{f.code} {f.severity:<5}"
            loc = f"{f.line}:{f.col}"
            out.append(f"  {tag} {loc:<9} {f.message}")
            if f.suggestion:
                out.append(f"  {'':<12} → {f.suggestion}")
            if f.excerpt:
                out.append(f"  {'':<12} “{_clip(f.excerpt, width - 16)}”")

        out.append("")
        out.append(f"   {c['ERROR']} error · {c['WARN']} warn · "
                   f"{c['INFO']} info")
        cats = self.by_category()
        if cats:
            parts = [f"{k}:{v}" for k, v in
                     sorted(cats.items(), key=lambda kv: -kv[1])]
            out.append("   kategori: " + ", ".join(parts))
        code_counts = Counter(f.code for f in self.findings)
        top = ", ".join(f"{k}×{v}" for k, v in code_counts.most_common(8))
        out.append("   terbanyak: " + top)
        return "\n".join(out)

    def render_json(self) -> str:
        return json.dumps(
            {
                "file": str(self.doc.path),
                "format": self.doc.fmt,
                "stage": self.stage,
                "stats": {
                    "words": self.doc.word_count,
                    "sentences": len(self.doc.sentences),
                    "paragraphs": len(self.doc.paragraphs),
                },
                "counts": self.counts(),
                "categories": self.by_category(),
                "warnings": self.doc.warnings,
                "findings": [f.as_dict() for f in self.findings],
            },
            ensure_ascii=False,
            indent=2,
        )

    def render_compact(self) -> str:
        """Satu baris per temuan: cocok untuk diparse agen."""
        lines = []
        for f in self.findings:
            lines.append(f"{f.code}\t{f.severity}\t{f.line}:{f.col}\t"
                         f"{f.message}\t{f.suggestion}")
        return "\n".join(lines)


def _clip(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def guard_stdout() -> None:
    """Paksa stdout UTF-8; konsol Windows default cp1252."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


# --------------------------------------------------------------------------
# Runner
# --------------------------------------------------------------------------


def run(doc: textio.Document, stage: str = "revise", lang: str = "id",
        enable: set[str] | None = None,
        disable: set[str] | None = None) -> list[Finding]:
    ctx = Context(doc, stage=stage, lang=lang, enable=enable,
                  disable=disable)
    findings: list[Finding] = []
    for r in RULES:
        if not ctx.wants(r):
            continue
        try:
            for f in r.fn(ctx):
                if f is not None:
                    findings.append(f)
        except Exception as exc:  # aturan rusak tidak boleh mematikan lint
            findings.append(
                Finding(
                    code="ENG999",
                    severity="INFO",
                    category="engine",
                    line=1, col=1,
                    excerpt="",
                    message=f"aturan {r.code} ({r.slug}) gagal: "
                            f"{type(exc).__name__}: {exc}",
                    suggestion="laporkan bug ini",
                    confidence="low",
                )
            )
    return findings