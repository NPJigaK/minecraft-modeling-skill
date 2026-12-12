"""Mesh surface, mapping and saved-pose regression tests."""

import json
import math
import tempfile
import unittest
from pathlib import Path

from test_check_model import element, png
from check_model import Transform, contact, inspect_model, rotation_axes, saved_cube, saved_mesh


def mesh(name, points, *, keys=None, uvs=None, **properties):
    vertices = dict(zip("abcdef", points))
    face = {"vertices": list(keys or vertices)}
    if uvs is not None:
        face.update(texture=0, uv=dict(zip(vertices, uvs)))
    return {"uuid": name, "name": name, "type": "mesh", "vertices": vertices,
            "faces": {"paint": face}, **properties}


class MeshContactTest(unittest.TestCase):
    def check(self, points, target, expected, *, box=False, gap=None):
        for transform in (Transform(), Transform().about((3, -5, 4), rotation_axes((19, 31, 47)))):
            def surface(name, faces):
                vertices = {str(3 * i + j): p for i, t in enumerate(faces) for j, p in enumerate(t)}
                records = {str(i): {"vertices": [str(3 * i + j) for j in range(3)]} for i in range(len(faces))}
                return saved_mesh(name, name, name, {"vertices": vertices, "faces": records}, transform)

            a = surface("a", points)
            b = saved_cube("b", "b", "b", {"from": target[0], "to": target[1]}, transform) if box else surface("b", target)
            first, second = contact(a, b), contact(b, a)
            with self.subTest(transform=transform, expected=expected):
                self.assertEqual((first[0], second[0]), (expected, expected))
                self.assertEqual(first[1], second[1])
                if expected == "separated":
                    self.assertGreater(first[1], 0)
                    self.assertAlmostEqual(math.hypot(*first[2]), 1)
                    self.assertEqual(first[2], tuple(-x for x in second[2]))
                    if gap is not None:
                        self.assertLessEqual(first[1], gap + 2e-13)
                else:
                    self.assertEqual(first[1], 0)

    def test_coplanar_and_parallel_triangles(self):
        base = ((0, 0, 0), (2, 0, 0), (0, 2, 0))
        self.check([base], [base[::-1]], "surface_contact")
        self.check([base], [((2, 2, 0), (2, 0, 0), (0, 2, 0))], "edge_contact")
        self.check([base], [((2, 0, 0), (3, -1, 0), (3, 1, 0))], "point_contact")
        self.check([base], [((2, 2, 0), (2, 1, 0), (1, 2, 0))], "separated", gap=math.sqrt(0.5))
        self.check([base], [((0, 0, 2**-35), (2, 0, 2**-35), (0, 2, 2**-35))], "separated", gap=2**-35)
        thin = ((-1, 0, 0), (1, 0, 0), (0, 1e-9, 0))
        self.check([thin], [thin[::-1]], "surface_contact")
        self.check([(*thin[:2], (0, 1, 0))], [thin], "surface_contact")

    def test_crossing_requires_both_interiors(self):
        base = ((0, 0, 0), (2, 0, 0), (0, 2, 0))
        edge = ((0.5, 0.5, 0), (1, 0.5, 0), (1, 0.5, 1))
        through = ((0.5, -1, -1), (0.5, -1, 1), (0.5, 2, 0))
        self.check([base], [edge], "edge_contact")
        self.check([base], [through], "crossing")
        self.check([base], [edge, through], "crossing")
        self.check([base], [((0, 0, 0), (0, -1, -1), (0, -1, 1))], "point_contact")

    def test_triangle_in_box_frame(self):
        box = ((0, 0, 0), (1, 1, 1))
        for height in (0, 0.5, 1):
            self.check([((-2, -2, height), (5, -2, height), (-2, 5, height))], box, "surface_contact", box=True)
        self.check([((1, 0, 0), (1, 1, 1), (2, 0, 1))], box, "edge_contact", box=True)
        self.check([((1, 0, 0), (2, -1, 0), (2, 1, 1))], box, "point_contact", box=True)
        self.check([((0.5, 2, 0), (2, 0.5, 0), (2, 2, 0))], box, "separated", box=True)

    def test_oblique_slice_of_thin_and_flat_boxes(self):
        triangle = ((0, 0, -1), (1, 0, 1), (0, 1, -1))
        for thickness, expected in ((2**-25, "surface_contact"), (0, "edge_contact")):
            self.check([triangle], ((0, 0, 0), (1, 1, thickness)), expected, box=True)


POINTS = [(0, 0, 0), (2, 0, 0), (0, 4, 0)]
UV = [(1, 2), (5, 2), (1, 6)]


class MeshMeasurementTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "reference.bbmodel"
        self.path.with_name("color.png").write_bytes(png(64, 32))

    def inspect(self, *parts, groups=(), outliner=None, **options):
        if outliner is None:
            outliner = [part["uuid"] for part in parts]
        project = {"meta": {"model_format": "free", "format_version": "5.0"},
                   "elements": parts, "outliner": outliner, "groups": groups,
                   "textures": [{"relative_path": "color.png", "uv_width": 32, "uv_height": 16}]}
        self.path.write_text(json.dumps(project), encoding="utf-8")
        report = inspect_model(self.path, **options)
        json.dumps(report, allow_nan=False)
        return report

    def test_mixed_project_uses_relative_vertices_and_parent_pose(self):
        # Local X becomes +Y, then the parent rotates both offset and
        # triangle about Z. The resulting points lie on the top of the box.
        panel = mesh("panel", POINTS, uvs=UV, origin=[5, 2, 1], rotation=[0, 0, 90])
        box = element("base", [-4, 1, 0], [-2, 5, 1])
        parent = {"uuid": "group", "rotation": [0, 0, 90]}
        report = self.inspect(panel, box, groups=[parent], outliner=[{"uuid": "group", "children": ["panel"]}, "base"],
                              pairs=[("group/panel", "base")], target=2, exceptions=["panel/paint"])
        self.assertEqual(report["status"], "complete", report["issues"])
        self.assertEqual(report["geometry"]["requested_pairs"][0]["relation"], "surface_contact")
        self.assertEqual(len(report["geometry"]["components"]), 1)
        result = report["density"]["mesh"]
        triangle, = result["triangles"]
        self.assertEqual(triangle["target_comparison_uv"], ("dense", "in_range"))
        self.assertAlmostEqual(triangle["model_area"], 4)
        self.assertAlmostEqual(triangle["texel_area"], 32)
        self.assertAlmostEqual(triangle["area_density"], math.sqrt(8))
        self.assertEqual(result["exceptions_outside_target"], 1)
        self.assertEqual(report["density"]["exceptions"][0]["matched_faces"], ["paint"])

    def test_triangle_gradients_and_collapsed_uvs_are_independent(self):
        # In model units, the two texture gradients are (-4, 2) and (0, 2).
        a = mesh("skew", POINTS, uvs=[(5, 2), (1, 2), (9, 6)])
        b = mesh("line", POINTS, uvs=[(0, 0), (1, 2), (2, 4)], origin=[0, 0, 3])
        report = self.inspect(a, b, pairs=[("line", "skew")], target=2)
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["geometry"]["cuboids"], 0)
        self.assertEqual(report["geometry"]["meshes"], 2)
        self.assertEqual(len(report["geometry"]["components"]), 2)
        pair, = report["geometry"]["requested_pairs"]
        self.assertEqual(pair["axis_gap_model_units"], 3)
        self.assertIn("primitive_separating_axis", pair)
        first, second = report["density"]["mesh"]["triangles"]
        self.assertEqual(first["texels_per_model_unit_uv"], (math.sqrt(20), 2))
        self.assertFalse(first["collapsed_uv"])
        self.assertTrue(second["collapsed_uv"])
        self.assertEqual(second["area_density"], 0)

    def test_quad_order_and_diagonal_match_editor(self):
        points = [(2, 2, 0), (3, 2, 0), (3, 0, 0), (0, 0, 0)]
        for keys, order in [("abcd", "abcd"), ("acbd", "abcd"), ("abdc", "dabc")]:
            with self.subTest(keys=keys):
                panel = mesh("panel", points, keys=keys, uvs=[(2, 2), (3, 2), (3, 0), (0, 0)])
                report = self.inspect(panel, target=2, exceptions=["panel"])
                self.assertEqual(report["status"], "complete", report["issues"])
                self.assertEqual(report["density"]["exceptions"][0]["matched_faces"], ["paint"])
                triangles = report["density"]["mesh"]["triangles"]
                self.assertEqual(["".join(t["vertices"]) for t in triangles], [order[:3], order[0] + order[2:]])
                for t in triangles:
                    self.assertEqual(t["texels_per_model_unit_uv"], (2, 2))

    def test_invalid_geometry_excludes_mesh_without_losing_its_neighbors(self):
        cases = [
            mesh("panel", POINTS, vertices={}),
            mesh("panel", [*POINTS[:2], (2, 0)]),
            mesh("panel", [*POINTS[:2], (2, True, 1)]),
            mesh("panel", [*POINTS[:2], (3, 0, 0)]),
            mesh("panel", POINTS, keys=["a", {}, "c"]),
            mesh("panel", POINTS, keys="abd"),
            mesh("panel", POINTS, keys="abb"),
            mesh("panel", POINTS, keys="ab"),
            mesh("panel", [*POINTS, (2, 2, 0), (2, 5, 1)]),
            mesh("panel", POINTS, faces={"bad": []}),
            mesh("panel", POINTS, faces={}),
            mesh("panel", POINTS, scale=[2, 1, 1]),
        ]
        for panel in cases:
            with self.subTest(panel=panel):
                report = self.inspect(panel, mesh("valid", POINTS, uvs=UV), pairs=[("panel", "valid")])
                self.assertEqual(report["status"], "incomplete")
                self.assertEqual(report["scope"]["element_counts"]["unsupported_element"], 1)
                self.assertEqual(report["scope"]["mesh_coverage"]["geometry_valid"], 1)
                self.assertEqual(report["geometry"]["requested_pairs"], [])
                self.assertEqual(len(report["density"]["mesh"]["triangles"]), 1)
                self.assertIn("panel", [e["location"] for e in report["issues"]])

    def test_mesh_honors_hidden_ancestors_and_failed_transforms(self):
        groups = [{"uuid": "off", "visibility": False}, {"uuid": "scaled", "scale": [1, 3, 1]}]
        outliner = [{"uuid": "off", "children": ["hidden"]},
                    {"uuid": "scaled", "children": ["skipped"]}, "visible"]
        parts = [mesh(name, POINTS) for name in ("hidden", "skipped", "visible")]
        report = self.inspect(*parts, groups=groups, outliner=outliner)
        self.assertEqual(report["status"], "incomplete")
        self.assertEqual(report["scope"]["failed_groups"][0]["skipped_elements"], 1)
        self.assertEqual(report["scope"]["mesh_coverage"], {
            "elements": 3, "hidden": 1, "geometry_valid": 1, "faces": 1, "triangles": 1,
            "contact_triangles": 1, "density_triangles": 0, "density_faces": 0, "unassigned_faces": 1,
        })

    def test_bad_mapping_preserves_contact_and_reports_the_affected_face(self):
        for mapping in ({"texture": 8}, {"uv": None}, {"uv": [0, 0]},
                        {"uv": dict(zip("ab", UV))}, {"uv": dict(zip("abcd", UV + [(1, 2)]))},
                        {"uv": dict(zip("abc", [*UV[:2], (1,)]))},
                        {"uv": dict(zip("abc", [*UV[:2], (1, 17)]))}):
            with self.subTest(mapping=mapping):
                panel = mesh("panel", POINTS, uvs=UV)
                panel["faces"]["paint"].update(mapping)
                report = self.inspect(panel, mesh("other", POINTS, uvs=UV), pairs=[("panel", "other")])
                self.assertEqual(report["status"], "incomplete")
                self.assertEqual(report["geometry"]["requested_pairs"][0]["relation"], "surface_contact")
                coverage = report["scope"]["mesh_coverage"]
                self.assertEqual((coverage["contact_triangles"], coverage["density_triangles"]), (2, 1))
                self.assertEqual(coverage["unassigned_faces"], 0)
                self.assertIn(("density", "panel/paint"), [(e["area"], e["location"]) for e in report["issues"]])

    def test_crossing_connects_surfaces_but_an_edge_is_only_a_witness(self):
        across = mesh("across", [(0.5, -1, -1), (0.5, -1, 1), (0.5, 2, 0)])
        to_edge = mesh("edge", [(0, 0, 0), (0, 4, 0), (-1, 0, 0)])
        report = self.inspect(mesh("base", POINTS), across, to_edge, pairs=[("base", "across")])
        self.assertEqual(report["status"], "complete", report["issues"])
        geometry = report["geometry"]
        self.assertEqual(len(geometry["components"]), 2)
        self.assertEqual(geometry["requested_pairs"][0]["relation"], "crossing")
        self.assertEqual([item["relation"] for item in geometry["edge_or_point_contacts"]], ["edge_contact"])
        self.assertEqual(report["scope"]["mesh_coverage"]["unassigned_faces"], 3)
        self.assertEqual(report["density"]["mesh"]["triangles"], [])

    def test_distant_vertices_do_not_mask_a_local_gap(self):
        a = mesh("a", POINTS)
        b = mesh("b", POINTS, origin=[0, 0, 1e-8])
        a["vertices"].update(d=(2**20, 0, 0), e=(2**20 + 1, 0, 0), f=(2**20, 1, 0))
        for used in (False, True):
            with self.subTest(used=used):
                if used:
                    a["faces"]["far"] = {"vertices": ["d", "e", "f"]}
                report = self.inspect(a, b, pairs=[("a", "b")])
                self.assertEqual(report["status"], "complete", report["issues"])
                self.assertEqual(len(report["geometry"]["components"]), 2)
                self.assertEqual(report["geometry"]["requested_pairs"][0]["axis_gap_model_units"], 1e-8)

    def test_internal_diagonal_is_not_an_exterior_edge(self):
        points = [(0, 0, 0), (2, 0, 0), (2, 2, 0), (0, 2, 0)]
        across = mesh("b", [(0, 0, -1), (2, 2, -1), (1, 1, 1)])
        for order in ("abcd", "bcda", "cdab", "dabc"):
            with self.subTest(order=order):
                report = self.inspect(mesh("a", points, keys=order), across, pairs=[("a", "b")])
                self.assertEqual(report["status"], "complete", report["issues"])
                self.assertEqual(len(report["geometry"]["components"]), 1)
                self.assertEqual(report["geometry"]["requested_pairs"][0]["relation"], "crossing")


if __name__ == "__main__":
    unittest.main()
