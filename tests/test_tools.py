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
            v1 = build_index.content_hash(d, files)
            (d / "scripts" / "a.py").write_text("print(1)\n",
                                                encoding="utf-8")
            files = build_index.iter_skill_files(d)
            v2 = build_index.content_hash(d, files)
            self.assertNotEqual(v1, v2)

    def test_parse_version(self):
        self.assertEqual(build_index.parse_version("1.2.3"), "1.2.3")
        self.assertEqual(build_index.parse_version(""), "0.0.0")
        self.assertEqual(build_index.parse_version("abc"), "0.0.0")
        self.assertEqual(build_index.parse_version("1.2"), "0.0.0")

    def test_split_version(self):
        self.assertEqual(build_index.split_version("1.2.3+abc"),
                         ("1.2.3", "abc"))
        self.assertEqual(build_index.split_version("1.2.3"), ("1.2.3", ""))

    def test_index_version_is_semver_plus_hash(self):
        entries, _ = build_index.collect()
        for e in entries:
            semver, digest = build_index.split_version(e["version"])
            self.assertRegex(semver, r"^\d+\.\d+\.\d+$")
            self.assertEqual(len(digest), 12)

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


class TestManifest(unittest.TestCase):
    def setUp(self):
        import _manifest
        self.m = _manifest

    def test_versions_of(self):
        idx = {"skills": [{"name": "a", "version": "1.0.0+aaa"},
                          {"name": "b", "version": "2.0.0+bbb"}]}
        self.assertEqual(self.m.versions_of(idx),
                         {"a": "1.0.0+aaa", "b": "2.0.0+bbb"})

    def test_versions_of_bad_input(self):
        self.assertEqual(self.m.versions_of(None), {})
        self.assertEqual(self.m.versions_of({}), {})

    def test_semver_and_hash_split(self):
        self.assertEqual(self.m.semver_of("1.2.3+abc"), "1.2.3")
        self.assertEqual(self.m.hash_of("1.2.3+abc"), "abc")
        self.assertEqual(self.m.semver_of("1.2.3"), "1.2.3")
        self.assertEqual(self.m.hash_of("1.2.3"), "")

    def test_record_and_persist(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / self.m.NAME
            data = self.m.load(p)
            self.m.record(data, "G:\\a\\skills", {"x": "1.0.0+aaa"})
            self.m.save(p, data)
            back = self.m.load(p)
            self.assertIn("G:/a/skills", back["sources"])
            self.assertEqual(back["sources"]["G:/a/skills"]["skills"],
                             {"x": "1.0.0+aaa"})

    def test_record_keeps_registered_date(self):
        data = self.m.load(Path("/nonexistent/x.json"))
        self.m.record(data, "s", {"a": "1"})
        first = data["sources"]["s"]["registered"]
        self.m.record(data, "s", {"a": "2"})
        self.assertEqual(data["sources"]["s"]["registered"], first)
        self.assertEqual(data["sources"]["s"]["skills"], {"a": "2"})

    def test_forget(self):
        data = self.m.load(Path("/nonexistent/x.json"))
        self.m.record(data, "s", {"a": "1"})
        self.m.forget(data, "s")
        self.assertNotIn("s", data["sources"])

    def test_path_for_sits_beside_config(self):
        p = self.m.path_for("C:/cfg/opencode.json")
        self.assertEqual(p.name, self.m.NAME)
        self.assertEqual(p.parent.name, "cfg")


class TestUpdate(unittest.TestCase):
    def setUp(self):
        import update
        self.u = update

    def test_compare_new(self):
        rows = self.u.compare({}, {"a": "1.0.0+x"})
        self.assertEqual(rows[0]["status"], "baru")
        self.assertTrue(rows[0]["changed"])

    def test_compare_identical(self):
        rows = self.u.compare({"a": "1.0.0+x"}, {"a": "1.0.0+x"})
        self.assertEqual(rows[0]["status"], "terkini")
        self.assertFalse(rows[0]["changed"])

    def test_compare_semver_bump(self):
        rows = self.u.compare({"a": "1.0.0+x"}, {"a": "1.1.0+y"})
        self.assertIn("1.0.0", rows[0]["status"])
        self.assertIn("1.1.0", rows[0]["status"])
        self.assertTrue(rows[0]["changed"])

    def test_compare_content_only_change(self):
        rows = self.u.compare({"a": "1.0.0+x"}, {"a": "1.0.0+y"})
        self.assertEqual(rows[0]["status"], "isi berubah")
        self.assertTrue(rows[0]["changed"])

    def test_compare_missing(self):
        rows = self.u.compare({"a": "1.0.0+x"}, {})
        self.assertEqual(rows[0]["status"], "hilang")

    def test_git_pull_rejects_non_repo(self):
        with tempfile.TemporaryDirectory() as td:
            ok, msg = self.u.git_pull(str(Path(td) / "skills"))
            self.assertFalse(ok)
            self.assertIn("bukan repo git", msg)

    def test_rebuild_index_missing_tool(self):
        with tempfile.TemporaryDirectory() as td:
            ok, msg = self.u.rebuild_index(str(Path(td) / "skills"))
            self.assertFalse(ok)
            self.assertIn("build_index", msg)


class TestVersionTool(unittest.TestCase):
    def setUp(self):
        import version
        self.v = version

    def test_bump_patch(self):
        self.assertEqual(self.v.bump("1.2.3", "patch"), "1.2.4")

    def test_bump_minor(self):
        self.assertEqual(self.v.bump("1.2.3", "minor"), "1.3.0")

    def test_bump_major(self):
        self.assertEqual(self.v.bump("1.2.3", "major"), "2.0.0")

    def test_bump_rejects_invalid(self):
        with self.assertRaises(ValueError):
            self.v.bump("1.2", "patch")

    def test_read_write_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "SKILL.md"
            p.write_text("---\nname: x\nversion: 1.0.0\n---\n\nisi\n",
                         encoding="utf-8")
            self.assertEqual(self.v.read_version(p), "1.0.0")
            self.v.write_version(p, "1.1.0")
            self.assertEqual(self.v.read_version(p), "1.1.0")
            self.assertIn("isi", p.read_text(encoding="utf-8"))

    def test_write_inserts_when_absent(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "SKILL.md"
            p.write_text("---\nname: x\n---\n\nisi\n", encoding="utf-8")
            self.v.write_version(p, "0.1.0")
            self.assertEqual(self.v.read_version(p), "0.1.0")

    def test_read_missing_returns_none(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "SKILL.md"
            p.write_text("---\nname: x\n---\n", encoding="utf-8")
            self.assertIsNone(self.v.read_version(p))

    def test_repo_skills_have_valid_semver(self):
        for d in self.v.skill_dirs():
            v = self.v.read_version(d / "SKILL.md")
            self.assertIsNotNone(v, f"{d.name} tanpa version")
            self.assertRegex(v, r"^\d+\.\d+\.\d+$", f"{d.name}: {v}")


if __name__ == "__main__":
    unittest.main(verbosity=2)