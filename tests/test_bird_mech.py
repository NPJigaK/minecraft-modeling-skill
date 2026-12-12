import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


EXAMPLES = Path(__file__).resolve().parents[1] / "assets" / "examples"
ORIGINALS = EXAMPLES / "wing-mech"
TRIAL = EXAMPLES / "java-1.21.1" / "wing-mech-fabric"
JAVA = Path("src/trial/birdmech/BirdMechMesh.java")
PNG = Path("resources/assets/birdmechtrial/textures/entity/bird_mech.png")


class BirdMechGenerationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.originals = self.directory / "originals"
        self.originals.mkdir()
        for name in ("bird-mech.bbmodel", "bird.gltf", "bird-mech.png"):
            shutil.copyfile(ORIGINALS / name, self.originals / name)
        shutil.copyfile(TRIAL / "generate.py", self.directory / "generate.py")
        for output in (JAVA, PNG):
            (self.directory / output).parent.mkdir(parents=True)
        self.model_path = self.originals / "bird-mech.bbmodel"

    def generate(self):
        return subprocess.run(
            [sys.executable, "-X", "utf8", "generate.py", str(self.originals)],
            cwd=self.directory, capture_output=True, encoding="utf-8",
        )

    def assert_matches_trial(self):
        result = self.generate()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (self.directory / JAVA).read_text(encoding="utf-8"),
            (TRIAL / JAVA).read_text(encoding="utf-8"),
        )
        self.assertEqual((self.directory / PNG).stat().st_size, (TRIAL / PNG).stat().st_size)
        with (self.directory / PNG).open("rb") as generated, (TRIAL / PNG).open("rb") as checked_in:
            self.assertEqual(hashlib.file_digest(generated, "sha256").hexdigest(),
                             hashlib.file_digest(checked_in, "sha256").hexdigest())

    def test_originals_regenerate_checked_in_outputs(self):
        self.assert_matches_trial()

    def test_explicit_identity_transforms_regenerate_checked_in_outputs(self):
        model = json.loads(self.model_path.read_text(encoding="utf-8"))
        for cube in model["elements"]:
            cube.update(rotation=[0, 0, 0], inflate=0, stretch=[1, 1, 1], scale=[1, 1, 1], rescale=False)
        for group in model["groups"]:
            group.update(rotation=[0, 0, 0], scale=[1, 1, 1])
        self.model_path.write_text(json.dumps(model), encoding="utf-8")
        self.assert_matches_trial()

    def test_unsupported_transform_is_rejected_before_writing_outputs(self):
        original = self.model_path.read_text(encoding="utf-8")
        for records, part, kind, field, value in (
            ("elements", "right_wing_shell", "cube", "rotation", [0, 0, 30]),
            ("elements", "right_wing_shell", "cube", "inflate", 0.25),
            ("elements", "right_wing_shell", "cube", "stretch", [1, 2, 1]),
            ("elements", "right_wing_shell", "cube", "scale", [1, 1, 2]),
            ("elements", "right_wing_shell", "cube", "rescale", True),
            ("elements", "right_wing_shell", "cube", "rotated", True),
            ("elements", "right_wing_shell", "cube", "size", [1, 2, 3]),
            ("groups", "right_wing", "group", "rotation", [0, 0, 30]),
            ("groups", "right_wing", "group", "scale", [1, 1, 2]),
        ):
            with self.subTest(kind=kind, field=field):
                model = json.loads(original)
                record = next(entry for entry in model[records] if entry["name"] == part)
                record[field] = value
                self.model_path.write_text(json.dumps(model), encoding="utf-8")

                result = self.generate()

                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"Unsupported {kind} {field} in {part}:", result.stderr)
                self.assertFalse((self.directory / JAVA).exists())
                self.assertFalse((self.directory / PNG).exists())
