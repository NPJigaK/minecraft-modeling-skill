#!/usr/bin/env python3
"""Check a local release tag and release metadata for private chat references."""

import argparse
import json
import re
import sys
from pathlib import Path

from check_public_records import CheckError, MAX_TEXT_BYTES, git_objects, git_output, path_for_scan, private_reference


OID = re.compile(rb"(?:[0-9a-f]{40}|[0-9a-f]{64})")


class WithholdingParser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "Invalid command line. See --help for the required arguments.\n")


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key.")
    return result


def invalid_constant(value):
    raise ValueError("Invalid JSON constant.")


def release_text(record, key, location, *, allow_empty=False):
    value = record.get(key) if isinstance(record, dict) else None
    if not isinstance(value, str) or "\0" in value or (not allow_empty and not value.strip()):
        raise CheckError(f"Missing or invalid {location}.")
    value.encode("utf-8")  # Reject unpaired surrogates introduced by JSON escapes.
    return value


def release_fields(path, tag):
    try:
        with path.open("rb") as source:
            data = source.read(MAX_TEXT_BYTES + 1)
    except (OSError, ValueError):
        raise CheckError("Could not read the release metadata file.") from None
    if len(data) > MAX_TEXT_BYTES:
        raise CheckError("The release metadata file exceeds the text limit.")
    try:
        record = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object,
                            parse_constant=invalid_constant)
    except (ValueError, RecursionError):
        raise CheckError("Expected a UTF-8 release metadata JSON object.") from None

    tag_name = release_text(record, "tag_name", "release tag name")
    if tag_name != tag:
        raise CheckError("The release tag name differs from the requested tag.")
    yield "release tag name", path_for_scan(tag_name)
    yield "release title", release_text(record, "name", "release title")
    yield "release notes", release_text(record, "body", "release notes", allow_empty=True)
    assets = record.get("assets")
    if not isinstance(assets, list):
        raise CheckError("Missing or invalid release attachment list.")
    for index, asset in enumerate(assets, 1):
        location = f"release attachment {index} name"
        yield location, path_for_scan(release_text(asset, "name", location))


def read_tag_or_commit(objects, oid):
    request, response = objects
    request.write(oid + b"\n")
    request.flush()
    line = response.readline(256)
    header = line.split()
    if (not line.endswith(b"\n") or len(header) != 3 or header[0] != oid
            or not header[2].isdigit()):
        raise CheckError("A required Git object was unavailable.")
    kind, size = header[1], int(header[2])
    if kind == b"tag":
        if size > MAX_TEXT_BYTES:
            raise CheckError("An annotated tag exceeds the text limit.")
        data = response.read(size)
        size -= len(data)
    elif kind == b"commit":
        data = None
        # Only the commit's identity and type are needed. Drain its contents in chunks.
        while size:
            chunk = response.read(min(size, 65536))
            if not chunk:
                break
            size -= len(chunk)
    else:
        raise CheckError("The release tag does not resolve to a commit.")
    if size or response.read(1) != b"\n":
        raise CheckError("Git returned incomplete object data.")
    return kind, data


def parse_annotation(data, oid_size):
    text = data.decode("utf-8")
    header, separator, message = text.partition("\n\n")
    lines = header.split("\n", 4)
    if not separator or "\0" in text or len(lines) not in (3, 4):
        raise CheckError("An annotated tag has invalid headers.")
    object_line, type_line, name_line = lines[:3]
    tagger = lines[3] if len(lines) == 4 else None
    target = object_line.removeprefix("object ").encode("utf-8")
    name = name_line.removeprefix("tag ")
    if (not object_line.startswith("object ") or len(target) != oid_size
            or not OID.fullmatch(target) or type_line not in ("type commit", "type tag")
            or not name_line.startswith("tag ") or not name.strip()
            or (tagger is not None and not tagger.startswith("tagger "))):
        raise CheckError("An annotated tag has invalid headers.")
    return target, type_line.removeprefix("type ").encode("ascii"), name, message, tagger


def tag_fields(tag, expected):
    ref = f"refs/tags/{tag}"
    ref_bytes = ref.encode("utf-8")
    refs = git_output("for-each-ref", "--format=%(objectname) %(refname)", "--", ref)
    # Compare ref names literally, including case on case-insensitive filesystems.
    matches = []
    for line in refs.splitlines():
        oid, _, name = line.partition(b" ")
        if name == ref_bytes:
            matches.append(oid)
    if len(matches) != 1 or not OID.fullmatch(matches[0]):
        raise CheckError("The requested exact local tag is unavailable.")
    oid = matches[0]
    if len(oid) != len(expected):
        raise CheckError("The expected commit uses a different object format from the repository.")
    yield "local tag name", path_for_scan(tag)

    with git_objects() as objects:
        visited = set()
        expected_kind = None
        while oid not in visited:
            visited.add(oid)
            kind, data = read_tag_or_commit(objects, oid)
            if expected_kind is not None and kind != expected_kind:
                raise CheckError("An annotated tag declares the wrong target type.")
            if kind == b"commit":
                if oid != expected:
                    raise CheckError("The release tag does not point to the expected commit.")
                return
            oid, expected_kind, name, message, tagger = parse_annotation(data, len(oid))
            location = f"annotated tag {len(visited)}"
            yield f"{location} name", path_for_scan(name)
            yield f"{location} message", message
            if tagger:
                yield f"{location} tagger", tagger
        raise CheckError("The release contains a cyclic tag chain.")


def report_finding(location, value):
    finding = private_reference(value)
    if finding is None:
        return 0
    category, line = finding
    print(f"{location}, line {line}: {category} (value withheld)", file=sys.stderr)
    return 1


def main():
    parser = WithholdingParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="name of the exact local Git tag")
    parser.add_argument("--commit", required=True, help="expected full Git commit ID")
    parser.add_argument("--release-json", required=True, type=Path, help="path to the UTF-8 release metadata file")
    args = parser.parse_args()
    try:
        expected = args.commit.lower().encode("utf-8")
        if not OID.fullmatch(expected):
            raise CheckError("The expected commit must be a full Git object ID.")
        failures = sum(report_finding(*field) for field in release_fields(args.release_json, args.tag))
        failures += sum(report_finding(*field) for field in tag_fields(args.tag, expected))
    except CheckError as error:
        print(f"Release check could not complete: {error}", file=sys.stderr)
        return 2
    except UnicodeError:
        print("Release check could not complete: Release fields and annotations must be valid UTF-8.",
              file=sys.stderr)
        return 2
    except (OSError, ValueError):
        print("Release check could not complete: Git could not be accessed or returned invalid data.",
              file=sys.stderr)
        return 2
    if failures:
        print(f"Release check failed with {failures} finding(s).", file=sys.stderr)
        return 1
    print("Release check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
