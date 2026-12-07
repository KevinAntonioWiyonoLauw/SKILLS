"""Uji tools/: build_index.py dan install.py.

Jalankan: python -m unittest discover -s tests -p "test_*.py"
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_index  # noqa: E402
import install      # noqa: E402


class TestBuildIndex(unittest.TestCase):
    def test_discovers_repo_skills(self):
        entries, problems = build_index.collect()
        names = {e["name"] for e in entries}
        self.assertIn("nulis-id", names)
        self.assertIn("review-naskah", names)
        self.assertEqual(problems, [], f"masalah: {problems}")

    def test_every_entry_has_skill_md(self):
        entries, _ = build_index.collect()
        for e in entries:
            self.assertIn("SKILL.md", e["files"], e["name"])
            self.assertGreaterEqual(len(e["files"]), 1)

    def test_version_is_stable(self):
        a, _ = build_index.collect()
        b, _ = build_index.collect()
        self.assertEqual([e["version"] for e in a],
                         [e["version"] for e in b])

    def test_version_changes_with_content(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "demo"
            (d / "scripts").mkdir(parents=True)
            (d / "SKILL.md").write_text("---\nname: demo\n---\n",
                                        encoding="utf-8")
            files = build_index.iter_skill_files(d)
            v1 = build_index.content_version(d, files)
            (d / "scripts" / "a.py").write_text("print(1)\n",
                                                encoding="utf-8")
            files = build_index.iter_skill_files(d)
            v2 = build_index.content_version(d, files)
            self.assertNotEqual(v1, v2)

    def test_skips_pycache(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "demo"
            (d / "__pycache__").mkdir(parents=True)
            (d / "SKILL.md").write_text("x", encoding="utf-8")
            (d / "__pycache__" / "a.pyc").write_text("x", encoding="utf-8")
            files = build_index.iter_skill_files(d)
            self.assertEqual([f.name for f in files], ["SKILL.md"])

    def test_frontmatter_parsing(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "SKILL.md"
            p.write_text(
                "---\nname: Demo\ndescription: >\n  baris satu\n  baris dua\n"
                "license: MIT\n---\n\nisi\n", encoding="utf-8")
            meta = build_index.read_frontmatter(p)
            self.assertEqual(meta["name"], "Demo")
            self.assertIn("baris satu", meta["description"])
            self.assertEqual(meta["license"], "MIT")

    def test_index_matches_disk(self):
        entries, _ = build_index.collect()
        expected = json.dumps({"skills": entries}, ensure_ascii=False,
                              indent=2) + "\n"
        actual = build_index.INDEX.read_text(encoding="utf-8")
        self.assertEqual(actual, expected,
                         "index.json basi — jalankan tools/build_index.py")


class TestInstall(unittest.TestCase):
    def test_normalise_windows_path(self):
        self.assertEqual(
            install.normalise(r"G:\Project\SKILLS\skills"),
            "G:/Project/SKILLS/skills")

    def test_normalise_strips_trailing_slash(self):
        self.assertEqual(
            install.normalise("https://x.github.io/r/skills/"),
            "https://x.github.io/r/skills")

    def test_apply_on_empty(self):
        data, action = install.apply_entry({}, "G:/a/skills")
        self.assertEqual(data["skills"], ["G:/a/skills"])
        self.assertIn("kunci baru", action)

    def test_apply_preserves_other_keys(self):
        base = {"model": "x/y", "provider": {"a": 1}}
        data, _ = install.apply_entry(dict(base), "G:/a/skills")
        self.assertEqual(data["model"], "x/y")
        self.assertEqual(data["provider"], {"a": 1})

    def test_apply_is_idempotent(self):
        data, _ = install.apply_entry({}, "G:/a/skills")
        data, action = install.apply_entry(data, "G:/a/skills")
        self.assertEqual(data["skills"], ["G:/a/skills"])
        self.assertEqual(action, "sudah terpasang")

    def test_apply_appends_to_existing(self):
        data = {"skills": ["/other"]}
        data, action = install.apply_entry(data, "G:/a/skills")
        self.assertEqual(data["skills"], ["/other", "G:/a/skills"])
        self.assertIn("array", action)

    def test_remove_entry(self):
        data = {"skills": ["/other", "G:/a/skills"], "model": "m"}
        data, action = install.remove_entry(data, "G:/a/skills")
        self.assertEqual(data["skills"], ["/other"])
        self.assertEqual(data["model"], "m")
        self.assertEqual(action, "dicabut")

    def test_remove_last_drops_key(self):
        data = {"skills": ["G:/a/skills"]}
        data, _ = install.remove_entry(data, "G:/a/skills")
        self.assertNotIn("skills", data)

    def test_read_plain_json(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "opencode.json"
            p.write_text('{"model": "x/y"}', encoding="utf-8")
            self.assertEqual(install.read_config(p)["model"], "x/y")

    def test_read_refuses_commented_json(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "opencode.json"
            p.write_text('{\n  // komentar\n  "model": "x/y"\n}',
                         encoding="utf-8")
            with self.assertRaises(install.CommentedConfig):
                install.read_config(p)

    def test_strip_jsonc(self):
        raw = '{\n// a\n"k": "v", // b\n"n": 1,\n}'
        parsed = json.loads(install._strip_jsonc(raw))
        self.assertEqual(parsed, {"k": "v", "n": 1})

    def test_strip_jsonc_keeps_slashes_in_strings(self):
        raw = '{"url": "https://x/y"}'
        self.assertEqual(json.loads(install._strip_jsonc(raw))["url"],
                         "https://x/y")

    def test_verify_source_rejects_missing(self):
        ok, _ = install.verify_source("/tidak/ada/folder")
        self.assertFalse(ok)

    def test_verify_source_accepts_repo_skills(self):
        ok, detail = install.verify_source(str(ROOT / "skills"))
        self.assertTrue(ok, detail)
        self.assertIn("nulis-id", detail)

    def test_resolve_config_explicit(self):
        p = install.resolve_config("C:/tmp/x.json", False)
        self.assertEqual(str(p).replace("\\", "/"), "C:/tmp/x.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)