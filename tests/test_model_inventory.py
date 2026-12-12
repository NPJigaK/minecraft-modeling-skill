import base64
import hashlib
import json
import sys
import unittest
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_model import inspect_model, png_size


@dataclass(frozen=True)
class Coverage:
    status: str
    cuboids: int | None
    faces: int | None
    issues: dict[tuple[str, str], int] = field(default_factory=dict)
    skipped_faces: dict[str, int] = field(default_factory=dict)
    hidden_cuboids: int = 0
    meshes: int = 0
    mesh_faces: int = 0
    triangles: int = 0
    collapsed_triangles: int = 0


EXAMPLES = "assets/examples"
VISUAL = "tests/visual"
GLIDERS = f"{EXAMPLES}/grassland-creature-two-clients"
RIFLES = f"{EXAMPLES}/rx78-beam-rifle-model-comparison"
WEARABLES = f"{EXAMPLES}/rx78-wearable"

UNSUPPORTED_FORMAT = ("model", "Unsupported project format 'java_block'. Check it in its native editor "
                      "or convert a copy to Generic Model ('free').")
UNSUPPORTED_VERSION = ("model", "Unsupported file version '4.10'. Use a compatible checker or save a copy in file format 5.x.")

# None indicates that the checker did not reach a measurement for that section.
INVENTORY = {
    f"{EXAMPLES}/field-satchel/satchel.bbmodel": Coverage("complete", 21, 126),
    f"{GLIDERS}/codex/meadow_glider.bbmodel": Coverage("complete", 23, 130, skipped_faces={"unmapped": 8}),
    f"{GLIDERS}/codex-edits-copilot/grassland_glider.bbmodel": Coverage("complete", 59, 354),
    f"{GLIDERS}/copilot/grassland_glider.bbmodel": Coverage("complete", 59, 354),
    f"{GLIDERS}/copilot-edits-codex/meadow_glider.bbmodel": Coverage("complete", 35, 154, skipped_faces={"unmapped": 56}),
    f"{GLIDERS}/fixed-comparisons/codex/meadow-glider.bbmodel": Coverage("complete", 37, 222),
    f"{GLIDERS}/fixed-comparisons/copilot/dunewing.bbmodel": Coverage("complete", 50, 300),
    f"{GLIDERS}/fold-study/articulated.bbmodel": Coverage("complete", 21, 126, meshes=6, mesh_faces=20,
                                                           triangles=32, collapsed_triangles=16),
    f"{GLIDERS}/fold-study/shoulders-only.bbmodel": Coverage("complete", 23, 130, skipped_faces={"unmapped": 8}),
    f"{GLIDERS}/fold-study/tucked-wingtip.bbmodel": Coverage("complete", 21, 126, meshes=8, mesh_faces=36,
                                                               triangles=56, collapsed_triangles=24),
    f"{RIFLES}/astra/beam_rifle.bbmodel": Coverage("incomplete", None, None, {UNSUPPORTED_FORMAT: 1, UNSUPPORTED_VERSION: 1}),
    f"{RIFLES}/finished/beam_rifle.bbmodel": Coverage("incomplete", None, None, {UNSUPPORTED_FORMAT: 1, UNSUPPORTED_VERSION: 1}),
    f"{RIFLES}/sol/rx78_beam_rifle.bbmodel": Coverage("incomplete", None, None, {UNSUPPORTED_FORMAT: 1}),
    f"{EXAMPLES}/rx78-shield/rx78-shield.bbmodel": Coverage("complete", 0, 0, meshes=11, mesh_faces=610, triangles=1000),
    f"{WEARABLES}/high/rx78-armor-high.bbmodel": Coverage("complete", 201, 1206, meshes=32, mesh_faces=1118, triangles=2220),
    f"{WEARABLES}/low/rx78-armor-low.bbmodel": Coverage("complete", 15, 79, skipped_faces={"unmapped": 11}),
    f"{WEARABLES}/rx78-armor.bbmodel": Coverage("complete", 251, 1506),
    f"{EXAMPLES}/tabletop-lantern/lantern.bbmodel": Coverage("complete", 45, 254, skipped_faces={"unmapped": 16}),
    f"{EXAMPLES}/wing-mech/bird-mech.bbmodel": Coverage("complete", 3, 18),
    f"{EXAMPLES}/workbench-service-arm/service-arm.bbmodel": Coverage("complete", 186, 1116),
    f"{VISUAL}/toolbox-motion/playback/A.bbmodel": Coverage("complete", 58, 348),
    f"{VISUAL}/toolbox-motion/playback/B.bbmodel": Coverage("complete", 58, 348),
}


