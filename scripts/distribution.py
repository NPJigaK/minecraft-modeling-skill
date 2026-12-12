#!/usr/bin/env python3
"""Create a Git distribution inventory or verify an extracted Skill against it."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
import unicodedata
from pathlib import Path

from check_public_records import CheckError, git_objects, git_output, resolve_commit
from check_skill import check_skill


SCHEMA_VERSION = 1
CHUNK_SIZE = 1024 * 1024
GIT_OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
SHA256 = re.compile(r"[0-9a-f]{64}")
RESERVED_NAME = re.compile(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³]", re.I)
REQUIRED_FILES = {"SKILL.md", "README.md", "LICENSE", "scripts/check_model.py"}


class DistributionError(Exception):
    """The inventory or distribution could not be verified."""


def has_control_characters(value):
    return any(unicodedata.category(character) in {"Cc", "Cs"} for character in value)


def validate_label(label):
    if not isinstance(label, str) or not label.strip() or has_control_characters(label):
        raise DistributionError("The inventory label must be a nonempty, printable string.")


def path_parts(path):
    if not isinstance(path, str) or has_control_characters(path) or any(c in path for c in '<>:"\\|?*'):
        raise DistributionError("The inventory contains an invalid file path.")
    parts = path.split("/")
    for part in parts:
        if (not part or part.endswith((".", " ")) or part.casefold() == ".git"
                or RESERVED_NAME.fullmatch(part.split(".", 1)[0].rstrip(" "))):
            raise DistributionError("The inventory contains an invalid file path.")
    return parts


def inventory_paths(files):
    expected = {}
    directories = set()
    portable_paths = {}
    for entry in files:
        if not isinstance(entry, dict) or set(entry) != {"path", "size", "sha256"}:
            raise DistributionError("The inventory contains an invalid file record.")
        path, size, digest = entry["path"], entry["size"], entry["sha256"]
        parts = path_parts(path)
        if type(size) is not int or size < 0 or not isinstance(digest, str) or not SHA256.fullmatch(digest):
            raise DistributionError("The inventory contains an invalid file size or SHA-256.")
        if path in expected:
            raise DistributionError("The inventory contains duplicate file paths.")
        expected[path] = (size, digest)

        for depth in range(1, len(parts) + 1):
            prefix = "/".join(parts[:depth])
            portable = unicodedata.normalize("NFC", prefix).casefold()
            if portable_paths.setdefault(portable, prefix) != prefix:
                raise DistributionError("The inventory contains file paths that collide on some filesystems.")
            if depth < len(parts):
                directories.add(prefix)

    if directories.intersection(expected):
        raise DistributionError("The inventory uses a file path as a directory.")
    if (not REQUIRED_FILES.issubset(expected) or any(expected[path][0] == 0 for path in REQUIRED_FILES)
            or not any(path.startswith("assets/examples/") and size for path, (size, _) in expected.items())):
        raise DistributionError("The inventory is missing required Skill, README, license, example or script files.")
    return expected, directories


def hash_bytes(stream, size):
    digest = hashlib.sha256()
    while size:
        chunk = stream.read(min(CHUNK_SIZE, size))
        if not chunk:
            raise DistributionError("File data ended before its expected size.")
        digest.update(chunk)
        size -= len(chunk)
    return digest.hexdigest()


def hash_blob(objects, oid):
    request, response = objects
    request.write(oid + b"\n")
    request.flush()
    header = response.readline().split()
    if len(header) != 3 or header[:2] != [oid, b"blob"] or not header[2].isdigit():
        raise DistributionError("A required Git blob could not be read.")
    size = int(header[2])
    digest = hash_bytes(response, size)
    if response.read(1) != b"\n":
        raise DistributionError("Git returned an incomplete blob.")
    return size, digest


def create_inventory(revision, label):
    validate_label(label)
    commit = resolve_commit(revision)
    listing = git_output("ls-tree", "-r", "--full-tree", "-z", commit)
    files = []
    hashes = {}
    with git_objects() as objects:
        for record in listing.split(b"\0"):
            if not record:
                continue
            metadata, raw_path = record.split(b"\t", 1)
            mode, kind, oid = metadata.split()
            if mode not in {b"100644", b"100755"} or kind != b"blob":
                raise DistributionError("The Git revision contains a symlink or another unsupported entry.")
            path = raw_path.decode("utf-8")
            if oid not in hashes:
                hashes[oid] = hash_blob(objects, oid)
            size, digest = hashes[oid]
            files.append({"path": path, "size": size, "sha256": digest})

    files.sort(key=lambda entry: entry["path"])
    inventory_paths(files)
    return {"schema_version": SCHEMA_VERSION, "label": label, "source_commit": commit.decode("ascii"), "files": files}


def write_inventory(path, inventory):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent,
                                         delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(inventory, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise DistributionError("The inventory contains duplicate JSON keys.")
    return result


def read_inventory(path):
    try:
        inventory = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    except (ValueError, RecursionError):
        raise DistributionError("The inventory is not valid JSON.") from None
    if not isinstance(inventory, dict) or set(inventory) != {"schema_version", "label", "source_commit", "files"}:
        raise DistributionError("The inventory has an invalid format.")
    version = inventory["schema_version"]
    if type(version) is not int or version != SCHEMA_VERSION:
        raise DistributionError("The inventory schema version is unsupported.")
    validate_label(inventory["label"])
    commit = inventory["source_commit"]
    if not isinstance(commit, str) or not GIT_OID.fullmatch(commit) or not commit.strip("0"):
        raise DistributionError("The inventory needs a full Git commit ID.")
    if not isinstance(inventory["files"], list):
        raise DistributionError("The inventory files must be a list.")
    return inventory_paths(inventory["files"])


def is_link(status):
    return stat.S_ISLNK(status.st_mode) or bool(
        getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def verify_tree(root, manifest):
    root_status = root.lstat()
    if is_link(root_status) or not stat.S_ISDIR(root_status.st_mode):
        raise DistributionError("The distribution root must be a directory without a symlink or reparse point.")
    root = root.resolve(strict=True)
    manifest_status = manifest.lstat()
    if is_link(manifest_status) or not stat.S_ISREG(manifest_status.st_mode):
        raise DistributionError("The inventory must be a regular file.")
    manifest = manifest.resolve(strict=True)
    if manifest.is_relative_to(root):
        raise DistributionError("Keep the inventory outside the distribution root.")
    expected, directories = read_inventory(manifest)

    pending = [(root, "")]
    seen = set()
    extra = modified = 0
    while pending:
        directory, prefix = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                path = prefix + entry.name
                status = entry.stat(follow_symlinks=False)
                if is_link(status):
                    raise DistributionError("The distribution contains a symlink or reparse point.")
                if stat.S_ISDIR(status.st_mode):
                    if path in directories:
                        pending.append((entry.path, path + "/"))
                    else:
                        extra += 1
                elif not stat.S_ISREG(status.st_mode):
                    raise DistributionError("The distribution contains an unsupported filesystem entry.")
                elif path not in expected:
                    extra += 1
                else:
                    seen.add(path)
                    size, digest = expected[path]
                    if status.st_size != size:
                        modified += 1
                        continue
                    with open(entry.path, "rb") as stream:
                        if hash_bytes(stream, size) != digest or stream.read(1):
                            modified += 1

    missing = len(expected) - len(seen)
    if missing or extra or modified:
        raise DistributionError(f"The distribution differs from the inventory ({missing} missing, {extra} extra, "
                                f"{modified} modified).")
    findings = check_skill(root)
    if findings:
        raise DistributionError(f"Skill metadata and local link validation failed ({len(findings)} finding(s)).")
    return len(seen)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create", help="write an inventory from Git object bytes")
    create.add_argument("--ref", required=True, help="Git revision to inventory")
    create.add_argument("--label", help="exact inventory label (defaults to the Git revision argument)")
    create.add_argument("--output", required=True, type=Path, help="inventory path outside the extracted tree")
    verify = commands.add_parser("verify", help="check an extracted tree and its Skill metadata and links")
    verify.add_argument("--manifest", required=True, type=Path, help="separately obtained inventory file")
    verify.add_argument("--root", required=True, type=Path, help="root of the extracted Skill")
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == "create":
            label = arguments.ref if arguments.label is None else arguments.label
            inventory = create_inventory(arguments.ref, label)
            write_inventory(arguments.output, inventory)
            print(f"Wrote an inventory for {len(inventory['files'])} file(s).")
        else:
            count = verify_tree(arguments.root, arguments.manifest)
            print(f"Verified {count} file(s), Skill metadata and local links.")
    except (DistributionError, CheckError) as error:
        print(f"Distribution check failed: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError, RuntimeError):
        print("Distribution check failed: a required file or Git object could not be accessed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
