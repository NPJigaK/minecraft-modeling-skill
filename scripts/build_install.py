#!/usr/bin/env python3
"""Build a reproducible installation ZIP and inventory from a reviewed Git commit."""

import argparse
import base64
import hashlib
import json
import posixpath
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from check_public_records import CheckError, entries, git_objects
from check_skill import SKILL_NAME
from distribution import DistributionError, create_inventory, verify_tree, write_inventory
from install_scope import DESTINATIONS, EXAMPLES, FILES, GUIDE, LINKED_PROJECTS, PRACTICE


REPOSITORY = "https://github.com/NPJigaK/minecraft-modeling-skill"
LINK = re.compile(r"(!?)(\[[^\]\n]*\])\(([^()\s]+)\)")
DISPLAY_ELEMENT = "04d5c585-662c-52d3-8c09-ff31a39775b9"


def install_markdown(source, text, commit, tracked):
    """Keep teaching links local. Pin contributor-only references to this commit."""
    destination = DESTINATIONS[source]

    def link(match):
        image, label, href = match.groups()
        url = urlsplit(href)
        if url.scheme or url.netloc or not url.path:
            return match.group()
        path = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(url.path)))
        if path not in tracked:
            raise DistributionError(f"Missing source link target in {source}.")
        fragment = "#" + url.fragment if url.fragment else ""
        if path in DESTINATIONS:
            # Keep the original spelling and escaping unless a guide moves.
            if destination == source and path == DESTINATIONS[path]:
                return match.group()
            target = posixpath.relpath(DESTINATIONS[path], posixpath.dirname(destination) or ".") + fragment
        elif source == PRACTICE and path == destination:
            # The historical verification page is replaced by this guide in the ZIP.
            target = f"{REPOSITORY}/blob/{commit}/{quote(path)}{fragment}"
        elif path in DESTINATIONS.values():
            return match.group()
        elif not image and (source == GUIDE or source == "docs/model-checks.md"):
            target = f"{REPOSITORY}/blob/{commit}/{quote(path)}{fragment}"
        else:
            raise DistributionError(f"Missing local teaching file in {source}: {path}")
        return f"{image}{label}({target})"

    return LINK.sub(link, text)


def unique_model_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise DistributionError("The project has duplicate JSON keys.")
    return result


def linked_project(path, data, tracked):
    """Use the identical sibling PNG as the sole texture for two Java projects."""
    project = json.loads(data, object_pairs_hook=unique_model_keys)
    texture, = project["textures"]
    sibling = path.removesuffix(".bbmodel") + ".png"
    prefix = "data:image/png;base64,"
    if (texture.get("mode") != "bitmap" or texture.get("relative_path") != posixpath.basename(sibling)
            or texture.get("name") != texture["relative_path"] or not texture.get("source", "").startswith(prefix)):
        raise DistributionError(f"Unexpected texture layout in {path}.")
    embedded = base64.b64decode(texture.pop("source")[len(prefix):], validate=True)
    png = tracked[sibling]
    if len(embedded) != png["size"] or hashlib.sha256(embedded).hexdigest() != png["sha256"]:
        raise DistributionError(f"Embedded texture differs from {sibling}.")
    texture["mode"] = "link"

    # One label is ambiguous to the static text analyzer in a large project.
    # The outliner uses the UUID. No animated or name-bound edits are allowed.
    if "/finished/" in path:
        element, = (item for item in project["elements"] if item.get("uuid") == DISPLAY_ELEMENT)
        if (element["name"] != "Grip seating strip" or project.get("animations")
                or data.count(element["name"].encode()) != 1):
            raise DistributionError(f"Review the display label in {path}.")
        element["name"] = "Grip seating trim"
    return (json.dumps(project, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def read_blob(objects, oid, expected):
    """Read a committed blob and verify its size and digest before packaging."""
    request, response = objects
    request.write(oid + b"\n")
    request.flush()
    if response.readline().split() != [oid, b"blob", str(expected["size"]).encode()]:
        raise DistributionError("Unexpected installation blob.")
    data = response.read(expected["size"])
    if response.read(1) != b"\n" or hashlib.sha256(data).hexdigest() != expected["sha256"]:
        raise DistributionError("Installation blob differs from its source inventory.")
    return data


def package_files(commit, tracked):
    ids = {path.decode(): oid for oid, path in entries(commit)}
    with git_objects() as objects:
        for src, name in sorted(DESTINATIONS.items(), key=lambda item: item[1]):
            data = read_blob(objects, ids[src], tracked[src])
            if src in LINKED_PROJECTS:
                data = linked_project(src, data, tracked)
            elif src.endswith(".md"):
                text = install_markdown(src, data.decode(), commit, tracked)
                if src == GUIDE:
                    # Keep the actual support limits from the repository README.
                    readme = read_blob(objects, ids["README.md"], tracked["README.md"]).decode()
                    start = readme.index("\n## Input support\n")
                    end = readme.index("\n## Feedback\n", start)
                    text += readme[start:end]
                    text += f"\n[Source revision]({REPOSITORY}/tree/{commit}) · {commit}\n"
                data = text.encode()
            yield name, data


def build(revision, output):
    source = create_inventory(revision, "full source")
    commit = source["source_commit"]
    tracked = {entry["path"]: entry for entry in source["files"]}
    if not set(tracked).issuperset((*FILES, "README.md")):
        raise DistributionError("This revision lacks files required by the installation package.")
    if sorted(path for path in tracked if path.startswith("assets/examples/")) != EXAMPLES:
        raise DistributionError("Review the changed example list before building the installation package.")
    if output.exists():
        raise DistributionError("Choose a new output directory.")
    members = []
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        archive = work / f"{SKILL_NAME}.zip"
        manifest = work / "install.inventory.json"
        with ZipFile(archive, "x", compression=ZIP_STORED) as bundle:
            for name, data in package_files(commit, tracked):
                entry = ZipInfo(f"{SKILL_NAME}/{name}")
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                bundle.writestr(entry, data)
                members.append({"path": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})

        write_inventory(manifest, {**source, "label": f"install-{commit}", "files": members})
        # Only unpack the ZIP just created from the fixed paths above.
        with ZipFile(archive) as bundle:
            bundle.extractall(work)
        verify_tree(work / SKILL_NAME, manifest)
        output.mkdir()
        for artifact in (manifest, archive):
            with artifact.open("rb") as stream, (output / artifact.name).open("xb") as target:
                while chunk := stream.read(1024 * 1024):
                    target.write(chunk)
    return commit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True, help="Git revision to package")
    parser.add_argument("--output", type=Path, required=True, help="new directory for the ZIP and its inventory")
    args = parser.parse_args()
    try:
        commit = build(args.ref, args.output)
    except (CheckError, DistributionError, KeyError, OSError, TypeError, ValueError) as exc:
        print(f"Cannot build the installation package: {exc}", file=sys.stderr)
        return 1
    print(f"Verified {len(FILES)} installation files from {commit}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
