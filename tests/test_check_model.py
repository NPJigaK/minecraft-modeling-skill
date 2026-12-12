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

    def run_cli(self, *options, isolated=False):
        flags = ["-I", "-B"] if isolated else ["-B"]
        command = [sys.executable, *flags, str(SCRIPT), str(self.model_path), *options]
        return subprocess.run(command, cwd=self.directory.parent, capture_output=True, text=True, check=False)

    def test_density_options_rejected_by_api_and_cli_before_model_access(self):
        for field, flag, values in [
            ("target", "--target", [0, -1, math.nan, math.inf, -math.inf]),
            ("tolerance", "--relative-tolerance", [-0.01, 1, 2, math.nan, math.inf, -math.inf]),
            ("exceptions", "--allow-density", [["unit"]]),
        ]:
            for value in values:
                with self.subTest(field=field, value=value):
                    with self.assertRaises(ValueError) as raised:
                        inspect_model(self.model_path, **{field: value})
                    cli_value = value[0] if field == "exceptions" else value
                    result = self.run_cli("--json", f"{flag}={cli_value}")
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(str(raised.exception), result.stderr)
        for value in (True, "1", 10**400):
            with self.assertRaisesRegex(ValueError, "--target"):
                inspect_model(self.model_path, target=value)
        self.assertEqual(self.run_cli("--delivery", "--target=0", "--json").stdout, "")

    def test_python_selector_options_are_checked_before_model_access(self):
        for value in (None, False, "part", [("part",)], [([], "north")]):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    inspect_model(self.model_path, target=1, exceptions=value)
                with self.assertRaises(ValueError):
                    inspect_model(self.model_path, pairs=value)

    def test_cli_loads_bundled_png_reader_with_safe_path(self):
        self.write_model([element("unit", [0] * 3, [1] * 3, faces={"up": {"texture": 0, "uv": [0, 0, 1, 1]}})],
                         textures=[{"relative_path": "paint.png"}])
        (self.directory / "paint.png").write_bytes(png(16, 16))
        result = self.run_cli("--json", isolated=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["scope"]["measured_faces"], 1)

    def test_file_version_syntax(self):
        cube = element("unit", [0] * 3, [1] * 3)
        for version in ("5.0", "5.10", "5.2.4"):
            with self.subTest(version=version):
                self.write_model([cube], meta={"format_version": version, "model_format": "free"})
                report = inspect_model(self.model_path)
                self.assertEqual(report["status"], "complete", report["issues"])
                self.assertEqual((report["format_version"], report["model_format"]), (version, "free"))
        for version in (None, 5, "5", "05.0", "5.", "5.foo", "5.０", "5.-1", "5.1.", "5.1.2.3", "5.0\n"):
            with self.subTest(version=version):
                self.write_model([cube], meta={"format_version": version, "model_format": "free"})
                report = inspect_model(self.model_path)
                self.assertEqual(report["status"], "incomplete")
                self.assertIsNone(report["geometry"])
                self.assertIsNone(report["density"])
                error, = report["issues"]
                self.assertEqual(error["location"], "meta.format_version")
                self.assertIn("Malformed file version", error["message"])
                self.assertIn("Reopen", error["message"])

    def test_file_version_and_project_format_have_independent_diagnostics(self):
        for version, kind in (("6.0", "free"), ("5.0", "java_block"), ("4.10", "java_block")):
            with self.subTest(version=version, kind=kind):
                self.write_model([], meta={"format_version": version, "model_format": kind}, outliner=None)
                result = self.run_cli("--json")
                self.assertEqual(result.returncode, 2)
                report = json.loads(result.stdout)
                errors = {entry["location"]: entry["message"] for entry in report["issues"]}
                self.assertEqual(len(errors), int(kind != "free") + int(version != "5.0"))
                if version != "5.0":
                    self.assertIn(f"Unsupported file version '{version}'", errors["meta.format_version"])
                    self.assertIn("5.x", errors["meta.format_version"])
                if kind != "free":
                    self.assertIn("Unsupported project format 'java_block'", errors["meta.model_format"])
                    self.assertIn("Generic Model", errors["meta.model_format"])

    def test_incomplete_report_and_delivery_errors_keep_the_report_version(self):
        self.write_model([], outliner=None)
        cli = self.run_cli("--json")
        self.assertEqual(cli.returncode, 2)
        report = json.loads(cli.stdout)
        self.assertEqual(report, inspect_model(str(self.model_path)))
        self.assertEqual(report["report_version"], 1)
        self.assertEqual(report["status"], "incomplete")
        self.assertIsNone(report["geometry"])
        self.assertIsNone(report["density"])
        self.assertEqual(report["issues"], [{"area": "model", "location": "project",
                                            "message": "Missing or invalid outliner"}])
        self.model_path = self.directory / "missing.bbmodel"
        result = self.run_cli("--delivery", "--json")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["report_version"], 1)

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

    def assert_contact_in_both_orders(self, first, second, rotation, expected):
        children = [first["uuid"], second["uuid"]]
        for order in (children, children[::-1]):
            with self.subTest(order=order, expected=expected):
                self.write_model([first, second], groups=[{"uuid": "parent", "rotation": rotation}],
                                 outliner=[{"uuid": "parent", "children": order}])
                report = inspect_model(self.model_path, pairs=[children, children[::-1]])
                self.assertEqual(report["status"], "complete")
                geometry = report["geometry"]
                self.assertEqual([pair["relation"] for pair in geometry["requested_pairs"]], [expected] * 2)
                self.assertEqual(len(geometry["components"]), 1 if expected == "surface_contact" else 2)
                if expected != "surface_contact":
                    self.assertEqual(geometry["edge_or_point_contacts"][0]["relation"], expected)
                    for component in geometry["components"]:
                        self.assertEqual(component["nearest_witness"]["relation"], expected)

    def test_shallow_contacts_on_rotated_support(self):
        base = element("base", [-3, 0, -3], [3, 1, 3])
        for x, z, expected in [(0, 0.1, "edge_contact"), (0, 0.001, "edge_contact"), (0.1, 0.2, "point_contact")]:
            rx, rz = math.radians(x), math.radians(z)
            height = 1 + (math.sin(rz) + math.cos(rz) * (math.cos(rx) + math.sin(rx))) / 2
            child = centered_cube("child", [0, height, 0], [0.5] * 3, rotation=[x, 0, z])
            self.assert_contact_in_both_orders(base, child, [0, 0, 10], expected)
        sliver = centered_cube("child", [3.5 - 1e-10, 1.5, 0], [0.5] * 3)
        self.assert_contact_in_both_orders(base, sliver, [0, 0, 10], "surface_contact")
        tilt = math.radians(1e-6)
        x = 3 + 0.5 * (math.cos(tilt) + math.sin(tilt))
        corner = centered_cube("child", [x, 1.5, 0], [0.5] * 3, rotation=[0, 1e-6, 0])
        self.assert_contact_in_both_orders(base, corner, [0, 0, 10], "point_contact")
        tilt = math.radians(0.001)
        x = 3 - 1e-10 + 0.5 * (math.cos(tilt) + math.sin(tilt))
        triangle = centered_cube("child", [x, 1.5, 0], [0.5] * 3, rotation=[0, 0.001, 0])
        self.assert_contact_in_both_orders(base, triangle, [-118.76429451418326, -55.60864110148712, 63.26987967815529],
                                           "surface_contact")

    def test_nearly_parallel_edges_touch_at_one_point(self):
        lower = centered_cube("lower", [0, 0, 0], [0.5] * 3, rotation=[45, 0, 0])
        for tilt, expected in [(0, "edge_contact"), (0.001, "point_contact")]:
            upper = centered_cube("upper", [0, math.sqrt(2), 0], [0.5] * 3, rotation=[45, tilt, 0])
            self.assert_contact_in_both_orders(lower, upper, [13, 23, 37], expected)

    def test_reversed_bounds_keep_saved_faces_and_use_physical_lengths(self):
        (self.directory / "paint.png").write_bytes(png(16, 16))
        opposite = {"west": "east", "east": "west", "up": "down", "down": "up", "north": "south", "south": "north"}
        mappings = {side: {"texture": 0, "uv": [9, 1, 3, 4]} for side in opposite}
        mappings["north"]["rotation"] = 90
        # Measured in Blockbench 5.2.4 at local center (3, 8, -4).
        for inflate, (x, y, z) in ((0.5, (4.5, 2.5, 14)), (-0.5, (7.5, 3.5, 18))):
            with self.subTest(inflate=inflate):
                cube = element("body", [5, 11, 0], [1, 5, -8], stretch=[1.5, 0.5, 2], inflate=inflate,
                               faces=mappings)
                mount = centered_cube("mount", [3 + x / 2 + 0.5, 8, -4], [0.5] * 3)
                group = {"uuid": "joint", "origin": [1, 2, 3], "rotation": [27, -9, 61]}
                self.write_model([cube, mount], textures=[{"relative_path": "paint.png"}], groups=[group],
                                 outliner=[{"uuid": "joint", "children": ["body", "mount"]}])
                report = inspect_model(self.model_path, pairs=[("body", "mount")], target=1, exceptions=["body/north"])
                self.assertEqual(report["status"], "complete", report["issues"])
                self.assertEqual(report["geometry"]["requested_pairs"][0]["relation"], "surface_contact")
                faces = {f["side"]: f for f in report["density"]["faces"]}
                self.assertEqual({s: f["local_side"] for s, f in faces.items()}, opposite)
                self.assertEqual(faces["east"]["model_units_for_uv"], (z, y))
                self.assertEqual(faces["up"]["model_units_for_uv"], (x, z))
                self.assertEqual(faces["north"]["uv"], (9, 1, 3, 4))
                self.assertEqual(faces["north"]["texels_per_model_unit_uv"], (6 / y, 3 / x))
                self.assertTrue(faces["north"]["target_exception"])
                self.assertFalse(faces["south"]["target_exception"])

    def test_reversed_bounds_keep_stretch_and_inflation_guards(self):
        for end, options, message in ((-2, {"stretch": [-1, 1, 1]}, "Nonpositive"),
                                      (-2, {"stretch": [0, 1, 1]}, "Nonpositive"),
                                      (-2, {"inflate": 2}, "Inflate inverts"),
                                      (2, {"inflate": -2}, "Inflate inverts")):
            with self.subTest(end=end, options=options):
                self.write_model([element("test", [0, 0, 0], [end, 8, 8], **options)])
                report = inspect_model(self.model_path)
                self.assertEqual(report["status"], "incomplete")
                self.assertIn(message, report["issues"][0]["message"])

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

    def test_translated_uv_density_at_and_beyond_limits(self):
        (self.directory / "paint.png").write_bytes(png(16, 16))
        for uv, expected in [
            ([0, 0, 1.2, 0.8], ("in_range", "in_range")),
            ([2, 2, 3.2, 2.8], ("in_range", "in_range")),
            ([3.2, 2.8, 2, 2], ("in_range", "in_range")),
            ([2, 2, 3.20000001, 2.79999999], ("dense", "sparse")),
            ([2, 2, 2.79999999, 3.20000001], ("sparse", "dense")),
        ]:
            with self.subTest(uv=uv):
                cube = element("unit", [0] * 3, [1] * 3, faces={"north": {"texture": 0, "uv": uv}})
                self.write_model([cube], textures=[{"relative_path": "paint.png"}])
                density = inspect_model(self.model_path, target=1, tolerance=0.2)["density"]
                self.assertEqual(density["faces"][0]["target_comparison_uv"], expected)
                self.assertEqual(density["faces_outside_target"], int("dense" in expected))

    def test_small_uv_span_near_edge_of_large_atlas(self):
        (self.directory / "paint.png").write_bytes(png(512, 16))
        for start, end, expected in [(0, 0.008, "in_range"), (510, 510.008, "in_range"),
                                     (510, 510.00799999, "sparse"), (510, 510.01200001, "dense")]:
            face = {"texture": 0, "uv": [start, 0, end, 1]}
            cube = element("narrow", [0] * 3, [0.01, 1, 1], faces={"north": face})
            self.write_model([cube], textures=[{"relative_path": "paint.png", "uv_width": 512, "uv_height": 16}])
            density = inspect_model(self.model_path, target=1)["density"]
            self.assertEqual(density["faces"][0]["target_comparison_uv"], (expected, "in_range"))

    def test_summary_shows_axis_and_signed_delta_for_small_target_misses(self):
        (self.directory / "paint.png").write_bytes(png(16, 16))
        face = {"texture": 0, "uv": [0, 0, 1 + 2**-42, 1 - 2**-42]}
        cube = element("unit", [0] * 3, [1] * 3, faces={"north": face})
        self.write_model([cube], textures=[{"relative_path": "paint.png"}])
        result = self.run_cli("--target", "1", "--relative-tolerance", "0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"U={1 + 2**-42} (dense, delta +2.27374e-13)", result.stdout)
        self.assertIn(f"V={1 - 2**-42} (sparse, delta -2.27374e-13)", result.stdout)

    def test_default_ranking_filters_roundoff_but_keeps_unequal_and_collapsed_faces(self):
        (self.directory / "paint.png").write_bytes(png(16, 16))
        faces = {side: {"texture": 0, "uv": uv} for side, uv in [
            ("north", [0, 0, 1, 1 + 2**-42]),
            ("south", [10, 0, 10.00001, 0.00001]),
            ("east", [0, 0, 1, 1.001]),
            ("west", [0, 0, 0, 1]),
        ]}
        self.write_model([element("unit", [0] * 3, [1] * 3, faces=faces)],
                         textures=[{"relative_path": "paint.png"}])
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("unit/north", result.stdout)
        self.assertNotIn("unit/south", result.stdout)
        self.assertIn("unit/east", result.stdout)
        self.assertIn("unit/west", result.stdout)
        self.assertEqual(len(inspect_model(self.model_path)["density"]["faces"]), 4)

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
        cli = self.run_cli("--json")
        self.assertEqual(cli.returncode, 2)
        report = json.loads(cli.stdout)
        self.assertEqual(report["status"], "incomplete")
        self.assertIn("scanline length", report["issues"][0]["message"])

        self.write_model([cube], outliner=[{"uuid": "missing group", "children": ["cuboid"]}])
        report = inspect_model(self.model_path)
        self.assertEqual(report["status"], "incomplete")
        self.assertIn("Unresolved outliner group", report["issues"][0]["message"])

    def test_cli_rejects_nonfinite_numbers_as_strict_json(self):
        def reject_constant(value):
            self.fail(f"Non-standard JSON number: {value}")

        for field, model in [
            ("meta.format_version", {"meta": {"format_version": "overflow", "model_format": "free"}}),
            ("textures[0].name", {"textures": [{"name": "overflow"}]}),
            ("elements[0].from[0]", {"elements": [element("bad", ["overflow", 0, 0], [1] * 3)]}),
        ]:
            with self.subTest(field=field):
                self.write_model([element("cube", [0] * 3, [1] * 3)])
                data = json.loads(self.model_path.read_text(encoding="utf-8"))
                data.update(model)
                self.model_path.write_text(json.dumps(data).replace('"overflow"', "1e309"), encoding="utf-8")
                cli = self.run_cli("--json")
                self.assertEqual(cli.returncode, 2, cli.stderr)
                self.assertEqual(cli.stderr, "")
                report = json.loads(cli.stdout, parse_constant=reject_constant)
                self.assertEqual(report["status"], "incomplete")
                self.assertIn(field, report["issues"][0]["message"])

    def test_large_finite_densities_keep_a_finite_median(self):
        (self.directory / "paint.png").write_bytes(png(16, 16))
        face = {"texture": 0, "uv": [0, 0, 1, 1]}
        cube = element("tiny", [0] * 3, [1e-308, 1, 1], faces={"north": face, "south": face})
        self.write_model([cube], textures=[{"relative_path": "paint.png"}])
        cli = self.run_cli("--json")
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertEqual(json.loads(cli.stdout)["density"]["summary_uv"][0]["median"], 1e308)

    def test_cli_reports_scope_even_with_no_measured_faces(self):
        cube = element("cube", [0] * 3, [1] * 3)
        hidden = dict(cube, uuid="hidden", visibility=False)
        for unsupported in ([], [{"type": "mesh", "uuid": "mesh"}]):
            with self.subTest(unsupported=unsupported):
                if unsupported:
                    cube["faces"] = {"north": {"texture": None}, "south": {"texture": False}}
                self.write_model([cube, hidden, *unsupported], animations=[{"name": "Open"}])
                result = self.run_cli("--json")
                summary = self.run_cli()
                self.assertEqual(result.returncode, 2 if unsupported else 0)
                self.assertEqual(summary.returncode, result.returncode)
                scope = json.loads(result.stdout)["scope"]
                if unsupported:
                    coverage = scope.pop("mesh_coverage")
                    self.assertEqual((coverage["elements"], coverage["geometry_valid"]), (1, 0))
                    self.assertEqual((coverage["contact_triangles"], coverage["density_triangles"]), (0, 0))
                self.assertEqual(scope, {"pose": "static_saved_pose", "clips_evaluated": False, "saved_clips": 1,
                                         "measured_faces": 0, "unassigned_faces": len(cube["faces"]),
                                         "hidden_parts": 1, "unsupported_elements": len(unsupported),
                                         "element_counts": {"total": 2 + len(unsupported), "measured": 1, "hidden": 1,
                                                            "unsupported_element": len(unsupported), "group_transform": 0,
                                                            "unresolved_placement": 0}, "failed_groups": []})
                for text in ("static saved pose", "clips not evaluated (1)", "0 measured mapped faces",
                             f"{len(cube['faces'])} unassigned faces", "1 hidden parts",
                             f"{len(unsupported)} unsupported elements"):
                    self.assertIn(text, summary.stdout)

    def test_pair_errors_distinguish_exclusions_and_count_each_element_once(self):
        names = ["ok", "direct", "nested", "hidden", "invisible", "lost"]
        parts = [element(name, [0] * 3, [1] * 3, uuid=f"id-{name}", visibility=name != "hidden")
                 for name in names]
        groups = [{"uuid": "broken", "name": "Scaled", "scale": [1, 2, 1]},
                  {"uuid": "inner", "name": "Arm"}, {"uuid": "off", "visibility": False}]
        outliner = ["id-ok", "mesh", {"uuid": "broken", "children": [
            "id-direct", {"uuid": "inner", "children": ["id-nested", "id-hidden"]},
            {"uuid": "off", "children": ["id-invisible"]},
        ]}]
        self.write_model([*parts, {"uuid": "mesh", "type": "mesh"}], groups=groups, outliner=outliner)
        report = inspect_model(self.model_path, pairs=[
            ("typo", "hidden"), ("id-hidden", "Scaled/Arm/hidden"), ("invisible", "lost"),
            ("ok", "Scaled/Arm/nested"), ("mesh", "id-direct"),
        ])
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(report["geometry"]["requested_pairs"], [])
        scope = report["scope"]
        self.assertEqual(scope["element_counts"], {
            "total": 7, "measured": 1, "hidden": 2, "unsupported_element": 1,
            "group_transform": 2, "unresolved_placement": 1,
        })
        self.assertEqual(scope["unsupported_elements"], 4)
        self.assertEqual(scope["failed_groups"], [{"uuid": "broken", "path": "Scaled",
                                                   "message": "Scaled groups are unsupported", "skipped_elements": 2}])
        errors = [item["message"] for item in report["issues"] if item["location"] == "--pair"]
        self.assertEqual(len(errors), 9)
        self.assertIn("Unknown element 'typo'", errors[0])
        for message in errors[1:5]:
            self.assertIn("excluded (hidden)", message)
        self.assertIn("unresolved_placement", errors[5])
        self.assertIn("parent group Scaled (broken)", errors[6])
        self.assertIn("Expected a nonempty mesh vertex map", errors[7])
        self.assertIn("parent group Scaled (broken)", errors[8])

    def test_failed_groups_count_visible_descendants_separately(self):
        groups = [{"uuid": "overflow", "origin": [1e308, 0, 0], "rotation": [0, 180, 0]},
                  {"uuid": "scaled", "scale": [1, 1, 2]}]
        parts = [element(name, [0] * 3, [1] * 3) for name in ("a", "b", "c", "d")]
        self.write_model(parts, groups=groups, outliner=[
            {"uuid": "overflow", "children": ["a"]}, {"uuid": "scaled", "children": ["b", "c"]}, "d"])
        report = inspect_model(self.model_path)
        failures = report["scope"]["failed_groups"]
        self.assertEqual([(row["uuid"], row["skipped_elements"]) for row in failures],
                         [("overflow", 1), ("scaled", 2)])
        self.assertEqual(report["geometry"]["cuboids"], 1)
        self.assertEqual(report["scope"]["element_counts"]["group_transform"], 3)

    def test_pair_diagnostic_survives_truncated_summary(self):
        parts = [{"uuid": f"mesh{i}", "type": "mesh"} for i in range(12)]
        self.write_model([*parts, element("visible", [0] * 3, [1] * 3)])
        result = self.run_cli("--pair", "mesh11", "visible")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--pair: Element 'mesh11' (mesh11) excluded (unsupported_element)", result.stdout)
        self.assertIn("additional issues", result.stdout)

    def test_pair_collision_with_a_hidden_name_does_not_silently_select_a_uuid(self):
        box = element("first", [0] * 3, [1] * 3, uuid="id")
        other = dict(box, name="first", uuid="second", visibility=False)
        conflict = dict(other, name="id", uuid="third")
        self.write_model([box, other, conflict])
        report = inspect_model(self.model_path, pairs=[("first", "id")])
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(len(report["issues"]), 2)
        for issue in report["issues"]:
            self.assertIn("rename the conflicting parts", issue["message"])

    def test_satchel_handle_and_density_in_the_saved_model_guide(self):
        self.model_path = SCRIPT.parents[1] / "assets/examples/field-satchel/satchel.bbmodel"
        options = ("--target", "1", "--pair", "Left handle foot", "Left handle upright")
        summary = self.run_cli(*options)
        self.assertEqual(summary.returncode, 0, summary.stderr)
        self.assertIn("surface contact", summary.stdout)

        cli = self.run_cli(*options, "--json")
        self.assertEqual(cli.returncode, 0, cli.stderr)
        report = json.loads(cli.stdout)
        self.assertEqual(report["report_version"], 1)
        self.assertEqual(report["format_version"], "5.0")
        self.assertEqual(report["status"], "complete")
        pair, = report["geometry"]["requested_pairs"]
        self.assertEqual(pair["relation"], "surface_contact")
        self.assertEqual(pair["axis_gap_model_units"], 0)
        self.assertEqual(len(report["geometry"]["components"]), 1)
        faces = report["density"]["faces"]
        self.assertEqual(len(faces), 126)
        self.assertTrue(all(face["texels_per_model_unit_uv"] == [1, 1] for face in faces))

    def test_satchel_density_exception_applies_to_just_one_face(self):
        self.model_path = SCRIPT.parents[1] / "assets/examples/field-satchel/satchel.bbmodel"
        cli = self.run_cli("--target", "2", "--allow-density", "Left handle foot/north", "--json")
        self.assertEqual(cli.returncode, 0, cli.stderr)
        density = json.loads(cli.stdout)["density"]
        self.assertEqual(density["faces_outside_target"], 125)
        self.assertEqual(density["exceptions_outside_target"], 1)
        annotated = [(face["element"]["path"], face["side"])
                     for face in density["faces"] if face["target_exception"]]
        self.assertEqual(annotated, [("Handle/Left handle foot", "north")])
        self.assertEqual(density["exceptions"], [{"selector": "Left handle foot/north",
                                                  "uuid": "a90dd617-b392-5472-99a2-afe3888c44c0",
                                                  "side": "north", "matched_faces": ["north"]}])

    def test_ambiguous_density_selectors_cannot_exempt_extra_faces(self):
        (self.directory / "paint.png").write_bytes(png(16, 16))
        face = {"texture": 0, "uv": [0, 0, 1, 1]}
        names = ["Bracket", "Bracket/north", "A/B", "A/B", "id0"]
        cubes = [element(name, [0] * 3, [1] * 3, uuid=f"id{i}", faces={"north": face, "east": face})
                 for i, name in enumerate(names)]
        self.write_model(cubes, textures=[{"relative_path": "paint.png"}])
        for selector in ["Bracket/north", "A/B", "A/B/north", "id0/north"]:
            with self.subTest(selector=selector):
                report = inspect_model(self.model_path, target=2, exceptions=[selector])
                self.assertEqual(report["status"], "incomplete")
                self.assertIn("Ambiguous density selector", report["issues"][0]["message"])
                self.assertEqual(report["density"]["faces_outside_target"], 10)
                self.assertEqual(report["density"]["exceptions"], [])

        result = self.run_cli("--json", "--target", "2", "--allow-density-face", "id0", "north",
                              "--allow-density-part", "id1", "--allow-density-face", "id2", "east")
        self.assertEqual(result.returncode, 0, result.stderr)
        density = json.loads(result.stdout)["density"]
        self.assertEqual(density["faces_outside_target"], 6)
        annotated = [(f["element"]["uuid"], f["side"]) for f in density["faces"] if f["target_exception"]]
        self.assertEqual(annotated, [("id0", "north"), ("id1", "north"), ("id1", "east"), ("id2", "east")])
        self.assertEqual(self.run_cli("--allow-density-face", "id0", "north").returncode, 2)

    def test_density_exception_records_overlaps_and_unmeasured_faces(self):
        (self.directory / "paint.png").write_bytes(png(16, 16))
        faces = {"north": {"texture": 0, "uv": [0, 0, 1, 1]}, "west": {"texture": None}}
        part = element("a/b", [0] * 3, [1] * 3, uuid="first", faces=faces)
        self.write_model([part], textures=[{"relative_path": "paint.png"}])
        selectors = ["a/b/north", ("first", None), ("first", "west"), ("absent", None)]
        report = inspect_model(self.model_path, target=2, exceptions=selectors)
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(report["density"]["exceptions_outside_target"], 1)
        entries = report["density"]["exceptions"]
        self.assertEqual([e["matched_faces"] for e in entries], [["north"], ["north"], []])
        self.assertIn("Unknown element UUID 'absent'", report["issues"][0]["message"])
        self.assertIn("No measured faces", report["issues"][1]["message"])
        self.assertIn("first, west", report["issues"][1]["message"])
        with self.assertRaisesRegex(ValueError, "face or None"):
            inspect_model(self.model_path, target=2, exceptions=[("first", "diagonal")])

    def test_linked_and_embedded_pixels_are_compared_once_per_measured_slot(self):
        from test_png_structure import INDEXED_PNG, RGBA_PNG

        face = {"texture": 0, "uv": [0, 0, 16, 16]}
        cube = element("body", [0] * 3, [1] * 3, faces={"north": face, "south": face})
        path = self.directory / "paint.png"
        base = png(1, 1)
        changed = png(1, 1, b"\0\xff\0\0\xff")
        self.assertEqual(len(base), len(changed))
        for linked, embedded, comparison, code in (
            (INDEXED_PNG, INDEXED_PNG, "identical", 0),
            (INDEXED_PNG, RGBA_PNG, "same_pixels", 0),
            (base, changed, "different_pixels", 2),
            (base, RGBA_PNG, "different_pixels", 2),
            (base, b"broken", "unverified", 2),
        ):
            with self.subTest(comparison=comparison):
                path.write_bytes(linked)
                source = "data:image/png;base64," + base64.b64encode(embedded).decode("ascii")
                self.write_model([cube], textures=[{"relative_path": "paint.png", "source": source}])
                result = self.run_cli("--json")
                self.assertEqual(result.returncode, code)
                report = json.loads(result.stdout)
                texture = report["density"]["textures_by_slot"]["0"]
                self.assertEqual(texture["measurement_source"], "linked")
                self.assertEqual(texture["source_comparison"]["status"], comparison)
                self.assertEqual(report["scope"]["measured_faces"], 2)
                self.assertEqual(report["density"]["faces"][0]["texel_span_uv"], [3 if linked is INDEXED_PNG else 1, 1])
                if code:
                    error, = report["issues"]
                    self.assertEqual(error["location"], "textures[0]")
                    self.assertIn("Measured linked PNG 'paint.png'", error["message"])
                elif comparison == "same_pixels":
                    self.assertIn("different PNG encodings with the same pixels", self.run_cli().stdout)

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
        self.assertEqual(texture["measurement_source"], "embedded")
        self.assertNotIn("source_comparison", texture)
        self.assertEqual(texture["unavailable_links"], [{"path": "blocked.png", "error": "Access denied"}])

        del textures[0]["source"]
        self.write_model([cube], textures=textures)
        with patch("check_model.Path.read_bytes", side_effect=PermissionError("Access denied")):
            report = inspect_model(self.model_path)
        self.assertEqual(report["status"], "incomplete")
        self.assertIn("blocked.png: Access denied", report["issues"][0]["message"])


if __name__ == "__main__":
    unittest.main()