class ModelInventoryTest(unittest.TestCase):
    def test_independent_checks_for_limited_scanner_coverage(self):
        def checked(data, size, digest):
            self.assertEqual(len(data), size, "Repeat the independent checks in docs/scan-review.md")
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest,
                             "Repeat the independent checks in docs/scan-review.md")

        icon = (ROOT / EXAMPLES / "field-satchel/inventory-icon.png").read_bytes()
        checked(icon, 446, "06bcedb487af427ae4e1edf60171b5278239f54be0dfad524bdb180c30d28fa7")
        self.assertEqual(png_size(icon), (16, 16))

        folder = ROOT / RIFLES / "finished"
        data = (folder / "beam_rifle.bbmodel").read_bytes()
        checked(data, 781124, "fc7aad4e24704e0c76ccd4417b0a60cfe2ef12e0243d7001a859e31418962a82")
        model = json.loads(data.decode("utf-8"))
        self.assertEqual(model["meta"]["format_version"], "4.10")
        self.assertEqual(model["meta"]["model_format"], "java_block")
        self.assertEqual(len(model["elements"]), 454)
        texture, = model["textures"]
        self.assertEqual(texture["relative_path"], "beam_rifle.png")
        prefix, payload = texture["source"].split(",", 1)
        self.assertEqual(prefix, "data:image/png;base64")
        for image in (base64.b64decode(payload, validate=True), (folder / "beam_rifle.png").read_bytes()):
            checked(image, 31707, "2b3897a556772a6a709f985b4b35ba740d3c3e931494a57d1a62d3d7a093a98b")
            self.assertEqual(png_size(image), (512, 512))

    def test_reversed_whiskers_match_blockbench_readback(self):
        for folder in ("copilot", "codex-edits-copilot"):
            with self.subTest(folder=folder):
                path = ROOT / GLIDERS / folder / "grassland_glider.bbmodel"
                names = ("right whisker 1", "right whisker 2")
                report = inspect_model(path, pairs=[names])
                pair, = report["geometry"]["requested_pairs"]
                self.assertEqual(pair["relation"], "separated")
                self.assertAlmostEqual(pair["axis_gap_model_units"], 0.43)
                for name, up_u in zip(names, (66, 82)):
                    faces = {f["side"]: f for f in report["density"]["faces"] if f["element"]["name"] == name}
                    self.assertEqual(len(faces), 6)
                    self.assertEqual(faces["up"]["local_side"], "down")
                    self.assertEqual(faces["down"]["local_side"], "up")
                    self.assertEqual(faces["up"]["uv"][0], up_u)
                    self.assertEqual(faces["down"]["uv"][0], up_u + 3)
                    self.assertAlmostEqual(faces["north"]["model_units_for_uv"][1], 0.12)
                    for face in faces.values():
                        for density in face["texels_per_model_unit_uv"]:
                            self.assertAlmostEqual(density, 1)

    def test_every_example_and_visual_model_has_an_inventory_entry(self):
        discovered = {
            path.relative_to(ROOT).as_posix()
            for directory in (EXAMPLES, VISUAL)
            for path in (ROOT / directory).rglob("*.bbmodel")
            if path.is_file()
        }
        self.assertSetEqual(discovered, set(INVENTORY))

    def test_model_coverage_matches_the_inventory(self):
        for path, expected in INVENTORY.items():
            with self.subTest(model=path):
                report = inspect_model(ROOT / path)
                geometry, density = report["geometry"], report["density"]

                self.assertEqual(report["status"], expected.status)
                self.assertEqual(None if geometry is None else geometry["cuboids"], expected.cuboids, "cuboids")
                self.assertEqual(None if density is None else len(density["faces"]), expected.faces, "faces")
                self.assertDictEqual(
                    dict(Counter((issue["area"], issue["message"]) for issue in report["issues"])),
                    expected.issues,
                )
                if geometry is not None:
                    self.assertEqual(len(geometry["hidden"]), expected.hidden_cuboids, "hidden cuboids")
                if density is not None:
                    self.assertDictEqual(density["skipped_faces"], expected.skipped_faces)
                if expected.meshes:
                    self.assertEqual(geometry["meshes"], expected.meshes)
                    self.assertEqual(report["scope"]["mesh_coverage"], {
                        "elements": expected.meshes, "hidden": 0, "geometry_valid": expected.meshes,
                        "faces": expected.mesh_faces, "triangles": expected.triangles,
                        "contact_triangles": expected.triangles, "density_triangles": expected.triangles,
                        "density_faces": expected.mesh_faces, "unassigned_faces": 0,
                    })
                    self.assertEqual(len(density["mesh"]["triangles"]), expected.triangles)
                    self.assertEqual(density["mesh"]["collapsed_uv_triangles"], expected.collapsed_triangles)
                else:
                    self.assertNotIn("mesh_coverage", report["scope"])
