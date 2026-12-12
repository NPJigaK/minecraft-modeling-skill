"""Reproduce the installable profile from Git with no working-tree inputs."""

import hashlib
import json
import sys
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_install import build, install_markdown
from check_model import inspect_model
from check_public_records import git_output
from check_skill import SKILL_NAME
from distribution import DistributionError, verify_tree

SATCHEL = "assets/examples/field-satchel/"
EXPECTED = {
    "SKILL.md", "README.md", "LICENSE", "docs/examples.md", "docs/model-checks.md",
    "references/finish-quality.md", "references/use-cases.md", "references/modeling-decisions.md",
    "scripts/check_model.py", SATCHEL + "satchel.bbmodel", SATCHEL + "satchel.png", SATCHEL + "comparison.png",
}


def stamp(path):
    with path.open("rb") as stream:
        return path.stat().st_size, hashlib.file_digest(stream, "sha256").hexdigest()


class InstallationTest(unittest.TestCase):
    def test_reproducible_complete_offline_tree(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        first, second = directory / "first", directory / "second"
        with chdir(ROOT):
            commit = build("HEAD", first)
            self.assertEqual(build(commit, second), commit)
            with self.assertRaises(DistributionError):
                build(commit, first)
        name = SKILL_NAME + ".zip"
        for filename in (name, "install.inventory.json"):
            self.assertEqual(stamp(first / filename), stamp(second / filename))
        with ZipFile(first / name) as bundle:
            self.assertCountEqual(bundle.namelist(), [SKILL_NAME + "/" + path for path in EXPECTED])
            for info in bundle.infolist():
                self.assertEqual(info.external_attr >> 16, 0o100644)
            bundle.extractall(directory)
        root = directory / SKILL_NAME
        manifest = first / "install.inventory.json"
        self.assertEqual(json.loads(manifest.read_text(encoding="utf-8"))["source_commit"], commit)
        self.assertEqual(verify_tree(root, manifest), len(EXPECTED))
        with chdir(ROOT):
            for path in EXPECTED:
                if not path.endswith(".md"):
                    data = git_output("cat-file", "blob", f"{commit}:{path}")
                    self.assertEqual(stamp(root / path), (len(data), hashlib.sha256(data).hexdigest()))
        report = inspect_model(root / SATCHEL / "satchel.bbmodel")
        self.assertEqual(report["status"], "complete", report["issues"])
        self.assertEqual(report["scope"]["measured_faces"], 126)
        skill = (root / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("[Small prop](" + SATCHEL + "satchel.bbmodel)", skill)
        self.assertIn("16 × 16 icon design notes", skill)
        self.assertNotIn("Open the local player", skill)
        self.assertNotIn("](https://", skill)
        notes = (root / "docs/examples.md").read_text(encoding="utf-8")
        self.assertIn(f"/blob/{commit}/{SATCHEL}inventory-icon.png", notes)
        self.assertNotRegex(notes, r"!\[.*?\]\(https?://")
        self.assertIn(commit, (root / "README.md").read_text(encoding="utf-8"))
        (root / "scripts/unreviewed.py").write_text("pass\n", encoding="utf-8")
        with self.assertRaisesRegex(DistributionError, "1 extra"):
            verify_tree(root, manifest)

    def test_new_skill_dependency_needs_a_local_target(self):
        for tracked in (set(), {"scripts/new.py"}):
            with self.subTest(tracked=tracked), self.assertRaises(DistributionError):
                install_markdown("SKILL.md", "---\nname: example\n---\n[New](scripts/new.py)", "0" * 40, tracked)


if __name__ == "__main__":
    unittest.main()
