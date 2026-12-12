import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_bird_mech import JAVA, ORIGINALS, PNG, REGENERATE, VerificationError, regenerate, verify


class BirdMechGenerationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.originals = self.directory / "originals"
        self.originals.mkdir()
        for name in ("bird-mech.bbmodel", "bird.gltf", "bird-mech.png"):
            shutil.copyfile(ORIGINALS / name, self.originals / name)
        self.model_path = self.originals / "bird-mech.bbmodel"

    def test_originals_regenerate_checked_in_outputs(self):
        verify(ORIGINALS)

    def test_geometry_edit_reports_stale_mesh(self):
        model = json.loads(self.model_path.read_text(encoding="utf-8"))
        body = next(cube for cube in model["elements"] if cube["name"] == "body_shell")
        body["to"][0] += 1
        self.model_path.write_text(json.dumps(model), encoding="utf-8")

        with self.assertRaises(VerificationError) as caught:
            verify(self.originals)
        message = str(caught.exception)
        self.assertIn(f"/wing-mech-fabric/{JAVA.as_posix()}", message)
        self.assertNotIn(PNG.name, message)
        self.assertIn(REGENERATE, message)

    def test_explicit_identity_transforms_regenerate_checked_in_outputs(self):
        model = json.loads(self.model_path.read_text(encoding="utf-8"))
        for cube in model["elements"]:
            cube.update(rotation=[0, 0, 0], inflate=0, stretch=[1, 1, 1], scale=[1, 1, 1], rescale=False)
        for group in model["groups"]:
            group.update(rotation=[0, 0, 0], scale=[1, 1, 1])
        self.model_path.write_text(json.dumps(model), encoding="utf-8")
        verify(self.originals)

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

                result = regenerate(self.originals, self.directory)

                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"Unsupported {kind} {field} in {part}:", result.stderr)
                self.assertFalse((self.directory / JAVA).exists())
                self.assertFalse((self.directory / PNG).exists())
