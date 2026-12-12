#!/usr/bin/env python3
"""Check Skill metadata and local Markdown links in an unpacked distribution."""

import argparse
import json
import os
import re
import string
import sys
import unicodedata
from functools import cache
from html import unescape
from pathlib import Path
from urllib.parse import unquote, urlsplit


SKILL_NAME = "minecraft-modeling-skill"
FRONT_MATTER_FIELD = re.compile(r"""^(['"]?)([\w-]+)\1[ \t]*:(?:[ \t]+(.*)|$)""")
PLACEHOLDER = re.compile(r"\[(?:TODO|TBD|FIXME)\b[^\]\n]*\]|\{\{[^{}\n]+\}\}", re.I)
FENCE = re.compile(r"^[ \t]*(?:(?:[-+*]|\d+[.)])[ \t]+)?(`{3,}|~{3,})(.*)$")
CODE_SPAN = re.compile(r"(?<![`\\])(`+)(?!`).*?\1(?!`)")
DESTINATION = r"(?P<target><[^<>\n]*>|(?:\\.|[^\s()<>\\]|\((?:\\.|[^\s()\\])*\))*)"
INLINE_LINK = re.compile(
    r"(?<!\\)\]\([ \t]*" + DESTINATION + r"""(?:[ \t]+(?:"[^"]*"|'[^']*'|\([^()]*\)))?[ \t]*\)"""
)
REFERENCE_LINK = re.compile(r"^ {0,3}\[(?!\^)[^\[\]]+\]:[ \t]*" + DESTINATION + r"(?=\s|$)")
ATX_HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+(.*)|$)")
SETEXT_HEADING = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
HTML_ANCHOR = re.compile(r"""<[a-z][\w-]*\b[^>]*?\s(?:id|name)\s*=\s*(['"])(.*?)\1""", re.I)
LINE_ANCHOR = re.compile(r"L([1-9][0-9]*)(?:-L([1-9][0-9]*))?")
ESCAPED_PUNCTUATION = re.compile(r"\\([" + re.escape(string.punctuation) + r"])")


def markdown_lines(lines, start=0):
    """Yield numbered Markdown lines outside code fences and HTML comments."""
    content = "\n".join(lines[start:])
    content = re.sub(r"<!--.*?-->", lambda match: "\n" * match[0].count("\n"), content, flags=re.S)
    fence = ""
    for number, line in enumerate(content.split("\n"), start + 1):
        line = re.sub(r"^(?: {0,3}>[ \t]?)+", "", line)
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
        elif marker:
            fence = marker[1]
        else:
            yield number, line


def scalar(value, continuation):
    """Read the plain, quoted and block strings used in Skill front matter."""
    if re.fullmatch(r"[|>][+-]?(?:[ \t]+#.*)?", value):
        return " ".join(line.strip() for line in continuation).strip()
    parts = [value, *(line.strip() for line in continuation)]
    value = " ".join(part for part in parts if part and not part.startswith("#"))
    single_quoted = re.fullmatch(r"'((?:[^']|'')*)'(?:[ \t]+#.*)?", value)
    if single_quoted:
        return single_quoted[1].replace("''", "'").strip()
    double_quoted = re.fullmatch(r'("(?:[^"\\]|\\.)*")(?:[ \t]+#.*)?', value)
    if double_quoted:
        try:
            return json.loads(double_quoted[1]).strip()
        except ValueError:
            return ""
    value = re.split(r"[ \t]+#", value, maxsplit=1)[0].strip()
    if PLACEHOLDER.fullmatch(value):
        return value
    if re.search(r"^[][{}&*!|>'\"@`]|^[?-](?:\s|$)|:(?:\s|$)", value):
        return ""
    if re.fullmatch(r"(?:null|~|true|false|[-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:e[-+]?\d+)?)", value, re.I):
        return ""
    return value


def check_front_matter(lines):
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return 0, ["SKILL.md:1: expected front matter enclosed by ---"]
    end = lines.index("---", 1)
    fields = {}
    errors = []
    for index in range(1, end):
        line = lines[index]
        if not line or line[0].isspace() or line.startswith("#"):
            continue
        field = FRONT_MATTER_FIELD.fullmatch(line)
        if not field:
            errors.append(f"SKILL.md:{index + 1}: malformed front matter field")
            continue
        _, key, value = field.groups()
        if key not in {"name", "description", "license"}:
            continue
        if key in fields:
            errors.append(f"SKILL.md:{index + 1}: duplicate {key}")
        continuation = []
        for line in lines[index + 1:end]:
            if line and not line[0].isspace():
                break
            continuation.append(line)
        fields[key] = (index + 1, scalar((value or "").strip(), continuation))

    name_line, name = fields.get("name", (1, ""))
    if name != SKILL_NAME:
        errors.append(f"SKILL.md:{name_line}: expected name: {SKILL_NAME}")

    description_line, description = fields.get("description", (1, ""))
    if not description or len(description) > 1024 or "<" in description or ">" in description:
        errors.append(f"SKILL.md:{description_line}: expected a nonempty description string up to 1024 characters")
    elif PLACEHOLDER.search(description) or description.lower().rstrip(".") in {"todo", "tbd", "fixme", "placeholder"}:
        errors.append(f"SKILL.md:{description_line}: unfinished description placeholder")
    if "license" in fields:
        license_line, license_text = fields["license"]
        if not license_text or PLACEHOLDER.search(license_text):
            errors.append(f"SKILL.md:{license_line}: expected a nonempty license string")
    return end + 1, errors


