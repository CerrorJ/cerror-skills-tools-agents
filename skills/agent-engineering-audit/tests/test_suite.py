import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import collect
import comments


class SuiteTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()
        (self.root / "README.md").write_text("30s\nexample\ntext\n", encoding="utf-8")
        (self.root / "main.ts").write_text("timeout(5000)\nconst unused=1\n", encoding="utf-8")
        guide = (SKILL / "references/output.md").read_text(encoding="utf-8")
        self.code, self.doc = map(json.loads, re.findall(r"```json\n(.*?)\n```", guide, re.S))

    def run_reports(self, *items, expected=None, manifest=None):
        lines = [item if isinstance(item, str) else json.dumps(item) for item in items]
        return collect.collect(lines, self.root, expected or collect.ROLES, manifest or [])

    def test_documented_results_for_all_roles(self):
        collect.Draft202012Validator.check_schema(collect.SCHEMA)
        items = [dict(self.code, agent=r) for r in collect.ROLES if r != self.doc["agent"]]
        result = self.run_reports(*items, self.doc)
        self.assertFalse(result["errors"] or result["missing"])
        self.assertEqual((result["unique_files"], result["overlap_files"]), (2, 1))

    def test_wrong_branch_and_blank_evidence(self):
        self.code["findings"][0]["evidence"] = "   "
        del self.doc["claimed_behaviors"]
        bad = [self.code, self.doc, dict(self.doc, agent="other"), dict(self.doc, claimed_behaviors=1)]
        self.assertEqual(len(self.run_reports(*bad)["errors"]), len(bad))

    def test_partial_and_broken_lines_preserve_success(self):
        self.doc.update(status="partial", skipped_scope=["docs unavailable"])
        result = self.run_reports("bad JSON", self.code, self.doc, self.code, '{"agent":[]}')
        self.assertEqual(len(result["errors"]), 3)
        self.assertEqual(len(result["accepted"]), 2)
        self.assertEqual(result["partial"], [self.doc["agent"]])
        self.assertEqual(len(result["missing"]), 3)

    def test_partial_requires_reason_and_complete_requires_coverage(self):
        wrong = [dict(self.doc, status="partial"), dict(self.doc, audited_files=[]),
                 dict(self.doc, skipped_scope=["not read"])]
        self.assertEqual(len(self.run_reports(*wrong)["errors"]), len(wrong))

    def test_mismatched_role_and_duplicate_keys(self):
        duplicate = '{"agent":"audit-doc-extractor","agent":"audit-doc-extractor"}'
        result = self.run_reports(self.code, duplicate, expected=[self.doc["agent"]])
        self.assertEqual(len(result["errors"]), 2)
        self.assertEqual(result["missing"], [self.doc["agent"]])

    def test_manifest_ids_and_bounds(self):
        self.code["audited_files"] = [1]
        self.assertFalse(self.run_reports(self.code, manifest=["main.ts"])["errors"])
        self.assertTrue(self.run_reports(self.code)["errors"])
        self.code["audited_files"] = [1, "main.ts"]
        self.assertTrue(self.run_reports(self.code, manifest=["main.ts"])["errors"])

    def test_reject_unsafe_and_missing_paths(self):
        for name in ["../outside", "/tmp/out", "C:/Windows/file", "absent.ts", "README.md"]:
            self.code["audited_files"] = [name]
            self.assertTrue(self.run_reports(self.code)["errors"], name)

    def test_evidence_line_bounds(self):
        self.doc["comment_hygiene"][0]["end_line"] = 1
        self.code["findings"][0]["line"] = 3
        self.assertEqual(len(self.run_reports(self.code, self.doc)["errors"]), 2)

    def test_collect_cli(self):
        cmd = [sys.executable, "-I", "-B", str(SKILL / "scripts/collect.py"),
               "--root", str(self.root), "--expect", self.doc["agent"]]
        for data, status in [(json.dumps(self.doc), 0), ("", 1), ("{", 1)]:
            result = subprocess.run(cmd, input=data, capture_output=True, encoding="utf-8", timeout=15)
            self.assertEqual(result.returncode, status, result.stderr)
            self.assertEqual(bool(json.loads(result.stdout)["missing"]), bool(status))

    def test_long_repeat_and_private_text(self):
        path = self.root / "sample.ts"
        line = "// " + "内部说明" * 16 + "\n"
        path.write_text(line + "run()\n" + line + "go()\n" + "// note\n" * 8, encoding="utf-8")
        result = comments.scan(self.root, [path, path])
        a, b, c = result["candidates"]
        self.assertEqual(a["repeat_group"], b["repeat_group"])
        self.assertEqual((c["line"], c["end_line"]), (5, 12))
        self.assertNotIn("内部说明", json.dumps(result, ensure_ascii=False))

    def test_python_strings_are_not_comments(self):
        path = self.root / "demo.py"
        body = "说明" * 160
        path.write_text(f'"""{body}"""\nx = """#{body}"""\n# short\n', encoding="utf-8")
        report = comments.scan(self.root, [path, self.root / "README.md"])
        self.assertEqual([item["kind"] for item in report["candidates"]], ["docstring"])
        self.assertEqual(len(report["skipped"]), 1)

    def test_multiline_comment_cli(self):
        path = self.root / "main.ts"
        path.write_text("fn()\n/*\n" + " * old\n" * 6 + " */\n", encoding="utf-8")
        cmd = [sys.executable, "-I", "-B", str(SKILL / "scripts/comments.py"),
               "--root", str(self.root), path.name]
        report = json.loads(subprocess.check_output(cmd, timeout=10))
        item, = report["candidates"]
        self.assertEqual((item["line"], item["end_line"]), (2, 9))

    def test_single_entry_and_role_references(self):
        self.assertEqual(list(SKILL.rglob("SKILL.md")), [SKILL / "SKILL.md"])
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("\nname: agent-engineering-audit\n", entry)
        for role in collect.ROLES:
            guide = SKILL / "references" / (role + ".md")
            self.assertIn(guide.relative_to(SKILL).as_posix(), entry)
            self.assertIn(role, guide.read_text(encoding="utf-8"))

    def test_local_links(self):
        for file in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)#]+)\)", file.read_text(encoding="utf-8")):
                if "://" not in link:
                    dest = (file.parent / link).resolve()
                    self.assertTrue(dest.is_relative_to(SKILL) and dest.is_file(), (file, link))
