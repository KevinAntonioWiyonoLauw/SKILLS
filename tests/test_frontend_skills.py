"""Uji skill frontend: frontend-taste, frontend-motion, ui-registry.

Yang diuji bukan isi prosa (itu tugas manusia), tapi hal-hal yang bisa
dibuktikan mesin: frontmatter sah, setiap rujukan benar-benar ada, tidak ada
path absolut, ID aturan unik dan lengkap, pemindai bekerja, eval gagal kalau
pemindai buta.

Jalankan: python -m unittest discover -s tests -p "test_*.py"
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

FRONTEND_SKILLS = ("frontend-taste", "frontend-motion", "ui-registry")

sys.path.insert(0, str(ROOT / "tools"))

import build_index  # noqa: E402


def _load(name: str, path: Path):
    """Muat modul dari path dengan nama unik.

    `slop_scan` juga dipakai skill nulis-id, jadi mengimpornya lewat
    sys.path akan saling menimpa. Nama unik mencegah tabrakan itu.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# rules_ui harus ada di sys.modules sebelum slop_scan memuatnya.
_SCRIPTS = SKILLS / "frontend-taste" / "scripts"
rules_ui = _load("rules_ui_fe", _SCRIPTS / "rules_ui.py")
sys.modules["rules_ui"] = rules_ui
slop_scan = _load("slop_scan_fe", _SCRIPTS / "slop_scan.py")


def skill_dir(name: str) -> Path:
    return SKILLS / name


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


class TestFrontmatter(unittest.TestCase):
    def test_each_frontend_skill_exists(self):
        for name in FRONTEND_SKILLS:
            with self.subTest(skill=name):
                self.assertTrue((skill_dir(name) / "SKILL.md").exists(),
                                f"{name}/SKILL.md tidak ada")

    def test_name_matches_folder(self):
        for name in FRONTEND_SKILLS:
            meta = build_index.read_frontmatter(skill_dir(name) / "SKILL.md")
            with self.subTest(skill=name):
                self.assertEqual(meta.get("name"), name,
                                 "name harus sama dengan nama folder")

    def test_version_is_semver(self):
        for name in FRONTEND_SKILLS:
            meta = build_index.read_frontmatter(skill_dir(name) / "SKILL.md")
            with self.subTest(skill=name):
                self.assertRegex(meta.get("version", ""),
                                 r"^\d+\.\d+\.\d+$")

    def test_description_has_triggers_and_negative_scope(self):
        """Deskripsi yang baik menyebut pemicu DAN kapan tidak dipakai."""
        for name in FRONTEND_SKILLS:
            desc = build_index.read_frontmatter(
                skill_dir(name) / "SKILL.md").get("description", "")
            with self.subTest(skill=name):
                self.assertGreater(len(desc), 300, "deskripsi terlalu pendek")
                self.assertIn("Triggers on", desc)
                self.assertIn("NOT for", desc)


class TestReferencesResolve(unittest.TestCase):
    """Setiap path yang disebut SKILL.md harus benar-benar ada."""

    def test_referenced_files_exist(self):
        pattern = re.compile(r"`(references/[\w.-]+\.md|scripts/[\w.-]+\.py)`")
        for name in FRONTEND_SKILLS:
            base = skill_dir(name)
            text = read(base / "SKILL.md")
            for rel in sorted(set(pattern.findall(text))):
                with self.subTest(skill=name, file=rel):
                    self.assertTrue((base / rel).exists(),
                                    f"{name}: {rel} disebut tapi tidak ada")

    def test_no_absolute_paths(self):
        """Aturan portabilitas: skill harus jalan di mesin mana pun."""
        absolute = re.compile(r"(?:^|[\s`(])([A-Za-z]:\\|/home/|/Users/"
                              r"|/root/|\\\\wsl)")
        for name in FRONTEND_SKILLS:
            for f in sorted(skill_dir(name).rglob("*")):
                if not f.is_file() or f.suffix not in {".md", ".py"}:
                    continue
                with self.subTest(skill=name, file=f.name):
                    self.assertIsNone(absolute.search(read(f)),
                                      f"{f} memuat path absolut")

    def test_no_reference_to_other_projects(self):
        """Skill berdiri sendiri: tidak menunjuk proyek lain sebagai rujukan."""
        banned = re.compile(r"g-13|kurikulum-ilkom|G:\\Project", re.IGNORECASE)
        for name in FRONTEND_SKILLS:
            for f in sorted(skill_dir(name).rglob("*")):
                if not f.is_file() or f.suffix not in {".md", ".py"}:
                    continue
                with self.subTest(skill=name, file=f.name):
                    self.assertIsNone(banned.search(read(f)),
                                      f"{f} merujuk proyek lain")

    def test_links_are_https(self):
        for name in FRONTEND_SKILLS:
            for f in sorted(skill_dir(name).rglob("*.md")):
                with self.subTest(skill=name, file=f.name):
                    self.assertNotIn("http://", read(f),
                                     f"{f} memuat tautan http://")