def document_anchors(body):
    explicit = set()
    slugs = set()
    previous = ""
    previous_number = 0
    for number, line in body:
        explicit.update(unescape(value) for _, value in HTML_ANCHOR.findall(CODE_SPAN.sub("", line)))
        heading = ATX_HEADING.match(line)
        if heading:
            title = re.sub(r"[ \t]+#+[ \t]*$", "", heading[1] or "")
        elif previous_number == number - 1 and SETEXT_HEADING.fullmatch(line):
            title = previous
        else:
            previous = line.strip()
            previous_number = number
            continue
        previous = ""
        title = INLINE_LINK.sub("]", title)
        title = re.sub(r"</?[a-zA-Z][^>]*>", "", title)
        base = "".join(
            character for character in unescape(title).lower().strip()
            if character in " _-" or unicodedata.category(character)[0] in "LMN"
        ).replace(" ", "-")
        if base:
            slug = base
            suffix = 1
            while slug in slugs:
                slug = f"{base}-{suffix}"
                suffix += 1
            slugs.add(slug)
    return explicit | slugs


def local_target(root, parent, url_path):
    path = root if url_path.startswith("/") else parent
    if "\\" in url_path or "\x00" in url_path:
        raise ValueError("invalid path")
    for part in url_path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if path == root:
                raise ValueError("path leaves the distribution")
            path = path.parent
            continue
        entries = {entry.name for entry in path.iterdir()} if path.is_dir() else set()
        if part == ".git" or part not in entries:
            different_case = next((name for name in sorted(entries) if name.casefold() == part.casefold()), None)
            if different_case and different_case != ".git":
                raise ValueError(f"filename case mismatch: use {different_case!r} instead of {part!r}")
            raise ValueError(f"path does not exist in the distribution: {part!r}")
        path /= part
        if not path.resolve().is_relative_to(root):
            raise ValueError("path leaves the distribution")
    if not path.exists():
        raise ValueError("path does not exist in the distribution")
    return path


def is_markdown(path):
    return path.suffix.lower() == ".md" or path.name == "LICENSE"


def check_skill(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"{root} is not a directory")

    @cache
    def read_lines(path):
        return path.read_text(encoding="utf-8-sig").splitlines()

    def walk_error(error):
        raise error

    documents = {}
    errors = []
    for directory, subdirectories, filenames in os.walk(root, onerror=walk_error):
        if ".git" in subdirectories:
            subdirectories.remove(".git")
        for filename in filenames:
            path = Path(directory) / filename
            if is_markdown(path):
                # The exact root filename is checked even on case-insensitive filesystems.
                documents[path.relative_to(root).as_posix()] = path
    if "SKILL.md" not in documents:
        errors.append("SKILL.md: required file is missing or has incorrect filename case")

    bodies = {}
    for relative, path in sorted(documents.items()):
        try:
            if not path.resolve().is_relative_to(root):
                raise ValueError("path leaves the distribution")
            lines = read_lines(path)
        except (OSError, ValueError) as error:
            errors.append(f"{relative}: {error}")
            continue
        start = 0
        if relative == "SKILL.md":
            start, metadata_errors = check_front_matter(lines)
            errors.extend(metadata_errors)
        bodies[relative] = list(markdown_lines(lines, start))

    @cache
    def anchors(path):
        relative = path.relative_to(root).as_posix()
        if relative in bodies:
            return document_anchors(bodies[relative])
        if path.suffix.lower() in {".htm", ".html", ".svg"}:
            return {unescape(value) for line in read_lines(path) for _, value in HTML_ANCHOR.findall(line)}
        return set()

    for relative, body in bodies.items():
        source = documents[relative]
        for number, line in body:
            line = CODE_SPAN.sub("", line)
            if relative == "SKILL.md" and PLACEHOLDER.search(line):
                errors.append(f"{relative}:{number}: unfinished instruction placeholder")
            links = [*INLINE_LINK.finditer(line), *REFERENCE_LINK.finditer(line)]
            for link in links:
                destination = link["target"].removeprefix("<").removesuffix(">")
                try:
                    url = urlsplit(ESCAPED_PUNCTUATION.sub(r"\1", unescape(destination)))
                    if url.scheme or url.netloc:
                        continue
                    url_path = unquote(url.path, errors="strict")
                    target = local_target(root, source.parent, url_path) if url_path else source
                    fragment = unquote(url.fragment, errors="strict")
                    if not fragment:
                        continue
                    line_range = LINE_ANCHOR.fullmatch(fragment)
                    if line_range and target.is_file():
                        begin = int(line_range[1])
                        end = int(line_range[2] or line_range[1])
                        if begin <= end <= len(read_lines(target)):
                            continue
                    elif target.is_file() and fragment in anchors(target):
                        continue
                    raise ValueError(f"anchor #{fragment} does not exist")
                except (OSError, ValueError) as error:
                    errors.append(f"{relative}:{number}: {destination!r}: {error}")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="root directory of the unpacked Skill")
    arguments = parser.parse_args(argv)
    try:
        errors = check_skill(arguments.root)
    except (OSError, ValueError) as error:
        errors = [str(error)]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Skill metadata and local links passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
