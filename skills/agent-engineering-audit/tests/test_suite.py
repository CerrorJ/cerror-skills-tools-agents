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
        items = [self.code]
        for role in collect.ROLES:
            if role in (self.code["agent"], self.doc["agent"]):
                continue
            items.append(dict(self.code, agent=role, findings=[], not_applicable={},
                              checked_dimensions={key: "fixture main.ts" for key in collect.DIMENSIONS[role]}))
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
        self.assertEqual(report["skipped"], [])
        self.assertEqual(report["warnings"], [])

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

    def test_global_questions_and_gaps_without_fake_locations(self):
        self.code.update(
            open_questions=[dict(dimension="D02", question="是否允许部分交付？", verification="查验收标准")],
            missing_capabilities=[dict(dimension="F02", capability="响应校验", scope="所有消费端",
                                       evidence="所有消费者直接使用解析结果", impact="格式漂移",
                                       verification="检查部署侧适配器", severity="Major",
                                       certainty="NeedsRuntimeVerification")])
        result = self.run_reports(self.code, expected=[self.code["agent"]])
        self.assertEqual(result["errors"], [])
        summary = result["accepted"][self.code["agent"]]
        self.assertEqual((summary["gaps"], summary["questions"]), (1, 1))
        self.code["missing_capabilities"][0]["evidence"] = " "
        self.assertTrue(self.run_reports(self.code)["errors"])

    def test_not_applicable_requires_reason_and_no_claims(self):
        for record in (self.code, self.doc):
            role = record["agent"]
            empty = {key: [] for key, value in record.items() if isinstance(value, list)}
            item = dict(empty, agent=role, status="not_applicable", checked_dimensions={})
            self.assertTrue(self.run_reports(item)["errors"])
            item["reason"] = "no files in scope"
            result = self.run_reports(item, expected=[role])
            self.assertFalse(result["errors"] or result["partial"] or result["missing"])
            self.assertEqual(result["unique_files"], 0)
            verified = self.run_reports(dict(item, audited_files=["main.ts"]), expected=[role])
            self.assertEqual(verified["unique_files"], 1)
            self.assertFalse(verified["errors"])
            self.assertTrue(self.run_reports(dict(item, reason=" "))["errors"])
            key = "findings" if record is self.code else "claimed_behaviors"
            self.assertTrue(self.run_reports(dict(item, **{key: record[key]}))["errors"])

    def test_secondary_locations_checked_against_audited_files(self):
        record = self.code["findings"][0]
        location = dict(file="README.md", line=2, end_line=3, context="called from")
        record.update(related_locations=[location])
        self.assertTrue(self.run_reports(self.code)["errors"])
        self.code["audited_files"].append("README.md")
        self.assertFalse(self.run_reports(self.code)["errors"])
        location["end_line"] = 4
        self.assertTrue(self.run_reports(self.code)["errors"])
        location["end_line"] = 3
        record["end_line"] = 1
        self.assertTrue(self.run_reports(self.code)["errors"])

    def test_no_silent_coverage_loss(self):
        role = self.doc["agent"]
        del self.doc["checked_dimensions"]["A03"]
        self.assertTrue(self.run_reports(self.doc)["errors"])
        self.doc.update(status="partial", skipped_scope=["A03 timed out"])
        partial = self.run_reports(self.doc)
        self.assertEqual(partial["accepted"][role]["unchecked"], ["A03"])
        self.doc["not_applicable"]["A01"] = "conflict"
        self.assertTrue(self.run_reports(self.doc)["errors"])
        self.code["findings"][0]["dimension"] = "D10"
        self.assertTrue(self.run_reports(self.code)["errors"])

    def test_narrow_plan_cli_and_role_mismatch(self):
        role = self.doc["agent"]
        plan = self.root / "plan.json"
        item = dict(self.doc, checked_dimensions={"A03": "READ metadata"}, not_applicable={},
                    claimed_behaviors=[])
        cmd = [sys.executable, "-I", "-B", str(SKILL / "scripts/collect.py"),
               "--root", str(self.root), "--expect", role, "--plan", str(plan)]
        for ids, code in [(["A03"], 0), (["A03", "A01"], 1), (["D04"], 2), ([], 2)]:
            plan.write_text(json.dumps({role: ids}), encoding="utf-8")
            result = subprocess.run(cmd, input=json.dumps(item), capture_output=True,
                                    encoding="utf-8", timeout=15)
            self.assertEqual(result.returncode, code, result.stderr)

    def test_design_owners_and_dimension_catalog(self):
        matrix = (SKILL / "references/design.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| (D\d+) [^|]+\| (\S+) \| (\S+) \|", matrix, re.M)
        self.assertEqual(len(rows), 24)
        self.assertEqual({key for key, *_ in rows}, {f"D{i:02}" for i in range(1, 25)})
        owners = dict(re.findall(r"\[([^\]]+)\]\((audit-[\w-]+)\.md\)", matrix))
        for key, owner, support in rows:
            self.assertNotEqual(owner, support)
            self.assertIn(support, owners)
            self.assertIn(key, collect.DIMENSIONS[owners[owner]])
        seen = set()
        for role, keys in collect.DIMENSIONS.items():
            text = (SKILL / "references" / (role + ".md")).read_text(encoding="utf-8")
            self.assertEqual(set(re.findall(r"^- ([A-Z]\d\d) ", text, re.M)), keys)
            self.assertFalse(seen & keys)
            seen.update(keys)

    def test_js_template_and_unclosed_real_comment(self):
        path = self.root / "main.ts"
        path.write_text("const msg = `abc\n/* text\n`;\n" + "// real\n" * 8 + "/* open", encoding="utf-8")
        report = comments.scan(self.root, [path])
        self.assertFalse(report["skipped"])
        self.assertEqual(report["warnings"][0]["line"], 12)
        candidate, = report["candidates"]
        self.assertEqual((candidate["line"], candidate["end_line"]), (4, 11))

    def test_new_formats_and_fences(self):
        for ext, marker in [("yaml", "#"), ("yml", "#"), ("toml", "#"), ("sh", "#"),
                            ("ps1", "#"), ("sql", "--"), ("md", "")]:
            path = self.root / ("file." + ext)
            prefix = "```js\n" + "// skip\n" * 8 + "```\n" if ext == "md" else ""
            path.write_text(prefix + (marker + " example\n") * 8, encoding="utf-8")
            report = comments.scan(self.root, [path])
            self.assertFalse(report["warnings"] or report["skipped"])
            candidate, = report["candidates"]
            self.assertEqual(candidate["line"], 11 if ext == "md" else 1)

    def test_mixed_language_thresholds_and_warnings(self):
        path = self.root / "notes.md"
        path.write_text("字" * 100 + "\n\n" + ("a" * 60 + "\n\n") * 2 + "字" * 50 + "a" * 150,
                        encoding="utf-8")
        other = self.root / "notes.unknown"
        other.write_text("", encoding="utf-8")
        report = comments.scan(self.root, [path, other])
        self.assertEqual([x["units"] for x in report["candidates"]], [300, 300])
        self.assertEqual(report["warnings"][0]["reason"], "unsupported")
        self.assertFalse(report["skipped"])

    def test_issue_only_and_not_applicable_cli_exit_zero(self):
        role = self.code["agent"]
        cmd = [sys.executable, "-I", "-B", str(SKILL / "scripts/collect.py"),
               "--root", str(self.root), "--expect", role]
        self.code["findings"] = []
        self.code["open_questions"] = [dict(dimension="F02", question="原始单位？", verification="核对接口")]
        na = dict(agent=role, status="not_applicable", reason="docs-only", audited_files=[],
                  skipped_scope=[], behavior_snapshot=[], findings=[], checked_dimensions={})
        for record in [self.code, na]:
            result = subprocess.run(cmd, input=json.dumps(record), capture_output=True,
                                    encoding="utf-8", timeout=15)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(json.loads(result.stdout)["accepted"][role]["status"], record["status"])

    def test_unknown_format_warning_and_adjustable_limit(self):
        other = self.root / "file.unknown"
        other.write_text("unused", encoding="utf-8")
        cmd = [sys.executable, "-I", "-B", str(SKILL / "scripts/comments.py"), "--min-lines", "2",
               "--root", str(self.root), "README.md", other.name]
        result = json.loads(subprocess.check_output(cmd, timeout=10))
        self.assertEqual(result["warnings"][0]["reason"], "unsupported")
        self.assertEqual(result["candidates"][0]["end_line"], 3)

    def test_inline_plan_and_manifest_no_files_written(self):
        role = self.code["agent"]
        ids = ["D08", "D10", "D12"]
        item = dict(agent=role, status="not_applicable", reason="single-shot",
                    audited_files=[1], checked_dimensions={}, findings=[], behavior_snapshot=[],
                    skipped_scope=[], not_applicable={key: "absent in main.ts" for key in ids})
        cmd = [sys.executable, "-I", "-B", str(SKILL / "scripts/collect.py"),
               "--root", str(self.root), "--expect", role, "--plan-json",
               json.dumps({role: ids}), "--manifest-json", '["main.ts"]']
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        result = subprocess.run(cmd, input=json.dumps(item), cwd=self.root,
                                capture_output=True, encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)["accepted"][role]
        self.assertEqual((summary["files"], summary["not_applicable"]), (1, ids))
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})
        item["not_applicable"].pop("D08")
        self.assertTrue(collect.collect([json.dumps(item)], self.root, [role], ["main.ts"],
                                        {role: ids})["errors"])

    def test_bad_inline_arguments(self):
        role = self.doc["agent"]
        cmd = [sys.executable, "-I", "-B", str(SKILL / "scripts/collect.py"),
               "--root", str(self.root), "--expect", role]
        for args in (["--plan-json", "null"], ["--manifest-json", '["x","x"]'],
                     ["--plan", "p", "--plan-json", "{}"],
                     ["--manifest", "f", "--manifest-json", "[]"]):
            result = subprocess.run(cmd + args, input="", capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 2)

    def test_disjoint_shards_and_missing_batch(self):
        role = self.code["agent"]
        core = dict(self.code, shard_dimensions=["F03"], checked_dimensions={"F03": "unused"},
                    not_applicable={}, behavior_snapshot=[])
        rag = dict(core, shard_dimensions=["F05"], checked_dimensions={"F05": "retriever"},
                   findings=[], audited_files=["main.ts", "README.md"])
        plan = {role: ["F03", "F05"]}

        def batch(*items):
            return collect.collect(map(json.dumps, items), self.root, [role], [], plan)

        result = batch(rag, core)
        self.assertFalse(result["errors"] or result["partial"] or result["missing"])
        summary = result["accepted"][role]
        self.assertEqual(summary["checked"], ["F03", "F05"])
        self.assertEqual(summary["input_lines"], [1, 2])
        self.assertEqual((summary["files"], result["overlap_files"]), (2, 0))
        missing = batch(core)
        self.assertEqual(missing["partial"], [role])
        self.assertEqual(missing["accepted"][role]["unchecked"], ["F05"])
        self.assertTrue(batch(core, core, rag)["errors"])
        self.assertTrue(batch(dict(core, shard_dimensions=["F05"]))["errors"])
        self.assertTrue(batch(dict(core, shard_dimensions=["F03", "F01"]))["errors"])
        pending = dict(rag, status="partial", skipped_scope=["timed out"], checked_dimensions={})
        self.assertEqual(batch(core, pending)["partial"], [role])
        na = dict(rag, status="not_applicable", checked_dimensions={}, reason="no RAG")
        mixed = batch(core, na)
        self.assertEqual(mixed["accepted"][role]["not_applicable"], ["F05"])
        self.assertEqual(mixed["accepted"][role]["status"], "complete")
        self.assertEqual(batch(na, dict(na, shard_dimensions=["F03"]))["accepted"][role]["status"],
                         "not_applicable")

    def test_markdown_metadata_inline_ticks_and_prefixes(self):
        path = self.root / "SKILL.md"
        text = "---\nname: demo\ndescription: " + "x" * 400 + "\n---\n```code``` 说明\n\n**标题**\n"
        path.write_text(text, encoding="utf-8")
        result = comments.scan(self.root, [path], min_lines=1)
        self.assertFalse(result["warnings"])
        self.assertEqual([(c["line"], c["chars"]) for c in result["candidates"]],
                         [(5, len("```code``` 说明")), (7, len("**标题**"))])
        path.write_text("---\nordinary text\n", encoding="utf-8")
        self.assertEqual(comments.scan(self.root, [path], min_lines=1)["candidates"][0]["line"], 2)
        path = self.root / "module.py"
        path.write_text('"""* list item"""\n', encoding="utf-8")
        self.assertEqual(comments.scan(self.root, [path], min_lines=1)["candidates"][0]["chars"],
                         len("* list item"))

    def test_js_regex_and_nested_templates(self):
        path = self.root / "code.ts"
        samples = [r"const r = /[`/]*a/;", r"const r = /\/\*/;", "const ratio = a / b / c;",
                   "const s = `${`nested\n/* text\n`} tail`;",
                   "const s = `a ${fn({a: `${x}`})} b`;"]
        for sample in samples:
            path.write_text(sample + "\n" + "// real\n" * 8, encoding="utf-8")
            report = comments.scan(self.root, [path])
            self.assertFalse(report["warnings"], sample)
            item, = report["candidates"]
            self.assertEqual(item["line"], sample.count("\n") + 2)

    def test_local_links(self):
        for file in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)#]+)\)", file.read_text(encoding="utf-8")):
                if "://" not in link:
                    dest = (file.parent / link).resolve()
                    self.assertTrue(dest.is_relative_to(SKILL) and dest.is_file(), (file, link))
