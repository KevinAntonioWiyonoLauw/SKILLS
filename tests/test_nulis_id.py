"""Uji regresi nulis-id. Jalankan: python -m unittest discover -s tests -v"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "nulis-id" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT / "tests"))

import engine          # noqa: E402
import rules_id        # noqa: E402,F401
import slop_scan       # noqa: E402
import specificity_gate  # noqa: E402
import textio          # noqa: E402

FIX = ROOT / "tests" / "fixtures"


class TestExtraction(unittest.TestCase):
    def test_markdown_paragraphs(self):
        doc = textio.load(FIX / "draf_baik.md")
        self.assertGreaterEqual(len(doc.paragraphs), 3)
        self.assertGreater(doc.word_count, 150)

    def test_heading_not_prose(self):
        doc = textio.load(FIX / "draf_baik.md")
        self.assertNotIn("Draf Uji", doc.sentences[0].text[:12])

    def test_sentence_split_keeps_decimal_together(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                         encoding="utf-8") as fh:
            fh.write("Nilai 0,95 tercapai. Lalu naik ke 0,97.")
            path = Path(fh.name)
        doc = textio.load(path)
        self.assertEqual(len(doc.sentences), 2)
        path.unlink()

    def test_abbreviation_not_sentence_end(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                         encoding="utf-8") as fh:
            fh.write("Lihat Tabel 3, hlm. 45 untuk rincian.")
            path = Path(fh.name)
        doc = textio.load(path)
        self.assertEqual(len(doc.sentences), 1)
        path.unlink()

    def test_tex_strips_commands(self):
        with tempfile.NamedTemporaryFile("w", suffix=".tex", delete=False,
                                         encoding="utf-8") as fh:
            fh.write("\\section{Hasil}\nData dianalisis. "
                     "\\cite{santoso2024} Nilai naik.\n")
            path = Path(fh.name)
        doc = textio.load(path)
        text = doc.text
        self.assertIn("Data dianalisis", text)
        self.assertNotIn("\\cite", text)
        path.unlink()


class TestRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bad = textio.load(FIX / "draf_buruk.md")
        cls.good = textio.load(FIX / "draf_baik.md")
        cls.bad_f = engine.run(cls.bad, stage="revise")
        cls.good_f = engine.run(cls.good, stage="revise")

    def codes(self, findings):
        return {f.code for f in findings}

    def test_bad_draft_has_errors(self):
        self.assertGreater(
            len([f for f in self.bad_f if f.severity == "ERROR"]), 5)

    def test_good_draft_clean(self):
        errors = [f for f in self.good_f if f.severity == "ERROR"]
        warns = [f for f in self.good_f if f.severity == "WARN"]
        self.assertEqual(errors, [], f"error tak terduga: {errors}")
        self.assertEqual(warns, [], f"warn tak terduga: {warns}")

    def test_calque_di_mana(self):
        self.assertIn("ID001", self.codes(self.bad_f))

    def test_yang_mana(self):
        self.assertIn("ID002", self.codes(self.bad_f))

    def test_di_prefix_joined(self):
        self.assertIn("ID003", self.codes(self.bad_f))

    def test_di_prefix_separated(self):
        self.assertIn("ID004", self.codes(self.bad_f))

    def test_decimal_comma(self):
        self.assertIn("ID005", self.codes(self.bad_f))

    def test_colloquial(self):
        self.assertIn("ID030", self.codes(self.bad_f))

    def test_hype(self):
        self.assertIn("ID061", self.codes(self.bad_f))

    def test_hedge(self):
        self.assertIn("ID060", self.codes(self.bad_f))

    def test_paragraph_opener_repeat(self):
        self.assertIn("ID050", self.codes(self.bad_f))

    def test_no_false_positive_antar(self):
        # "antar layanan" sengaja tidak ditandai: terlalu diperdebatkan
        hits = [f for f in self.good_f if f.code == "ID010"]
        self.assertEqual(hits, [])

    def test_rule_count_stable(self):
        self.assertGreaterEqual(len(engine.RULES), 50)

    def test_disable_filter(self):
        f = engine.run(self.bad, stage="revise", disable={"ID030"})
        self.assertNotIn("ID030", self.codes(f))

    def test_only_filter(self):
        f = engine.run(self.bad, stage="revise", enable={"ID001"})
        self.assertEqual(self.codes(f) - {"ENG999"}, {"ID001"})


class TestSpecificity(unittest.TestCase):
    def test_good_passes(self):
        res = specificity_gate.scan(textio.load(FIX / "draf_baik.md"))
        self.assertEqual(res["verdict"], "PASS")
        self.assertEqual(res["unverified"], 0)

    def test_bad_fails(self):
        res = specificity_gate.scan(textio.load(FIX / "draf_buruk.md"))
        self.assertEqual(res["verdict"], "UNVERIFIED")
        self.assertGreater(res["unverified"], 0)

    def test_superlative_needs_direct_evidence(self):
        res = specificity_gate.scan(textio.load(FIX / "draf_buruk.md"))
        kinds = {t for it in res["items"] for t in it["claim_types"]}
        self.assertIn("superlatif", kinds)

    def test_opt_out_marker(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                         encoding="utf-8") as fh:
            fh.write("Model ini paling akurat [penulis].")
            path = Path(fh.name)
        res = specificity_gate.scan(textio.load(path))
        self.assertEqual(res["unverified"], 0)
        path.unlink()

    def test_borrowed_citation_excuses(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                         encoding="utf-8") as fh:
            fh.write("Temuan ini sejalan dengan Santoso (2024). "
                     "Sistem menjadi lebih cepat.")
            path = Path(fh.name)
        res = specificity_gate.scan(textio.load(path))
        self.assertEqual(res["unverified"], 0)
        path.unlink()


class TestSlop(unittest.TestCase):
    def test_bad_scores_higher(self):
        cat = slop_scan.load_catalog()
        bad = slop_scan.scan(textio.load(FIX / "draf_buruk.md"), cat)
        good = slop_scan.scan(textio.load(FIX / "draf_baik.md"), cat)
        self.assertGreater(bad["score"], good["score"])
        self.assertGreater(bad["score"], 80)
        self.assertLess(good["score"], 20)

    def test_band_labels(self):
        self.assertEqual(slop_scan.band_for(5)[0], "bersih")
        self.assertEqual(slop_scan.band_for(25)[0], "ringan")
        self.assertEqual(slop_scan.band_for(50)[0], "sedang")
        self.assertEqual(slop_scan.band_for(70)[0], "berat")
        self.assertEqual(slop_scan.band_for(95)[0], "fatal")

    def test_catalog_valid(self):
        cat = slop_scan.load_catalog()
        for e in cat["entries"]:
            self.assertIn("phrase", e)
            self.assertIn("weight", e)
            self.assertGreaterEqual(e["weight"], 1)


class TestDocxRoundtrip(unittest.TestCase):
    def test_write_and_read(self):
        import make_docx
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "x.docx"
            make_docx.make(src, ["Sistem di analisis.", "Data valid."])
            doc = textio.load(src)
            self.assertIn("di analisis", doc.text)
            f = engine.run(doc, stage="revise")
            self.assertIn("ID004", {x.code for x in f})

    def test_track_changes_requires_receipt(self):
        import docx_track_changes as dtc
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "x.docx"
            import make_docx
            make_docx.make(src, ["Sistem di analisis."])
            bogus = Path(td) / "receipt.json"
            bogus.write_text(json.dumps({"status": "PASS", "files": []}),
                             encoding="utf-8")
            with self.assertRaises(dtc.Refused):
                dtc.verify(src, bogus)

    def test_track_changes_rejects_hash_mismatch(self):
        import docx_track_changes as dtc
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "x.docx"
            import make_docx
            make_docx.make(src, ["Sistem di analisis."])
            rc = Path(td) / "receipt.json"
            rc.write_text(json.dumps({
                "status": "PASS",
                "files": [{"file": str(src), "sha256": "0" * 64}],
            }), encoding="utf-8")
            with self.assertRaises(dtc.Refused):
                dtc.verify(src, rc, require_pass=True)

    def test_track_changes_produces_ins_del(self):
        import docx_track_changes as dtc
        import hashlib
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "x.docx"
            import make_docx
            make_docx.make(src, ["Sistem di analisis."])
            digest = hashlib.sha256(src.read_bytes()).hexdigest()
            rc = Path(td) / "receipt.json"
            rc.write_text(json.dumps({
                "status": "PASS", "stage": "revise",
                "files": [{"file": str(src), "sha256": digest}],
            }), encoding="utf-8")

            plan = Path(td) / "edits.json"
            plan.write_text(json.dumps({"edits": [
                {"find": "di analisis", "replace": "dianalisis"}]}),
                encoding="utf-8")

            dtc.verify(src, rc, require_pass=True)
            with zipfile.ZipFile(src) as z:
                xml = z.read("word/document.xml").decode("utf-8")
            new_xml, applied, skipped = dtc.apply_edits(
                xml, [{"find": "di analisis", "replace": "dianalisis"}],
                "uji")
            self.assertEqual(len(applied), 1)
            self.assertIn("<w:del ", new_xml)
            self.assertIn("<w:ins ", new_xml)
            self.assertIn("dianalisis", new_xml)
            self.assertIn("<w:delText", new_xml)


class TestTerminology(unittest.TestCase):
    def test_ledger_roundtrip(self):
        import terminology_ledger as tl
        with tempfile.TemporaryDirectory() as td:
            lg = Path(td) / "istilah.json"
            data = {"version": 1, "terms": []}
            data["terms"].append({
                "term": "cache", "locked": True,
                "variants": ["memori singgahan"],
                "forbidden": ["cache memory"], "note": "",
            })
            tl.save_ledger(lg, data)
            back = tl.load_ledger(lg)
            self.assertEqual(back["terms"][0]["term"], "cache")


if __name__ == "__main__":
    unittest.main(verbosity=2)