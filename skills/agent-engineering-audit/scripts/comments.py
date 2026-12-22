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


HASH_STYLE = {".yaml", ".yml", ".toml", ".sh", ".bash", ".ps1", ".psm1"}
JS = {".ts", ".tsx", ".js", ".jsx", ".cjs", ".mjs"}
MARKDOWN = {".md", ".mdx", ".markdown"}
SUPPORTED = HASH_STYLE | C_STYLE | MARKDOWN | {".py", ".pyi", ".sql"}
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\u3040-\u30ff\uac00-\ud7af]")


def regex_end(line, start):
    """Return the end of a single-line JS regex, including escaped and class slashes."""
    i, in_class = start + 1, False
    while i < len(line):
        ch = line[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "[":
            in_class = True
        elif ch == "]":
            in_class = False
        elif ch == "/" and not in_class:
            return i + 1
        i += 1
    return None


JS_WORD = re.compile(r"[\w$]+")
REGEX_AFTER = {"return", "throw", "case", "typeof", "void", "delete", "new",
               "yield", "await", "in", "instanceof", "of", "else", "do"}


def js_state(line, stack):
    """Track template text, interpolation braces and comments without running JS."""
    i, can_regex = 0, True
    while i < len(line):
        top = stack[-1] if stack else None
        ch = line[i]
        if top == "/*":
            close = line.find("*/", i)
            if close < 0:
                return
            stack.pop()
            i = close + 2
        elif top in ("'", '"', "`"):
            if ch == "\\":
                i += 2
            elif top == "`" and line.startswith("${", i):
                stack.append("{")
                can_regex = True
                i += 2
            else:
                if ch == top:
                    stack.pop()
                    can_regex = False
                i += 1
        elif line.startswith("//", i):
            return
        elif line.startswith("/*", i):
            stack.append("/*")
            i += 2
        elif ch.isspace():
            i += 1
        elif ch in "'\"`":
            stack.append(ch)
            i += 1
        elif ch == "/" and can_regex:
            end = regex_end(line, i)
            i = end if end is not None else i + 1
            can_regex = end is None
        elif ch.isalnum() or ch in "_$":
            word = JS_WORD.match(line, i)
            can_regex = word.group() in REGEX_AFTER
            i = word.end()
        else:
            if top == "{":
                if ch == "{":
                    stack.append("{")
                elif ch == "}":
                    stack.pop()
            can_regex = ch not in ")]}."
            i += 1
    if stack and stack[-1] in ("'", '"') and not line.endswith("\\"):
        stack.pop()


def text_blocks(text, suffix, warnings):
    """Heuristic candidates only. Inline and embedded languages need manual review."""
    lines = text.splitlines()
    prefix = "#" if suffix in HASH_STYLE else "--" if suffix == ".sql" else "//"
    delimiters = ("/*", "*/")
    if suffix in MARKDOWN:
        delimiters = ("<!--", "-->")
    elif suffix in HASH_STYLE:
        delimiters = ("<#", "#>") if suffix in (".ps1", ".psm1") else (None, None)
    start_mark, stop_mark = delimiters
    stack, fence = [], None
    i = 0
    if suffix in MARKDOWN and lines and lines[0].rstrip() == "---":
        for end in range(1, len(lines)):
            if lines[end].rstrip() in ("---", "..."):
                i = end + 1
                break
    while i < len(lines):
        body = lines[i].lstrip()
        i += 1
        if suffix in JS and stack and stack[-1] != "{":
            js_state(body, stack)
            continue
        if suffix in MARKDOWN:
            if fence:
                if body.startswith(fence) and not body.rstrip().strip(fence[0]):
                    fence = None
                continue
            match = re.match(r"`{3,}|~{3,}", body)
            # A backtick fence cannot have a backtick in its info string.
            if match and not (body.startswith("`") and "`" in body[match.end():]):
                fence = match.group()
                continue
            if not body.startswith(start_mark):
                if body and not body.startswith(("#", "|", "---", "===")):
                    yield i, i, "prose", body
                continue
        if start_mark and body.startswith(start_mark):
            start = i
            parts = [body[len(start_mark):]]
            while stop_mark not in parts[-1] and i < len(lines):
                parts.append(lines[i])
                i += 1
            if stop_mark not in parts[-1]:
                warnings.append({"line": start, "reason": "unterminated block"})
                continue
            parts[-1], _, tail = parts[-1].partition(stop_mark)
            if suffix in JS:
                js_state(tail, stack)
            yield start, i, "block", "\n".join(parts)
        elif body.startswith(prefix) and not body.startswith("#!"):
            yield i, i, {"#": "hash", "--": "sql", "//": "slash"}[prefix], body[len(prefix):]
        elif suffix in JS:
            js_state(body, stack)
    if stack or fence:
        warnings.append({"reason": "unterminated literal or fence"})


def grouped(tokens):
    group = None
    for start, end, kind, content in sorted(tokens):
        if group and kind in ("hash", "slash", "sql", "prose") and kind == group[2] and start == group[1] + 1:
            group[1] = end
            group[3].append(content)
        else:
            if group:
                yield group
            group = [start, end, kind, [content]]
    if group:
        yield group


def scan(root, paths, min_lines=8, min_chars=300, repeat_chars=150):
    occurrences = defaultdict(list)
    skipped, warnings = [], []
    for path in dict.fromkeys(paths):
        try:
            if ".." in path.parts or not path.is_relative_to(root):
                raise ValueError("outside target")
            if path.is_symlink():
                raise ValueError("symlink")
            resolved = path.resolve(strict=True)
            if not resolved.is_relative_to(root) or not resolved.is_file():
                raise ValueError("outside target")
            suffix = path.suffix.lower()
            name = resolved.relative_to(root).as_posix()
            if suffix not in SUPPORTED:
                warnings.append({"file": name, "reason": "unsupported"})
                continue
            if resolved.stat().st_size > 2_000_000:
                raise ValueError("oversize")
            text = resolved.read_text(encoding="utf-8-sig")
            issues = []
            blocks = (python_blocks(text) if suffix in (".py", ".pyi")
                      else text_blocks(text, suffix, issues))
            for start, end, kind, parts in grouped(blocks):
                body = "\n".join(parts)
                if kind == "block" and suffix in C_STYLE | {".sql"}:
                    body = re.sub(r"(?m)^[ \t]*\*(?=[ \t]|$) ?", "", body)
                normalized = " ".join(body.split())
                length = len(normalized)
                units = length + 2 * len(CJK.findall(normalized))
                long = end - start + 1 >= min_lines or units >= min_chars
                if not long and units < repeat_chars:
                    continue
                digest = hashlib.sha256(normalized.encode()).digest()
                occurrences[digest].append(dict(file=resolved.relative_to(root).as_posix(),
                                                line=start, end_line=end, kind=kind,
                                                chars=length, units=units, long=long))
            warnings.extend(dict(file=name, **issue) for issue in issues)
        except (OSError, ValueError, RuntimeError, SyntaxError, tokenize.TokenError) as error:
            reason = str(error) if type(error) is ValueError else type(error).__name__
            skipped.append({"file": str(path.relative_to(root)) if path.is_relative_to(root)
                            else "(outside root)", "reason": reason})
    candidates = []
    for group_id, items in enumerate(occurrences.values(), 1):
        repeated = len(items) > 1 and items[0]["units"] >= repeat_chars
        for item in items:
            if item["long"] or repeated:
                if repeated:
                    item["repeat_group"] = group_id
                candidates.append(item)
    return {"candidates": candidates, "skipped": skipped, "warnings": warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("files", nargs="+", help="explicit paths relative to root")
    parser.add_argument("--min-lines", type=int, default=8)
    parser.add_argument("--min-units", type=int, default=300)
    parser.add_argument("--repeat-units", type=int, default=150)
    args = parser.parse_args()
    if min(args.min_lines, args.min_units, args.repeat_units) < 1:
        parser.error("thresholds must be positive")
    root = args.root.resolve()
    if not root.is_dir():
        parser.error("invalid root")
    report = scan(root, [root / name for name in args.files], args.min_lines,
                  args.min_units, args.repeat_units)
    print(json.dumps(report, ensure_ascii=True))
    return int(bool(report["skipped"]))


if __name__ == "__main__":
    raise SystemExit(main())
