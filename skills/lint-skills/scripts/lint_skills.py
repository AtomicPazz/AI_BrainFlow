#!/usr/bin/env python3
import argparse
import io
import re
import sys
import tokenize
from pathlib import Path
from typing import NamedTuple

PORTABLE_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
RESERVED_WORDS = ("anthropic", "claude")
NAME_LIMIT = 64
DESCRIPTION_LIMIT = 1024
BODY_LINE_LIMIT = 500
CONTENTS_THRESHOLD = 100

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
KEY = re.compile(r"([A-Za-z][\w-]*):(?:\s+(.*))?$")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$", re.M | re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")
SHOUTING = re.compile(r"\b(IMPORTANT|CRITICAL|MUST|NEVER|ALWAYS)\b")
BACKSLASH_PATH = re.compile(r"\b[\w.-]+\\[\w.-]+\.(?:md|py|sh|ps1|js|ts|json)\b")
TRIGGER = re.compile(r"\buse (?:when|for|this|before|after|whenever)\b", re.I)
FIRST_OR_SECOND_PERSON = re.compile(r"\b(?:I|I'm|I'll|you|your)\b")
TOOL_COMMENT = re.compile(r"#\s*(?:!|noqa|type:|pragma|ruff:|mypy:|fmt:|shellcheck|requires)", re.I)
SECRETS = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-ant-[\w-]{20,}"
    r"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)


class Finding(NamedTuple):
    level: str
    path: Path
    line: int
    message: str


def line_of(text, position):
    return text.count("\n", 0, position) + 1


def blank_code(text):
    def blank(match):
        return re.sub(r"[^\n]", " ", match.group())

    return INLINE_CODE.sub(blank, FENCE.sub(blank, text))


def parse_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, 0, ["the first line has to be ---"]
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
    if end is None:
        return None, 0, ["the closing --- is missing"]
    fields, problems, current = {}, [], None
    for line in lines[1:end]:
        if not line.strip():
            continue
        match = KEY.match(line)
        if match:
            current, value = match.group(1), (match.group(2) or "").strip()
            if current in fields:
                problems.append(f"{current} appears twice")
            quoted = len(value) > 1 and value[0] == value[-1] and value[0] in "\"'"
            if quoted:
                value = value[1:-1]
            elif value in {">", ">-", "|", "|-"}:
                value = ""
            elif ": " in value or " #" in value:
                problems.append(f"{current} contains ': ' or ' #', so put it in quotes")
            fields[current] = value
        elif line[0].isspace() and current:
            fields[current] = f"{fields[current]} {line.strip()}".strip()
        else:
            problems.append(f"cannot read this line: {line.strip()}")
    return fields, end + 1, problems


def check_frontmatter(path, fields):
    name = fields.get("name", "")
    description = fields.get("description", "")
    if not NAME.fullmatch(name) or len(name) > NAME_LIMIT:
        yield Finding("error", path, 1, f"name needs 1-{NAME_LIMIT} lowercase letters, digits and single hyphens")
    elif name != path.parent.name:
        yield Finding("error", path, 1, f"name '{name}' does not match its folder '{path.parent.name}'")
    for word in RESERVED_WORDS:
        if word in name:
            yield Finding("error", path, 1, f"name contains the reserved word '{word}'")
    if not description:
        yield Finding("error", path, 1, "description is missing")
    else:
        if len(description) > DESCRIPTION_LIMIT:
            yield Finding("error", path, 1, f"description has {len(description)} characters, limit {DESCRIPTION_LIMIT}")
        if re.search(r"[<>]", description):
            yield Finding("error", path, 1, "description contains an angle bracket")
        if not TRIGGER.search(description):
            yield Finding("warning", path, 1, "description does not say when to use the skill; add 'Use when ...'")
        if FIRST_OR_SECOND_PERSON.search(re.sub(r'"[^"]*"', "", description)):
            yield Finding("warning", path, 1, "description should be in the third person")
    for key in sorted(set(fields) - PORTABLE_KEYS):
        yield Finding("warning", path, 1, f"'{key}' works in Claude Code only; claude.ai uploads reject it")


