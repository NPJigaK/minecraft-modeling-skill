#!/usr/bin/env python3
"""Build a reproducible installation ZIP and inventory from a reviewed Git commit."""

import argparse
import hashlib
import posixpath
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from check_public_records import CheckError, git_output
from check_skill import SKILL_NAME
from distribution import DistributionError, create_inventory, verify_tree, write_inventory


REPOSITORY = "https://github.com/NPJigaK/minecraft-modeling-skill"
GUIDE = "docs/install-guide.md"
# Only these paths enter the installed folder. The complete source release
# and its independent inventory continue to cover all files.
FILES = (
    "LICENSE", "SKILL.md", GUIDE, "docs/examples.md", "docs/model-checks.md",
    "references/finish-quality.md", "references/modeling-decisions.md", "references/use-cases.md",
    "scripts/check_model.py", "assets/examples/field-satchel/satchel.bbmodel",
    "assets/examples/field-satchel/satchel.png", "assets/examples/field-satchel/comparison.png",
)
DESTINATIONS = {path: "README.md" if path == GUIDE else path for path in FILES}
# For optional assets, give the agent local design notes to use offline.
# Their original source links remain available there for a separate review.
EXAMPLE_NOTES = {
    "assets/examples/rx78-shield/rx78-shield.bbmodel": "docs/examples.md#equipment-example",
    "assets/examples/field-satchel/inventory-icon.png": "docs/examples.md#field-satchel-model-and-inventory-icon",
    "assets/examples/rx78-hammer-shockwave/README.md": "docs/examples.md#animated-effect-example",
    "assets/examples/grassland-creature-two-clients/README.md#in-game-wing-motion":
        "docs/examples.md#posable-creature-example",
    "assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff":
        "README.md#optional-examples",
    "assets/examples/rx78-beam-rifle-model-comparison/finished/beam_rifle.bbmodel": "README.md#optional-examples",
    "assets/examples/rx78-beam-rifle-model-comparison/README.md#working-from-the-unreal-asset":
        "README.md#optional-examples",
}
LINK = re.compile(r"(!?)(\[[^\]\n]*\])\(([^()\s]+)\)")
SCOPE = ("Only the field satchel project is included here. Use the local example notes offline. "
         "The other projects, players, test fixtures and regeneration commands require the optional full source.")


def install_markdown(source, text, commit, tracked):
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
        if source == "SKILL.md" and path not in DESTINATIONS:
            if href == "README.md":
                return match.group()
            if href not in EXAMPLE_NOTES:
                raise DistributionError("A new Skill reference needs a bundled file or local guide.")
            target = EXAMPLE_NOTES[href]
            if href == "assets/examples/field-satchel/inventory-icon.png":
                label = "[16 × 16 icon design notes]"
        elif path in DESTINATIONS:
            target = posixpath.relpath(DESTINATIONS[path], posixpath.dirname(destination) or ".") + fragment
        else:
            # Never auto-load optional remote images when opening local notes.
            image = ""
            target = f"{REPOSITORY}/blob/{commit}/{quote(path)}{fragment}"
        return f"{image}{label}({target})"

    text = LINK.sub(link, text)
    if source == GUIDE:
        text += f"\n[Source revision]({REPOSITORY}/tree/{commit}) · {commit}\n"
    elif source == "SKILL.md":
        header, separator, body = text.partition("\n---\n")
        if not separator:
            raise DistributionError("Missing Skill front matter.")
        text = header + separator + "\n" + SCOPE + "\n" + body
    else:
        title, _, body = text.partition("\n")
        text = title + "\n\n" + SCOPE + "\n" + body
    return text.encode("utf-8")


def build(revision, output):
    source = create_inventory(revision, "full source")
    commit = source["source_commit"]
    tracked = {entry["path"] for entry in source["files"]}
    if not tracked.issuperset(FILES):
        raise DistributionError("This revision lacks files required by the installation package.")
    if output.exists():
        raise DistributionError("Choose a new output directory.")
    members = []
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        archive = work / f"{SKILL_NAME}.zip"
        manifest = work / "install.inventory.json"
        with ZipFile(archive, "x", compression=ZIP_STORED) as bundle:
            for src, name in sorted(DESTINATIONS.items(), key=lambda item: item[1]):
                data = git_output("cat-file", "blob", f"{commit}:{src}")
                if src.endswith(".md"):
                    data = install_markdown(src, data.decode("utf-8"), commit, tracked)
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
    except (CheckError, DistributionError, OSError, ValueError) as exc:
        print(f"Cannot build the installation package: {exc}", file=sys.stderr)
        return 1
    print(f"Verified {len(FILES)} installation files from {commit}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
