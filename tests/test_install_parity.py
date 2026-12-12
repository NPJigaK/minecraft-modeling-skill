"""Check that the installed Skill preserves the source teaching examples."""

import base64
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_install import build
from check_public_records import git_output
from check_skill import SKILL_NAME
from distribution import create_inventory


EXAMPLES = "assets/examples/"
CHECKER = "scripts/check_model.py"
SATCHEL = EXAMPLES + "field-satchel/satchel.bbmodel"
SHOCKWAVE = EXAMPLES + "rx78-hammer-shockwave/"
GLIDER = EXAMPLES + "grassland-creature-two-clients/fold-study/"
RIFLES = EXAMPLES + "rx78-beam-rifle-model-comparison/"
FINISHED_RIFLE = RIFLES + "finished/beam_rifle.bbmodel"
LINKED_RIFLES = {RIFLES + "astra/beam_rifle.bbmodel", FINISHED_RIFLE}
GRIP_PART = "04d5c585-662c-52d3-8c09-ff31a39775b9"
PLAYBACK = "tests/visual/toolbox-motion/playback/"
PLAYBACK_MODELS = {PLAYBACK + "A.bbmodel", PLAYBACK + "B.bbmodel"}
REQUIRED = {
    "SKILL.md", "docs/examples.md", CHECKER,
    SHOCKWAVE + "preview.html", SHOCKWAVE + "player.js", SHOCKWAVE + "shockwave.js",
    SHOCKWAVE + "floor.png", SHOCKWAVE + "air-streaks.png",
    GLIDER + "glide-in-game.gif", GLIDER + "glide-in-game.mp4",
    PLAYBACK + "toolbox.png", PLAYBACK + "end-poses.png", PLAYBACK + "prompt.ja.txt",
} | PLAYBACK_MODELS


class InstallParityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        output = work / "distribution"
        with chdir(ROOT):
            cls.commit = build("HEAD", output)
            source = create_inventory(cls.commit, "source for installation parity")
        cls.source = {entry["path"]: entry for entry in source["files"]}
        cls.installed = work / SKILL_NAME
        with ZipFile(output / f"{SKILL_NAME}.zip") as bundle:
            bundle.extractall(work)

    def assert_file_matches_source(self, name):
        self.assertIn(name, self.source)
        expected = self.source[name]
        installed = self.installed / name
        self.assertTrue(installed.is_file())
        self.assertEqual(installed.stat().st_size, expected["size"])
        with installed.open("rb") as stream:
            self.assertEqual(hashlib.file_digest(stream, "sha256").hexdigest(), expected["sha256"])

    def test_teaching_files_match_source_bytes(self):
        examples = {path for path in self.source if path.startswith(EXAMPLES)}
        installed_examples = {
            path.relative_to(self.installed).as_posix()
            for path in (self.installed / EXAMPLES).rglob("*") if path.is_file()
        }
        self.assertSetEqual(installed_examples, examples)
        references = {path for path in self.source if path.startswith("references/")}
        for name in sorted((examples | references | REQUIRED) - LINKED_RIFLES):
            with self.subTest(file=name):
                self.assert_file_matches_source(name)

    def test_linked_rifles_keep_the_original_texture_and_model_fields(self):
        for name in sorted(LINKED_RIFLES):
            with self.subTest(model=name):
                with chdir(ROOT):
                    original = json.loads(git_output("cat-file", "blob", f"{self.commit}:{name}"))
                texture, = original["textures"]
                self.assertEqual(texture["mode"], "bitmap")
                self.assertEqual(texture["relative_path"], "beam_rifle.png")
                prefix, encoded = texture.pop("source").split(",", 1)
                self.assertEqual(prefix, "data:image/png;base64")
                embedded = base64.b64decode(encoded, validate=True)
                png = Path(name).with_name(texture["relative_path"]).as_posix()
                self.assert_file_matches_source(png)
                self.assertEqual(len(embedded), self.source[png]["size"])
                self.assertEqual(hashlib.sha256(embedded).hexdigest(), self.source[png]["sha256"])
                texture["mode"] = "link"

                if name == FINISHED_RIFLE:
                    grip, = (element for element in original["elements"] if element.get("uuid") == GRIP_PART)
                    self.assertTrue(grip["name"].endswith(" strip"))
                    grip["name"] = grip["name"].removesuffix(" strip") + " trim"

                installed = json.loads((self.installed / name).read_bytes())
                self.assertSetEqual(set(installed), set(original))
                changed = [field for field in original
                           if json.dumps(installed[field], sort_keys=True) != json.dumps(original[field], sort_keys=True)]
                self.assertEqual(changed, [], "Rifle fields differ beyond the expected texture and name changes")

    def test_installed_checker_reproduces_full_model_reports(self):
        models = {path for path in self.source if path.startswith(EXAMPLES) and path.endswith(".bbmodel")}
        self.assertTrue(models)
        for model in sorted(models | PLAYBACK_MODELS):
            with self.subTest(model=model):
                # Both invocations use the same relative model path and resolve textures in their own trees.
                args = [sys.executable, "-B", CHECKER, model, "--json"]
                if model == SATCHEL:
                    args.extend(["--target", "1", "--pair", "Left handle foot", "Left handle upright"])
                original = subprocess.run(args, cwd=ROOT, capture_output=True, encoding="utf-8", check=False)
                installed = subprocess.run(args, cwd=self.installed, capture_output=True, encoding="utf-8", check=False)
                self.assertIn(original.returncode, (0, 2), original.stderr)
                self.assertEqual(installed.returncode, original.returncode, installed.stderr)
                source_report = json.loads(original.stdout)
                installed_report = json.loads(installed.stdout)
                self.assertSetEqual(set(installed_report), set(source_report))
                changed = [field for field in source_report if source_report[field] != installed_report[field]]
                self.assertEqual(changed, [], "Changed fields in the full checker report")


if __name__ == "__main__":
    unittest.main()