def check_links(path, text, root):
    for match in LINK.finditer(blank_code(text)):
        target = match.group(1).split("#")[0]
        if not target or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            continue
        line = line_of(text, match.start())
        resolved = (path.parent / target).resolve()
        if not resolved.is_relative_to(root.resolve()):
            yield Finding("error", path, line, f"link leaves the skill folder: {target}")
        elif not resolved.exists():
            yield Finding("error", path, line, f"broken link: {target}")


def linked_files(path, text):
    return {(path.parent / m.group(1).split("#")[0]).resolve() for m in LINK.finditer(blank_code(text))}


def check_prose(path, text):
    prose = blank_code(text)
    for match in SHOUTING.finditer(prose):
        yield Finding("warning", path, line_of(text, match.start()), f"plain wording works better than '{match.group()}'")
    for match in BACKSLASH_PATH.finditer(text):
        yield Finding("error", path, line_of(text, match.start()), f"use forward slashes: {match.group()}")


def comment_lines(path, text):
    if path.suffix == ".py":
        try:
            for token in tokenize.generate_tokens(io.StringIO(text).readline):
                if token.type == tokenize.COMMENT:
                    yield token.start[0], token.string
        except (tokenize.TokenError, SyntaxError):
            yield 0, ""
    else:
        for number, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("#"):
                yield number, line.strip()


def check_script(path, text):
    for number, comment in comment_lines(path, text):
        if number == 0:
            yield Finding("error", path, 1, "Python cannot read this file")
        elif not TOOL_COMMENT.match(comment):
            yield Finding("error", path, number, "explanatory comment; move the reason to the commit message or SKILL.md")


def lint_skill(folder):
    path = folder / "SKILL.md"
    text = path.read_text(encoding="utf-8-sig")
    fields, body_start, problems = parse_frontmatter(text)
    for problem in problems:
        yield Finding("error", path, 1, f"frontmatter: {problem}")
    if fields is not None:
        yield from check_frontmatter(path, fields)
    body = text.splitlines()[body_start:]
    if len(body) >= BODY_LINE_LIMIT:
        yield Finding("error", path, 1, f"body has {len(body)} lines; keep it under {BODY_LINE_LIMIT}")
    if not any(line.strip() for line in body):
        yield Finding("error", path, 1, "body is empty")
    linked = linked_files(path, text)
    for file in sorted(folder.rglob("*")):
        if not file.is_file() or "__pycache__" in file.parts:
            continue
        try:
            content = file.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        for match in SECRETS.finditer(content):
            yield Finding("error", file, line_of(content, match.start()), "looks like a secret")
        if file.suffix == ".md":
            yield from check_links(file, content, folder)
            yield from check_prose(file, content)
            if file != path:
                if file.resolve() not in linked and file.name not in text:
                    yield Finding("warning", file, 1, "SKILL.md does not mention this file, so agents may miss it")
                if len(content.splitlines()) > CONTENTS_THRESHOLD and "## Contents" not in content:
                    yield Finding("warning", file, 1, f"over {CONTENTS_THRESHOLD} lines; add a '## Contents' list")
        elif file.suffix in {".py", ".sh", ".ps1"}:
            yield from check_script(file, content)


def find_skills(root):
    return sorted(path.parent for path in root.rglob("SKILL.md") if ".git" not in path.parts)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lint agent skills.")
    parser.add_argument("paths", nargs="*", default=["."], type=Path)
    parser.add_argument("--strict", action="store_true", help="fail on warnings too")
    args = parser.parse_args(argv)
    folders = []
    for root in args.paths:
        found = find_skills(Path(root))
        if not found:
            print(f"error: no SKILL.md found under {root}", file=sys.stderr)
            return 2
        folders.extend(found)
    findings = [finding for folder in dict.fromkeys(folders) for finding in lint_skill(folder)]
    for level, path, line, message in findings:
        print(f"{path.as_posix()}:{line}: {level}: {message}")
    errors = sum(finding.level == "error" for finding in findings)
    warnings = len(findings) - errors
    print(f"{len(folders)} skills, {errors} errors, {warnings} warnings")
    return int(errors > 0 or (args.strict and warnings > 0))


if __name__ == "__main__":
    sys.exit(main())
