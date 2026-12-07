#!/usr/bin/env python3
"""make_docx.py -- buat .docx minimal dari daftar paragraf, tanpa dependensi.

Dipakai untuk pengujian rantai tulis-balik. Bukan pengganti python-docx untuk
produksi; hanya cukup untuk membangkitkan OOXML yang sah.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""


def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def document_xml(paragraphs: list[str]) -> str:
    body = []
    for p in paragraphs:
        body.append(
            '<w:p><w:pPr><w:rPr><w:sz w:val="24"/></w:rPr></w:pPr>'
            '<w:r><w:rPr><w:sz w:val="24"/></w:rPr>'
            f'<w:t xml:space="preserve">{esc(p)}</w:t></w:r></w:p>'
        )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<w:document '
        'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>" + "".join(body) + "</w:body></w:document>"
    )


def make(out: Path, paragraphs: list[str]) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/document.xml", document_xml(paragraphs))
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("pemakaian: python make_docx.py keluar.docx [paragraf...]")
        raise SystemExit(1)
    target = Path(sys.argv[1])
    paras = sys.argv[2:] or ["Paragraf contoh."]
    print(make(target, paras))