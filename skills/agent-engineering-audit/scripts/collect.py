"""Validate independent JSONL audit results without executing target code."""
import argparse
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import sys

try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit("Requires jsonschema >= 4.18. Use manual validation if unavailable.")

SCHEMA = json.loads((Path(__file__).resolve().parents[1] / "schemas" /
                     "audit-output.schema.json").read_text(encoding="utf-8"))
DIMENSIONS = {entry["title"]: set(entry["enum"])
              for entry in SCHEMA["$defs"]["dimension"]["oneOf"]}
ROLES = list(DIMENSIONS)
VALIDATOR = Draft202012Validator(SCHEMA)


def no_duplicates(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON key")
        value[key] = item
    return value


def source(root, name):
    if (not isinstance(name, str) or not name.strip() or "\\" in name or ":" in name
            or PureWindowsPath(name).drive or PurePosixPath(name).is_absolute()
            or any(part in ("", ".", "..") for part in name.split("/"))):
        raise ValueError("unsafe relative path")
    path = (root / name).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("not a file in target")
    return path


def validate_plan(plan, expected):
    if not isinstance(plan, dict) or set(plan) != set(expected):
        raise ValueError("plan must specify exactly the expected roles")
    for role, ids in plan.items():
        if (not isinstance(ids, list) or not ids or not all(isinstance(key, str) for key in ids)
                or len(ids) != len(set(ids)) or not set(ids) <= DIMENSIONS[role]):
            raise ValueError("invalid or duplicate dimension for " + role)
    return {role: set(ids) for role, ids in plan.items()}


def check_coverage(item, required):
    checked = set(item["checked_dimensions"])
    excluded = set(item.get("not_applicable", {}))
    if checked & excluded or not (checked | excluded) <= required:
        raise ValueError("overlapping or unassigned dimensions")
    if checked and not item["audited_files"]:
        raise ValueError("checked dimensions require audited files")
    missing = required - checked - excluded
    if item["status"] == "complete" and missing:
        raise ValueError("missing dimensions: " + ", ".join(sorted(missing)))
    for key in ("findings", "missing_capabilities", "open_questions"):
        allowed = (required - excluded) if key == "open_questions" else checked
        if any(entry["dimension"] not in allowed for entry in item.get(key, [])):
            raise ValueError("uncovered dimension in " + key)
    if item["status"] == "not_applicable":
        if excluded and excluded != required:
            raise ValueError("not_applicable reasons must cover every assigned dimension")
        excluded = required
        missing = set()
    return {"checked": sorted(checked), "not_applicable": sorted(excluded),
            "unchecked": sorted(missing), "questions": len(item.get("open_questions", [])),
            "gaps": len(item.get("missing_capabilities", []))}


def evidence_locations(item):
    for field in ("findings", "behavior_snapshot", "claimed_behaviors", "comment_hygiene"):
        for record in item.get(field, []):
            yield record
            yield from record.get("related_locations", [])


def validate(item, root, manifest, counts, required):
    error = next(VALIDATOR.iter_errors(item), None)
    if error:
        # Do not echo untrusted report contents in diagnostics.
        branch = 1 if item.get("agent") == "audit-doc-extractor" else 0
        detail = next((e for e in error.context if e.schema_path[0] == branch), error)
        raise ValueError("schema: " + detail.json_path + " (" + str(detail.validator) + ")")
    assigned = set(item.get("shard_dimensions", required))
    if not assigned <= required:
        raise ValueError("shard outside assigned plan")
    summary = check_coverage(item, assigned)
    files = {}
    for entry in item["audited_files"]:
        if isinstance(entry, (int, float)):
            if entry > len(manifest):
                raise ValueError("file ID outside manifest")
            entry = manifest[int(entry) - 1]
        if entry in files:
            raise ValueError("duplicate resolved file")
        files[entry] = source(root, entry)
    for record in evidence_locations(item):
        name = record["file"]
        if name not in files:
            raise ValueError("evidence outside audited_files")
        path = files[name]
        if path not in counts:
            with path.open("r", encoding="utf-8", errors="replace") as stream:
                counts[path] = sum(1 for _ in stream)
        if not record["line"] <= record.get("end_line", record["line"]) <= counts[path]:
            raise ValueError("invalid evidence lines")
    return files, summary, assigned


def summarize(batches, required):
    checked, excluded, files = set(), set(), set()
    for batch in batches:
        checked.update(batch["checked"])
        excluded.update(batch["not_applicable"])
        files.update(batch["files"])
    unchecked = required - checked - excluded
    if unchecked or any(b["status"] == "partial" for b in batches):
        status = "partial"
    else:
        status = "complete" if checked else "not_applicable"
    lines = [b["line"] for b in batches]
    result = {"input_lines": lines, "status": status, "files": len(files),
              "checked": sorted(checked), "not_applicable": sorted(excluded),
              "unchecked": sorted(unchecked)}
    if len(lines) == 1:
        result["input_line"] = lines[0]
    for key in ("skipped", "questions", "gaps"):
        result[key] = sum(b[key] for b in batches)
    return result


def collect(lines, root, expected, manifest, plan=None):
    required = DIMENSIONS if plan is None else validate_plan(plan, expected)
    batches, assigned_ids, errors, counts, coverage = {}, {}, [], {}, {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line, object_pairs_hook=no_duplicates)
            if not isinstance(item, dict) or item.get("agent") not in expected:
                raise ValueError("unexpected role or non-object")
            role = item["agent"]
            files, summary, assigned = validate(item, root, manifest, counts, required[role])
            seen = assigned_ids.setdefault(role, set())
            if seen & assigned:
                raise ValueError("duplicate role or overlapping shard: " + ", ".join(sorted(seen & assigned)))
            seen.update(assigned)
            batches.setdefault(role, []).append({
                **summary, "line": number, "files": files, "status": item["status"],
                "skipped": len(item["skipped_scope"])})
            for name in files:
                coverage.setdefault(name, set()).add(role)
        except (OSError, RuntimeError, TypeError, ValueError, OverflowError) as error:
            reason = str(error) if type(error) is ValueError else type(error).__name__
            errors.append({"input_line": number, "error": reason})
    accepted = {role: summarize(items, required[role]) for role, items in batches.items()}
    missing = sorted(set(expected) - accepted.keys())
    partial = [role for role, value in accepted.items() if value["status"] == "partial"]
    return {"accepted": accepted, "errors": errors, "missing": missing, "partial": partial,
            "unique_files": len(coverage), "overlap_files": sum(len(v) > 1 for v in coverage.values())}


def read_argument(parser, name, path, inline):
    try:
        raw = path.read_text(encoding="utf-8-sig") if path is not None else inline
        return json.loads(raw, object_pairs_hook=no_duplicates)
    except (OSError, ValueError, RecursionError):
        parser.error("invalid JSON input for " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--expect", choices=ROLES, nargs="+", required=True)
    for name, description in (("plan", "role to assigned IDs"),
                              ("manifest", "array of relative paths, IDs start at 1")):
        group = parser.add_mutually_exclusive_group()
        group.add_argument("--" + name, type=Path, help="JSON file: " + description)
        group.add_argument("--" + name + "-json", help="inline JSON: " + description)
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error("target root must be a directory")
    plan = None
    if args.plan is not None or args.plan_json is not None:
        plan = read_argument(parser, "plan", args.plan, args.plan_json)
        try:
            validate_plan(plan, args.expect)
        except ValueError as error:
            parser.error(str(error))
    manifest = []
    if args.manifest is not None or args.manifest_json is not None:
        manifest = read_argument(parser, "manifest", args.manifest, args.manifest_json)
        if (not isinstance(manifest, list)
                or not all(isinstance(f, str) and f.strip() for f in manifest)
                or len(set(manifest)) != len(manifest)):
            parser.error("manifest must contain unique path strings")
    sys.stdin.reconfigure(encoding="utf-8-sig")
    result = collect(sys.stdin, args.root.resolve(), args.expect, manifest, plan)
    print(json.dumps(result, ensure_ascii=True))
    return int(any(result[key] for key in ("errors", "missing", "partial")))


if __name__ == "__main__":
    sys.exit(main())
