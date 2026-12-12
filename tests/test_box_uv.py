"""Generic Box UV references reopened in Blockbench Desktop 5.2.4."""

import json
import tempfile
import unittest
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from test_check_model import element, inspect_model, png


SIDES = ("east", "west", "up", "down", "south", "north")


def write_box_uv_references(directory):
    """Generate small editable .bbmodel files and the PNGs they reference."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)

    def key(name):
        return str(uuid5(NAMESPACE_URL, f"generic-box-uv-reference:{name}"))

    def cube(name, start, stop, **fields):
        return element(name, start, stop, uuid=key(name), origin=start, autouv=0, **fields)

    def faces():
        return {side: {"uv": [44, 38, 47, 41], "texture": slot, "rotation": rotation}
                for side, slot, rotation in zip(SIDES, (0, 1, 1, 0, 0, 1), (90, 270, 180, 0, 0, 90))}

    textures = []
    for slot, (name, width, height, logical_width, logical_height, color) in enumerate((
        ("blue.png", 64, 64, 64, 64, (22, 82, 152, 255)),
        ("red.png", 192, 128, 96, 64, (177, 65, 56, 255)),
    )):
        scanlines = b"".join(b"\0" + bytes(color if y % 4 >= 2 else (225, 225, 200, 255)) * width
                             for y in range(height))
        (directory / name).write_bytes(png(width, height, scanlines))
        textures.append({"uuid": key(name), "id": str(slot), "name": name, "relative_path": name,
                         "width": width, "height": height, "uv_width": logical_width, "uv_height": logical_height})

    def write(name, cubes, textures, box_uv=True):
        model = {"name": name, "meta": {"format_version": "5.0", "model_format": "free", "box_uv": box_uv},
                 "resolution": {"width": 64, "height": 64}, "textures": textures, "elements": cubes,
                 "outliner": [entry["uuid"] for entry in cubes]}
        path = directory / f"{name}.bbmodel"
        path.write_text(json.dumps(model, indent=2), encoding="utf-8")
        return path

    net = cube("Net", [-8, 2, 0], [-4, 8, 3], uv_offset=[5, 7], faces=faces())
    mirror = cube("Mirror", [-2, 2, 0], [2, 8, 3], box_uv=True, mirror_uv=True,
                  uv_offset=[5, 7], faces=faces())
    reversed_span = cube("Reversed", [10, 2, 0], [5.5, 7.75, 3.125],
                         uv_offset=[15.75, 15.375], rotation=[25, 0, 0],
                         inflate=0.25, stretch=[2, 0.5, 1.5], faces={side: {"texture": 0} for side in SIDES})
    explicit = cube("Per face", [12, 2, 0], [16, 8, 3], box_uv=False, faces=faces())
    primary = write("boxes", [net, mirror, reversed_span, explicit], textures)

    default = cube("Default slot", [-4, 2, 0], [0, 8, 3])
    del default["faces"]
    mix = cube("Unassigned faces", [2, 2, 0], [6, 8, 3], uv_offset=[3, 5], faces={
        "east": {"texture": None, "uv": [44, 38, 47, 41]},
        "west": {"texture": False},
        "up": {},
        "down": {"texture": "1"},
        "south": {"texture": key("blue.png")},
        "north": {"texture": None},
    })
    collapsed = cube("Collapsed net", [8, 2, 0], [8.25, 7.99999995, 0.5], uv_offset=[5.5, 7],
                     faces={side: {"texture": 0} for side in SIDES})
    defaults = write("box-defaults", [default, mix, collapsed], textures)
    layers = [{**texture, "render_mode": "layered", "visible": True} for texture in textures]
    layered = write("box-default-layered", [default], layers)
    empty = write("box-without-textures", [default], [])
    return primary, defaults, layered, empty


class BoxUVTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.primary, self.defaults, self.layered, self.empty = write_box_uv_references(directory.name)

    def test_reopened_expanded_faces_slots_and_density(self):
        report = inspect_model(self.primary)
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["scope"]["measured_faces"], 24)
        # The oriented rectangles and slots were read after reopening. Density
        # uses world-space edges and renderer UVs with its preview inset undone.
        expected = {
            "Net": (
                ((5, 10, 8, 16), 0, 90, (0.5, 2)),
                ((12, 10, 15, 16), 1, 270, (1, 4)),
                ((12, 10, 8, 7), 1, 180, (2, 2)),
                ((16, 7, 12, 10), 0, 0, (1, 1)),
                ((15, 10, 19, 16), 0, 0, (1, 1)),
                ((8, 10, 12, 16), 1, 90, (4 / 3, 3)),
            ),
            "Mirror": (
                ((15, 10, 12, 16), 0, 90, (0.5, 2)),
                ((8, 10, 5, 16), 1, 270, (1, 4)),
                ((8, 10, 12, 7), 1, 180, (2, 2)),
                ((12, 7, 16, 10), 0, 0, (1, 1)),
                ((19, 10, 15, 16), 0, 0, (1, 1)),
                ((12, 10, 8, 16), 1, 90, (4 / 3, 3)),
            ),
            "Reversed": (
                ((15.75, 18.375, 18.75, 23.375), 0, 0, (16 / 29, 1.6)),
                ((13.75, 18.375, 16.75, 23.375), 0, 0, (16 / 29, 1.6)),
                ((13.75, 18.375, 18.75, 15.375), 0, 0, (0.625, 16 / 29)),
                ((8.75, 15.375, 13.75, 18.375), 0, 0, (0.625, 16 / 29)),
                ((16.75, 18.375, 11.75, 23.375), 0, 0, (0.625, 1.6)),
                ((18.75, 18.375, 13.75, 23.375), 0, 0, (0.625, 1.6)),
            ),
            "Per face": (
                ((44, 38, 47, 41), 0, 90, (0.5, 1)),
                ((44, 38, 47, 41), 1, 270, (1, 2)),
                ((44, 38, 47, 41), 1, 180, (1.5, 2)),
                ((44, 38, 47, 41), 0, 0, (0.75, 1)),
                ((44, 38, 47, 41), 0, 0, (0.75, 0.5)),
                ((44, 38, 47, 41), 1, 90, (1, 1.5)),
            ),
        }
        measured = {(face["element"]["name"], face["side"]): face for face in report["density"]["faces"]}
        for name, outcomes in expected.items():
            for side, (uv, slot, rotation, density) in zip(SIDES, outcomes):
                with self.subTest(cube=name, side=side):
                    face = measured[name, side]
                    self.assertEqual((face["uv"], face["texture_slot"], face["rotation"]), (uv, slot, rotation))
                    for measured_density, expected_density in zip(face["texels_per_model_unit_uv"], density):
                        self.assertAlmostEqual(measured_density, expected_density)
        self.assertEqual(measured["Reversed", "east"]["local_side"], "west")
        self.assertEqual(measured["Reversed", "west"]["local_side"], "east")
        self.assertEqual(report["density"]["textures_by_slot"][1]["png_size"], (192, 128))
        self.assertEqual(report["density"]["textures_by_slot"][1]["uv_size"], (96, 64))

    def test_default_unassigned_and_collapsed(self):
        report = inspect_model(self.defaults, target=1, exceptions=["Unassigned faces/down"])
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["density"]["skipped_faces"], {"unmapped": 4})
        measured = {(face["element"]["name"], face["side"]): face for face in report["density"]["faces"]}
        self.assertEqual({side: measured["Default slot", side]["texture_slot"] for side in SIDES},
                         dict.fromkeys(SIDES, 0))
        self.assertEqual(measured["Default slot", "east"]["uv"], (0, 3, 3, 9))
        self.assertEqual({key[1] for key in measured if key[0] == "Unassigned faces"}, {"south", "down"})
        down = measured["Unassigned faces", "down"]
        self.assertEqual((down["uv"], down["texture_slot"], down["texels_per_model_unit_uv"]),
                         ((14, 5, 10, 8), 1, (2, 2)))
        self.assertTrue(down["target_exception"])
        self.assertEqual(measured["Unassigned faces", "south"]["texture_slot"], 0)
        self.assertEqual(report["density"]["collapsed_uv_faces"], 6)
        # The height just under six rounds to six in Box UV, and the preview's
        # inset does not create authored width where the expanded U span is zero.
        collapsed = measured["Collapsed net", "east"]
        self.assertEqual(collapsed["uv"], (5.5, 7, 5.5, 13))
        self.assertAlmostEqual(collapsed["model_units_for_uv"][1], 5.99999995)
        self.assertEqual(collapsed["texels_per_model_unit_uv"][0], 0)

    def test_default_slot_with_layers_or_without_textures(self):
        report = inspect_model(self.layered)
        self.assertEqual(report["issues"], [])
        self.assertEqual(len(report["density"]["faces"]), 6)
        self.assertTrue(all(face["texture_slot"] == 1 for face in report["density"]["faces"]))
        self.assertEqual(report["density"]["faces"][0]["texels_per_model_unit_uv"], (2, 2))
        report = inspect_model(self.empty)
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["density"]["skipped_faces"], {"unmapped": 6})
        self.assertEqual(report["density"]["faces"], [])

    def test_partial_face_records_report_a_box_issue(self):
        model = json.loads(self.primary.read_text(encoding="utf-8"))
        del model["elements"][0]["faces"]["north"]
        self.primary.write_text(json.dumps(model), encoding="utf-8")
        report = inspect_model(self.primary)
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(report["issues"], [{"area": "density", "location": "Net",
                                             "message": "Expected all six face records when a Box UV cube saves face metadata"}])
        self.assertEqual(report["scope"]["measured_faces"], 18)


if __name__ == "__main__":
    unittest.main()
