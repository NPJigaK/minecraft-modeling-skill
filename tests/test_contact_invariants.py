import json
import math
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_model import inspect_model


PAIR = ("first", "second")


def cube(name, start, stop, rotation=(0, 0, 0)):
    return {"uuid": name, "from": start, "to": stop, "rotation": rotation, "faces": {}}


def group(name, origin, rotation):
    return {"uuid": name, "origin": origin, "rotation": rotation}


class ContactInvariantsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.model_path = Path(directory.name) / "pair.bbmodel"

    def assert_contact(self, elements, relation, *, gap=0, groups=(), separating_axis=None, branches=None):
        for order in (PAIR, PAIR[::-1]):
            with self.subTest(outliner_order=order):
                outliner = []
                nodes = list(groups)
                for key in order:
                    node = key
                    for parent in reversed((branches or {}).get(key, ())):
                        nodes.append(parent)
                        node = {"uuid": parent["uuid"], "children": [node]}
                    outliner.append(node)
                for parent in reversed(groups):
                    outliner = [{"uuid": parent["uuid"], "children": outliner}]
                model = {"meta": {"format_version": "5.0", "model_format": "free"},
                         "elements": elements, "groups": nodes, "outliner": outliner}
                self.model_path.write_text(json.dumps(model), encoding="utf-8")
                report = inspect_model(self.model_path, pairs=[PAIR, PAIR[::-1]])
                geometry = report["geometry"]
                forward, reverse = geometry["requested_pairs"]
                self.assertEqual((forward["relation"], reverse["relation"]), (relation, relation))
                self.assertEqual(report["status"], "complete", report["issues"])
                joins = relation in ("surface_contact", "volume_overlap")
                self.assertEqual(len(geometry["components"]), 1 if joins else 2)
                weak = [relation] if relation in ("edge_contact", "point_contact") else []
                self.assertEqual([pair["relation"] for pair in geometry["edge_or_point_contacts"]], weak)
                if gap:
                    for pair in (forward, reverse):
                        self.assertTrue(math.isclose(pair["axis_gap_model_units"], gap, abs_tol=2e-13), pair)
                    for forward_axis, reverse_axis in zip(forward["separating_axis"], reverse["separating_axis"]):
                        self.assertAlmostEqual(forward_axis, -reverse_axis, places=12)
                    if separating_axis is not None:
                        for actual, expected in zip(forward["separating_axis"], separating_axis):
                            self.assertAlmostEqual(actual, expected, places=12)
                else:
                    self.assertEqual((forward["axis_gap_model_units"], reverse["axis_gap_model_units"]), (0, 0))

    def test_common_rigid_transform_preserves_contact_dimension_and_gap(self):
        rng = random.Random(58)
        small_gap = 2**-35
        cases = [
            ("volume_overlap", (-0.25, -0.25, -0.25), 0),
            ("surface_contact", (0, -0.25, -0.25), 0),
            ("edge_contact", (0, 0, -0.25), 0),
            ("point_contact", (0, 0, 0), 0),
            ("separated", (small_gap, -0.25, -0.25), small_gap),
        ]
        for case in range(6):
            first_size = tuple(rng.randint(4, 16) / 4 for _ in range(3))
            second_size = tuple(rng.randint(3, 12) / 4 for _ in range(3))
            rotation = tuple(rng.randint(-170, 170) for _ in range(3))
            pivot = tuple(rng.randint(-4, 4) for _ in range(3))
            translation = tuple(rng.choice((-1, 1)) * rng.randint(8, 24) for _ in range(3))
            shifted_pivot = tuple(a + b for a, b in zip(pivot, translation))
            for relation, offset, gap in cases:
                for start, groups in [((0, 0, 0), ()), (translation, ()),
                                      ((0, 0, 0), (group("parent", pivot, rotation),)),
                                      (translation, (group("parent", shifted_pivot, rotation),))]:
                    first_end = tuple(a + b for a, b in zip(start, first_size))
                    second_start = tuple(a + b for a, b in zip(first_end, offset))
                    second_end = tuple(a + b for a, b in zip(second_start, second_size))
                    elements = [cube("first", start, first_end), cube("second", second_start, second_end)]
                    with self.subTest(case=case, relation=relation, translation=start, groups=groups):
                        self.assert_contact(elements, relation, gap=gap, groups=groups)

    def test_split_rotation_preserves_thin_plate_contacts(self):
        rng = random.Random(5801)
        plate = cube("first", (0, 0, 0), (4, 2, 2**-24))
        for thickness in (0, 2**-24):
            for height, relation in [(2**-25, "volume_overlap" if thickness else "surface_contact"),
                                     (2**-24, "surface_contact"), (2**-24 + 2**-35, "separated")]:
                other = cube("second", (1, 1, height), (3, 3, height + thickness))
                # Both pivots lie on the same X-directed axis, so the rotations add.
                first_angle, second_angle = (rng.randint(15, 70) for _ in range(2))
                total_angle = first_angle + second_angle
                flat = (group("flat", (0, 3, -2), (total_angle, 0, 0)),)
                nested = (group("outer", (0, 3, -2), (first_angle, 0, 0)),
                          group("inner", (5, 3, -2), (second_angle, 0, 0)))
                gap = 2**-35 if relation == "separated" else 0
                for groups in ((), flat, nested):
                    with self.subTest(thickness=thickness, height=height, groups=groups):
                        radians = math.radians(total_angle if groups else 0)
                        expected_normal = (0, -math.sin(radians), math.cos(radians))
                        self.assert_contact([plate, other], relation, gap=gap, groups=groups,
                                            separating_axis=expected_normal)

    def test_crossed_shallow_edges_share_only_one_point(self):
        # Rotating about X puts the solids on opposite sides of Y=0. The
        # extra Y rotation changes the direction of one support edge.
        first = cube("first", (-1, -1, 0), (1, 0, 1), (0.000001, 0, 0))
        second = cube("second", (-1, 0, -1), (1, 1, 0), (0.000001, 0.00001, 0))
        self.assert_contact([first, second], "point_contact")

        # After the parent rotation, both local Y axes can round to the
        # same world direction. The supporting edges still cross.
        first = cube("first", (-1, -1, 0), (1, 0, 1), (1e-7, 60, 0))
        second = cube("second", (-1, 0, -1), (1, 1, 0), (1e-7, 60.0000001, 0))
        parent = group("parent", (0, 0, 0), (13, 23, 37))
        self.assert_contact([first, second], "point_contact", groups=[parent])
        # Put the second rotation on its own group at the same pivot.
        # Neither the orientation nor the contact should change.
        child = group("child", (0, 0, 0), second["rotation"])
        unrotated = dict(second, rotation=(0, 0, 0))
        self.assert_contact([first, unrotated], "point_contact", groups=[parent], branches={"second": [child]})
        split = [group("z", (0, 0, 0), (0, 0, 37)), group("y", (0, 0, 0), (0, 23, 0)),
                 group("x", (0, 0, 0), (13, 0, 0))]
        self.assert_contact([first, second], "point_contact", branches={"first": [parent], "second": split})

    def test_crossed_edge_endpoints_under_common_rotation(self):
        # The two supporting edges are on Y=0 and both end at the origin.
        first = cube("first", (-1, -(2**-20), 0), (0, 0, 1), (0.001, 30, 0))
        second = cube("second", (0, 0, -1), (1, 1, 0), (45, 30.01, 0))
        groups = (group("parent", (0, 0, 0), (1, 2, 3)),)
        self.assert_contact([first, second], "point_contact", groups=groups)

    def test_thin_contact_patch_survives_moving_rotation_to_a_child_group(self):
        # The bottom face overlaps the support by a tiny triangle. Both
        # boxes share a vertical axis even with separate local frames.
        tilt = math.radians(0.001)
        x = 3 - 1e-10 + (math.cos(tilt) + math.sin(tilt)) / 2
        first = cube("first", (-3, 0, -3), (3, 1, 3))
        second = cube("second", (x - 0.5, 1, -0.5), (x + 0.5, 2, 0.5))
        parent = group("parent", (0, 0, 0), (12, 24, 36))
        child = group("child", (x, 1.5, 0), (0, 0.001, 0))
        self.assert_contact([first, second], "surface_contact", groups=[parent], branches={"second": [child]})


if __name__ == "__main__":
    unittest.main()
