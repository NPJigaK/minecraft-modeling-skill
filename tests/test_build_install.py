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
from build_install import build, install_markdown, linked_project
from check_model import inspect_model
from check_public_records import git_output
from check_skill import SKILL_NAME
from distribution import DistributionError, verify_tree
from install_scope import EXAMPLES, PLAYBACK

SATCHEL = "assets/examples/field-satchel/"
EXPECTED = {
    "SKILL.md", "README.md", "LICENSE", "docs/examples.md", "docs/model-checks.md",
    "references/finish-quality.md", "references/use-cases.md", "references/modeling-decisions.md",
    "scripts/check_model.py", "docs/verification.md", *EXAMPLES,
    *(PLAYBACK + name for name in ("A.bbmodel", "B.bbmodel", "toolbox.png", "end-poses.png", "prompt.ja.txt")),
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
        self.assertEqual(len(EXPECTED), 139)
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
            data = git_output("cat-file", "blob", f"{commit}:LICENSE")
            self.assertEqual(stamp(root / "LICENSE"), (len(data), hashlib.sha256(data).hexdigest()))
        report = inspect_model(root / SATCHEL / "satchel.bbmodel")
        self.assertEqual(report["status"], "complete", report["issues"])
        self.assertEqual(report["scope"]["measured_faces"], 126)
        skill = (root / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("[Small prop](" + SATCHEL + "satchel.bbmodel)", skill)
        self.assertIn("native 16 × 16 icon", skill)
        self.assertIn("Use the local player", skill)
        self.assertNotIn("](https://", skill)
        notes = (root / "docs/examples.md").read_text(encoding="utf-8")
        self.assertIn(f"](../{SATCHEL}inventory-icon.png)", notes)
        self.assertIn("](../assets/examples/rx78-hammer-shockwave/preview.html)", notes)
        checks = (root / "docs/model-checks.md").read_text(encoding="utf-8")
        self.assertIn(f"/blob/{commit}/tests/test_box_uv.py", checks)
        self.assertIn("](../assets/examples/grassland-creature-two-clients/README.md)", checks)
        self.assertNotRegex(notes, r"!\[.*?\]\(https?://")
        readme = (root / "README.md").read_text(encoding="utf-8")
        for text in (commit, "## Input support", "## Outputs and target environments", "](docs/verification.md)"):
            self.assertIn(text, readme)
        self.assertNotIn("optional full source", readme)
        practice = (root / "docs/verification.md").read_text(encoding="utf-8")
        self.assertIn(f"/blob/{commit}/docs/verification.md#checking-the-public-trial-files", practice)
        self.assertIn("python -B scripts/check_trial_records.py", practice)
        (root / "scripts/unreviewed.py").write_text("pass\n", encoding="utf-8")
        with self.assertRaisesRegex(DistributionError, "1 extra"):
            verify_tree(root, manifest)

    def test_linked_texture_must_match_both_path_and_pixels(self):
        name = "assets/examples/rx78-beam-rifle-model-comparison/astra/beam_rifle.bbmodel"
        with chdir(ROOT):
            data = git_output("cat-file", "blob", f"HEAD:{name}")
        png = name.removesuffix(".bbmodel") + ".png"
        with self.assertRaisesRegex(DistributionError, "Embedded texture differs"):
            linked_project(name, data, {png: {"size": 0, "sha256": "0" * 64}})
        project = json.loads(data)
        project["textures"][0]["relative_path"] = "../beam_rifle.png"
        with self.assertRaisesRegex(DistributionError, "Unexpected texture layout"):
            linked_project(name, json.dumps(project).encode(), {})

    def test_new_skill_dependency_needs_a_local_target(self):
        for tracked in (set(), {"scripts/new.py"}):
            with self.subTest(tracked=tracked), self.assertRaises(DistributionError):
                install_markdown("SKILL.md", "---\nname: example\n---\n[New](scripts/new.py)", "0" * 40, tracked)


if __name__ == "__main__":
    unittest.main()