class TestRuleCatalog(unittest.TestCase):
    def test_all_rule_ids_unique(self):
        ids = [r["id"] for r in rules_ui.RULES]
        ids += [r["id"] for r in rules_ui.PAIRED_RULES]
        ids += [r["id"] for r in rules_ui.MANUAL_ONLY]
        self.assertEqual(len(ids), len(set(ids)), "ada ID aturan ganda")

    def test_catalog_covers_ft001_to_ft040(self):
        known = {r["id"] for r in rules_ui.RULES}
        known |= {r["id"] for r in rules_ui.PAIRED_RULES}
        known |= {r["id"] for r in rules_ui.MANUAL_ONLY}
        expected = {f"FT{n:03d}" for n in range(1, 41)}
        self.assertEqual(known, expected,
                         f"selisih: {sorted(expected ^ known)}")

    def test_banned_md_documents_every_rule(self):
        text = read(skill_dir("frontend-taste") / "references" / "banned.md")
        for n in range(1, 41):
            rid = f"FT{n:03d}"
            with self.subTest(rule=rid):
                self.assertIn(rid, text, f"{rid} tidak ada di banned.md")

    def test_banned_md_has_three_parts_per_rule(self):
        """Format wajib: pola, AI (kenapa), GANTI (pengganti)."""
        text = read(skill_dir("frontend-taste") / "references" / "banned.md")
        for n in range(1, 41):
            rid = f"FT{n:03d}"
            start = text.find(f"### {rid}")
            self.assertGreaterEqual(start, 0, f"{rid} tanpa heading")
            nxt = text.find("### FT", start + 4)
            block = text[start: nxt if nxt > 0 else len(text)]
            with self.subTest(rule=rid):
                self.assertIn("**pola**", block, f"{rid} tanpa bagian pola")
                self.assertIn("**AI**", block, f"{rid} tanpa bagian AI")
                self.assertIn("**GANTI**", block, f"{rid} tanpa bagian GANTI")

    def test_scannable_rules_have_weight_and_fix(self):
        for rule in rules_ui.RULES + rules_ui.PAIRED_RULES:
            with self.subTest(rule=rule["id"]):
                self.assertIsInstance(rule["weight"], int)
                self.assertGreaterEqual(rule["weight"], 1)
                self.assertLessEqual(rule["weight"], 4)
                self.assertTrue(rule["fix"].strip())
                self.assertTrue(rule["message"].strip())


