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
    summary = check_coverage(item, required)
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
    return list(files), summary


def collect(lines, root, expected, manifest, plan=None):
    required = DIMENSIONS if plan is None else validate_plan(plan, expected)
    accepted, errors, counts, coverage = {}, [], {}, {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line, object_pairs_hook=no_duplicates)
            if not isinstance(item, dict) or item.get("agent") not in expected:
                raise ValueError("unexpected role or non-object")
            role = item["agent"]
            if role in accepted:
                raise ValueError("duplicate role")
            files, summary = validate(item, root, manifest, counts, required[role])
            accepted[role] = {**summary, "status": item["status"], "input_line": number,
                              "files": len(files), "skipped": len(item["skipped_scope"])}
            for name in files:
                coverage.setdefault(name, []).append(role)
        except (OSError, RuntimeError, TypeError, ValueError, OverflowError) as error:
            reason = str(error) if type(error) is ValueError else type(error).__name__
            errors.append({"input_line": number, "error": reason})
    missing = sorted(set(expected) - accepted.keys())
    partial = [role for role, value in accepted.items() if value["status"] == "partial"]
    return {"accepted": accepted, "errors": errors, "missing": missing, "partial": partial,
            "unique_files": len(coverage), "overlap_files": sum(len(v) > 1 for v in coverage.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--expect", choices=ROLES, nargs="+", required=True)
    parser.add_argument("--manifest", type=Path, help="JSON array of relative paths, IDs start at 1")
    parser.add_argument("--plan", type=Path, help="trusted JSON mapping each expected role to assigned IDs")
    args = parser.parse_args()
    plan = None
    if args.plan:
        try:
            plan = json.loads(args.plan.read_text(encoding="utf-8-sig"), object_pairs_hook=no_duplicates)
            validate_plan(plan, args.expect)
        except (OSError, ValueError, RecursionError):
            parser.error("invalid plan: expected roles must map to nonempty arrays of assigned IDs")
    if not args.root.is_dir():
        parser.error("target root must be a directory")
    manifest = []
    if args.manifest:
        try:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            parser.error("cannot read manifest")
        if (not isinstance(manifest, list) or not all(isinstance(f, str) for f in manifest)
                or len(set(manifest)) != len(manifest)):
            parser.error("manifest must contain unique path strings")
    sys.stdin.reconfigure(encoding="utf-8-sig")
    result = collect(sys.stdin, args.root.resolve(), args.expect, manifest, plan)
    print(json.dumps(result, ensure_ascii=True))
    return int(any(result[key] for key in ("errors", "missing", "partial")))


if __name__ == "__main__":
    sys.exit(main())
