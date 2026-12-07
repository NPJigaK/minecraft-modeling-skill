import base64
import json
import math
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_model.py"
sys.path.insert(0, str(SCRIPT.parent))
from check_model import inspect_model


def png(width, height, scanlines=None):
    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

    if scanlines is None:
        scanlines = (b"\x00" + b"\x06\x09\x0f\xff" * width) * height
    raw = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", raw) + chunk(b"IDAT", zlib.compress(scanlines)) + chunk(b"IEND", b"")


def element(name, start, stop, **properties):
    return {"uuid": name, "name": name, "type": "cube", "from": start, "to": stop, "faces": {}, **properties}


def centered_cube(name, center, half_sizes, **properties):
    start = [value - size for value, size in zip(center, half_sizes)]
    stop = [value + size for value, size in zip(center, half_sizes)]
    return element(name, start, stop, origin=center, **properties)


class ModelCheckTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.model_path = self.directory / "model.bbmodel"

    def write_model(self, elements, **settings):
        model = {"meta": {"format_version": "5.0", "model_format": "free"}, "elements": elements,
                 "outliner": [entry["uuid"] for entry in elements], **settings}
        self.model_path.write_text(json.dumps(model), encoding="utf-8")

    def test_rotated_cuboids_with_overlapping_world_aabbs_can_be_separate(self):
        angle = [0, 0, 45]
        offset = math.sqrt(0.5)
        first = centered_cube("first beam", [0, 0, 0], [2, 0.125, 0.25], rotation=angle)
        second = centered_cube("second beam", [-offset, offset, 0], [2, 0.125, 0.25], rotation=angle)
        self.write_model([first, second])
        report = inspect_model(self.model_path, pairs=[("first beam", "second beam")])
        self.assertEqual(report["status"], "complete")
        self.assertEqual(len(report["geometry"]["components"]), 2)
        pair = report["geometry"]["requested_pairs"][0]
        self.assertEqual(pair["relation"], "separated")
        self.assertAlmostEqual(pair["axis_gap_model_units"], 0.75)

    def test_parent_pivots_and_rotated_contacts(self):
        # Both parent rotations apply, keeping the coplanar faces in contact.
        first = element("support", [0, 0, 0], [2, 2, 2])
        second = centered_cube("mounted", [1, 1, 2.5], [0.5, 0.5, 0.5], rotation=[0, 0, 45])
        groups = [{"uuid": "outer", "origin": [6, 1, 2], "rotation": [0, 30, 20]},
                  {"uuid": "inner", "origin": [3, 4, 5], "rotation": [45, 35, 0]}]
        outliner = [{"uuid": "outer", "children": [{"uuid": "inner", "children": ["support", "mounted"]}]}]
        self.write_model([first, second], groups=groups, outliner=outliner)
        report = inspect_model(self.model_path, pairs=[("support", "outer/inner/mounted")])
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["geometry"]["requested_pairs"][0]["relation"], "surface_contact")
        self.assertEqual(len(report["geometry"]["components"]), 1)

    def test_group_transform_moves_cuboid_into_contact_with_root(self):
        first = element("support", [3, 0, 0], [4, 1, 1])
        second = element("mounted", [2, -3, 0], [3, -2, 1])
        groups = [{"uuid": "bracket", "origin": [1, 0, 0], "rotation": [0, 0, 90]}]
        outliner = ["support", {"uuid": "bracket", "children": ["mounted"]}]
        self.write_model([first, second], groups=groups, outliner=outliner)
        report = inspect_model(self.model_path)
        self.assertEqual(report["status"], "complete")
        self.assertEqual(len(report["geometry"]["components"]), 1)

    def test_rotated_edge_and_vertex_contact_do_not_join_components(self):
        first = element("floor", [-3, 0, -3], [3, 1, 3])
        radius_at_edge = math.sqrt(0.5)
        second = centered_cube("edge", [-1, 1 + radius_at_edge, 0], [0.5] * 3, rotation=[0, 0, 45])
        radius_at_point = (math.sqrt(0.5) + 1) / 2
        third = centered_cube("point", [1, 1 + radius_at_point, 0], [0.5] * 3, rotation=[45, 0, 45])
        self.write_model([first, second, third])
        report = inspect_model(self.model_path, pairs=[("floor", "edge"), ("floor", "point")])
        self.assertEqual(report["status"], "complete")
        self.assertEqual(len(report["geometry"]["components"]), 3)
        self.assertEqual([pair["relation"] for pair in report["geometry"]["requested_pairs"]], ["edge_contact", "point_contact"])

    def test_non_square_png_with_flipped_quarter_turn_and_scaled_cuboid(self):
        # Logical 16*16 UV coordinates map to 64*32 pixels. U runs along Y
        # and V along X once the saved face rotates by 90 degrees.
        face = {"texture": 0, "uv": [8, 5, 4, 1], "rotation": 90}
        cube = element("housing", [0, 0, 0], [5, 3, 2], stretch=[2, 1, 1], inflate=0.5,
                       rotation=[0, 0, 45], rescale=True, faces={"north": face})
        (self.directory / "paint.png").write_bytes(png(64, 32))
        textures = [{"relative_path": "paint.png", "width": 1, "height": 1, "uv_width": 16, "uv_height": 16}]
        self.write_model([cube], textures=textures, resolution={"width": 32, "height": 32})
        report = inspect_model(self.model_path, target=1, exceptions=["housing/north"])
        self.assertEqual(report["status"], "complete")
        measured = report["density"]["faces"][0]
        self.assertEqual(measured["model_axes_for_uv"], ("Y", "X"))
        self.assertEqual(measured["texel_span_uv"], (16, 8))
        self.assertAlmostEqual(measured["texels_per_model_unit_uv"][0], 4 / math.sqrt(2))
        self.assertAlmostEqual(measured["texels_per_model_unit_uv"][1], 2 / (3 * math.sqrt(2)))
        self.assertEqual(measured["target_comparison_uv"], ("dense", "sparse"))
        self.assertEqual(report["density"]["exceptions_outside_target"], 1)

    def test_flipbook_density_uses_frame_height_and_skips_zero_area_faces(self):
        source = "data:image/png;base64," + base64.b64encode(png(32, 64)).decode("ascii")
        face = {"texture": "paint slot", "uv": [0, 0, 2, 2]}
        plane = element("plane", [0, 0, 0], [2, 2, 0], faces={"north": face, "east": face})
        self.write_model([plane], textures=[{"uuid": "paint slot", "source": source}], resolution={"width": 16, "height": 16})
        report = inspect_model(self.model_path)
        self.assertEqual(report["status"], "complete")
        texture = report["density"]["textures_by_slot"][0]
        self.assertEqual(texture["frame_count"], 2)
        self.assertEqual(texture["frame_height"], 32)
        self.assertEqual(report["density"]["skipped_faces"], {"zero_area": 1})
        self.assertEqual(report["density"]["faces"][0]["texels_per_model_unit_uv"], (2, 2))

    def test_malformed_png_and_unresolved_hierarchy_report_incomplete(self):
        face = {"texture": 0, "uv": [0, 0, 1, 1]}
        cube = element("cuboid", [0, 0, 0], [1, 1, 1], faces={"north": face})
        (self.directory / "paint.png").write_bytes(png(16, 16, b"wrong scanlines"))
        self.write_model([cube], textures=[{"relative_path": "paint.png"}])
        command = [sys.executable, str(SCRIPT), str(self.model_path), "--json"]
        cli = subprocess.run(command, cwd=self.directory.parent, capture_output=True, text=True, check=False)
        self.assertEqual(cli.returncode, 2)
        report = json.loads(cli.stdout)
        self.assertEqual(report["status"], "incomplete")
        self.assertIn("scanline length", report["issues"][0]["message"])

        self.write_model([cube], outliner=[{"uuid": "missing group", "children": ["cuboid"]}])
        report = inspect_model(self.model_path)
        self.assertEqual(report["status"], "incomplete")
        self.assertIn("Unresolved outliner group", report["issues"][0]["message"])

    def test_blocked_link_falls_back_to_embedded_png(self):
        face = {"texture": 0, "uv": [0, 0, 1, 1]}
        cube = element("cuboid", [0, 0, 0], [1, 1, 1], faces={"north": face})
        source = "data:image/png;base64," + base64.b64encode(png(16, 16)).decode("ascii")
        textures = [{"relative_path": "blocked.png", "source": source}]
        self.write_model([cube], textures=textures)
        with patch("check_model.Path.read_bytes", side_effect=PermissionError("Access denied")):
            report = inspect_model(self.model_path)
        self.assertEqual(report["status"], "complete")
        texture = report["density"]["textures_by_slot"][0]
        self.assertTrue(texture["embedded_png"])
        self.assertEqual(texture["unavailable_links"], [{"path": "blocked.png", "error": "Access denied"}])

        del textures[0]["source"]
        self.write_model([cube], textures=textures)
        with patch("check_model.Path.read_bytes", side_effect=PermissionError("Access denied")):
            report = inspect_model(self.model_path)
        self.assertEqual(report["status"], "incomplete")
        self.assertIn("blocked.png: Access denied", report["issues"][0]["message"])


if __name__ == "__main__":
    unittest.main()
