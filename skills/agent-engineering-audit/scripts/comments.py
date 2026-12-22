"""Find long or repeated standalone comment blocks. Never emit source text."""
import argparse
import ast
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import re
import tokenize

C_STYLE = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".java", ".kt",
           ".go", ".rs", ".c", ".cc", ".cpp", ".h", ".cs", ".swift", ".css"}


def python_blocks(text):
    lines = text.split("\n")
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        line, col = token.start
        if token.type == tokenize.COMMENT and not lines[line - 1][:col].strip():
            yield line, line, "hash", token.string[1:]
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if ast.get_docstring(node, clean=False) is not None:
                doc = node.body[0]
                yield doc.lineno, doc.end_lineno, "docstring", doc.value.value


def c_blocks(text):
    # Deliberately lexical. Multiline literals can look like comments.
    lines = iter(enumerate(text.split("\n"), 1))
    for start, line in lines:
        body = line.lstrip()
        if body.startswith("//"):
            yield start, start, "slash", body[2:]
        elif body.startswith("/*"):
            parts = [body[2:]]
            end = start
            while "*/" not in parts[-1]:
                try:
                    end, line = next(lines)
                except StopIteration:
                    raise ValueError("unterminated candidate") from None
                parts.append(line)
            parts[-1] = parts[-1].partition("*/")[0]
            yield start, end, "block", "\n".join(parts)


def grouped(tokens):
    group = None
    for start, end, kind, content in sorted(tokens):
        if group and kind in ("hash", "slash") and kind == group[2] and start == group[1] + 1:
            group[1] = end
            group[3].append(content)
        else:
            if group:
                yield group
            group = [start, end, kind, [content]]
    if group:
        yield group


def scan(root, paths, min_lines=8, min_chars=300, repeat_chars=60):
    occurrences = defaultdict(list)
    skipped = []
    for path in dict.fromkeys(paths):
        try:
            if ".." in path.parts or not path.is_relative_to(root):
                raise ValueError("outside target")
            if path.is_symlink():
                raise ValueError("symlink")
            resolved = path.resolve(strict=True)
            if not resolved.is_relative_to(root) or not resolved.is_file():
                raise ValueError("outside target")
            if path.suffix.lower() not in C_STYLE | {".py", ".pyi"}:
                raise ValueError("unsupported")
            if resolved.stat().st_size > 2_000_000:
                raise ValueError("oversize")
            text = resolved.read_text(encoding="utf-8-sig")
            blocks = python_blocks(text) if path.suffix.lower() in (".py", ".pyi") else c_blocks(text)
            for start, end, kind, parts in grouped(blocks):
                body = re.sub(r"(?m)^[ \t]*\*+ ?", "", "\n".join(parts))
                normalized = " ".join(body.split())
                length = len(normalized)
                long = end - start + 1 >= min_lines or length >= min_chars
                if not long and length < repeat_chars:
                    continue
                digest = hashlib.sha256(normalized.encode()).digest()
                occurrences[digest].append(dict(file=resolved.relative_to(root).as_posix(),
                                                line=start, end_line=end, kind=kind,
                                                chars=length, long=long))
        except (OSError, ValueError, RuntimeError, SyntaxError, tokenize.TokenError) as error:
            reason = str(error) if type(error) is ValueError else type(error).__name__
            skipped.append({"file": str(path.relative_to(root)) if path.is_relative_to(root)
                            else "(outside root)", "reason": reason})
    candidates = []
    for group_id, items in enumerate(occurrences.values(), 1):
        repeated = len(items) > 1 and items[0]["chars"] >= repeat_chars
        for item in items:
            if item["long"] or repeated:
                if repeated:
                    item["repeat_group"] = group_id
                candidates.append(item)
    return {"candidates": candidates, "skipped": skipped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("files", nargs="+", help="explicit paths relative to root")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error("invalid root")
    report = scan(root, [root / name for name in args.files])
    print(json.dumps(report, ensure_ascii=True))
    return int(bool(report["skipped"]))


if __name__ == "__main__":
    raise SystemExit(main())