class TestScanner(unittest.TestCase):
    def test_scanner_flags_a_sloppy_file(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.html"
            p.write_text(
                '<div class="bg-gradient-to-r from-purple-500 to-pink-500 '
                'shadow-2xl transition-all h-screen">\n'
                '<img src="a.png">\n'
                '<button>Go</button>\n'
                '<p>Lorem ipsum dolor sit amet</p>\n'
                '<p>Unlock the power of seamless workflows</p>\n'
                "</div>\n", encoding="utf-8")
            res = slop_scan.scan(Path(td))
            ids = {f["id"] for f in res["findings"]}
            for expected in ("FT001", "FT007", "FT017", "FT020", "FT029",
                             "FT030", "FT036", "FT037"):
                with self.subTest(rule=expected):
                    self.assertIn(expected, ids)
            self.assertGreater(res["score"], 60)

    def test_scanner_passes_a_clean_file(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "good.html"
            p.write_text(
                "<!doctype html>\n"
                "<style>\n"
                ":root { --surface: #ffffff; --text: #1a1d21; }\n"
                "body { background: var(--surface); color: var(--text); }\n"
                "</style>\n"
                '<button type="button" aria-label="Simpan">Simpan</button>\n'
                '<img src="a.png" alt="Peta prasyarat">\n',
                encoding="utf-8")
            res = slop_scan.scan(Path(td))
            self.assertLess(res["score"], 15, res["findings"])

    def test_scanner_ignores_token_definitions(self):
        """Definisi token bukan pemakaian warna mentah."""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "tokens.css"
            p.write_text(":root {\n  --color-x: #7c3aed;\n}\n",
                         encoding="utf-8")
            res = slop_scan.scan(Path(td))
            ids = {f["id"] for f in res["findings"]}
            self.assertNotIn("FT003", ids)

    def test_scanner_skips_build_folders(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "node_modules" / "pkg"
            d.mkdir(parents=True)
            (d / "x.html").write_text(
                '<div class="shadow-2xl transition-all">Lorem ipsum</div>',
                encoding="utf-8")
            res = slop_scan.scan(Path(td))
            self.assertEqual(res["files"], 0)

    def test_scanner_is_deterministic(self):
        target = skill_dir("frontend-taste")
        a = slop_scan.scan(target)
        b = slop_scan.scan(target)
        self.assertEqual(a["score"], b["score"])

    def test_outline_none_with_focus_ring_is_not_flagged(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "ok.html"
            p.write_text(
                '<button class="outline-none focus-visible:ring-2 '
                'focus-visible:ring-offset-2">Go</button>\n',
                encoding="utf-8")
            res = slop_scan.scan(Path(td))
            ids = {f["id"] for f in res["findings"]}
            self.assertNotIn("FT024", ids)

    def test_outline_none_alone_is_flagged(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.html"
            p.write_text('<button class="outline-none">Go</button>\n',
                         encoding="utf-8")
            res = slop_scan.scan(Path(td))
            ids = {f["id"] for f in res["findings"]}
            self.assertIn("FT024", ids)


class TestUiEval(unittest.TestCase):
    """Eval harus membuktikan pemindai memisahkan mesin dari manusia."""

    def test_eval_pairs_exist(self):
        pairs = ROOT / "evals" / "ui"
        found = [p for p in pairs.iterdir() if p.is_dir()] if pairs.exists() else []
        self.assertGreaterEqual(len(found), 3, "butuh minimal 3 pasangan")
        for d in found:
            with self.subTest(pair=d.name):
                self.assertTrue((d / "mesin.html").exists())
                self.assertTrue((d / "manusia.html").exists())

    def test_machine_scores_much_higher_than_human(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "score_ui", ROOT / "evals" / "score_ui.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        res = mod.run(mod.DEFAULT_MIN_GAP)
        self.assertTrue(res["ok"],
                        "eval gagal: " + json.dumps(
                            [r for r in res["rows"] if not r["ok"]],
                            ensure_ascii=False, indent=2))


class TestSkillsAreIndexed(unittest.TestCase):
    def test_all_frontend_skills_in_index(self):
        entries, _ = build_index.collect()
        names = {e["name"] for e in entries}
        for name in FRONTEND_SKILLS:
            with self.subTest(skill=name):
                self.assertIn(name, names)

    def test_every_entry_lists_its_skill_md(self):
        entries, _ = build_index.collect()
        for e in entries:
            if e["name"] not in FRONTEND_SKILLS:
                continue
            with self.subTest(skill=e["name"]):
                self.assertIn("SKILL.md", e["files"])
                self.assertGreater(len(e["files"]), 1,
                                   "skill frontend harus punya references/")


if __name__ == "__main__":
    unittest.main()
