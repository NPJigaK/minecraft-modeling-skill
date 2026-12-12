import base64
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from test_check_model import element, png
from check_model import main


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.package = self.root / "package"
        self.package.mkdir()
        self.model = self.package / "unit.bbmodel"
        self.raw = png(16, 16)
        self.source = "data:image/png;base64," + base64.b64encode(self.raw).decode("ascii")
        self.png = self.package / "paint.png"
        self.png.write_bytes(self.raw)

    def save(self, *textures):
        face = {"texture": 0, "uv": [0, 0, 1, 1]}
        cube = element("unit", [0] * 3, [1] * 3, faces={"north": face})
        model = {"meta": {"model_format": "free", "format_version": "5.0"},
                 "outliner": ["unit"], "elements": [cube], "textures": textures}
        self.model.write_text(json.dumps(model), encoding="utf-8")

    def run_check(self, *args, error=None):
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([str(self.model), "--delivery", "--json", *map(str, args)])
        report = json.loads(output.getvalue())
        self.assertEqual(code, 2 if error else 0, report["issues"])
        self.assertEqual(report["model"], str(self.model))
        self.assertEqual(report["status"], "incomplete" if error else "complete")
        if error:
            self.assertIn(error, "\n".join(issue["message"] for issue in report["issues"]))
        return report

    def test_portable_package_and_undeclared_sidecar_with_embedded_fallback(self):
        self.save({"relative_path": "paint.png", "path": str(self.png), "source": self.source})
        report = self.run_check("--include", "paint.png", "--max-texture-bytes", len(self.raw),
                                "--max-model-bytes", self.model.stat().st_size)
        texture = report["density"]["textures_by_slot"]["0"]
        self.assertEqual((texture["origin"], texture["linked_png"]), ("package", "paint.png"))

        # Original sibling still exists. Neither link can read it after relocation.
        report = self.run_check(error="Used embedded PNG")
        texture = report["density"]["textures_by_slot"]["0"]
        self.assertTrue(texture["embedded_png"])
        self.assertEqual(len(texture["unavailable_links"]), 2)
        self.assertEqual(report["scope"]["measured_faces"], 1)

    def test_nested_path_and_case_mismatches_on_all_platforms(self):
        (self.package / "images").mkdir()
        (self.package / "images" / "Paint.png").write_bytes(self.raw)
        self.save({"relative_path": "images\\Paint.png"})
        self.run_check("--include", "images/Paint.png")
        self.run_check("--include", "Images/Paint.png", error="Case mismatch")
        self.save({"relative_path": "images/paint.png", "source": self.source})
        self.run_check("--include", "images/Paint.png", error="Case mismatch")

    def test_every_texture_requires_a_resolving_external_link(self):
        self.save({"relative_path": "paint.png"}, {"source": self.source})
        report = self.run_check("--include", "paint.png", error="no link")
        self.assertEqual(report["issues"][0]["location"], "textures[1]")
        self.save({"relative_path": "absent.png", "path": "paint.png"})
        self.run_check("--include", "paint.png", error="Used paint.png")
        self.save({"relative_path": "paint.png"})
        self.run_check("--include", "paint.png", "--include", "absent.png", error="Missing file")

    def test_shared_assets_require_explicit_roots(self):
        shared = self.root / "shared"
        shared.mkdir()
        path = shared / "paint.png"
        path.write_bytes(self.raw)
        for link in (str(path), "../shared/paint.png"):
            with self.subTest(link=link):
                self.save({"relative_path": link})
                self.run_check(error="outside the package root")
                report = self.run_check("--shared-root", shared)
                self.assertEqual(report["density"]["textures_by_slot"]["0"]["origin"], "shared")
                self.run_check("--shared-root", shared, "--max-texture-bytes", len(self.raw) - 1,
                               error="--max-texture-bytes")
        self.run_check("--include", "../shared/paint.png", error="relative to the package root")
        if os.name == "nt":
            self.save({"relative_path": "../SHARED/paint.png"})
            self.run_check("--shared-root", shared, error="Case mismatch")

    def test_non_regular_files_are_rejected(self):
        (self.package / "folder.png").mkdir()
        self.save({"relative_path": "folder.png"})
        self.run_check("--include", "folder.png", error="regular file")
        if hasattr(os, "mkfifo"):
            os.mkfifo(self.package / "pipe.png")
            self.run_check("--include", "pipe.png", error="regular file")

    def test_symlink_cannot_escape_source_root(self):
        outside = self.root / "outside.png"
        outside.write_bytes(self.raw)
        try:
            (self.package / "link.png").symlink_to(outside)
        except OSError as error:
            self.skipTest(f"Cannot create a symlink on this host: {error}")
        self.save({"relative_path": "link.png"})
        self.run_check("--include", "link.png", error="outside allowed root")

    def test_linked_measurements_survive_unverifiable_or_mismatched_embedded_copies(self):
        self.save({"relative_path": "paint.png", "source": "data:image/png;base64,invalid!"})
        report = self.run_check("--include", "paint.png", error="Could not compare PNGs")
        self.assertEqual(report["scope"]["measured_faces"], 1)
        self.save({"relative_path": "paint.png"}, {"relative_path": "paint.png", "source": self.source})
        self.png.write_bytes(png(1, 1))
        report = self.run_check("--include", "paint.png", error="pixels differ")
        self.assertEqual(report["issues"][0]["location"], "textures[1]")
        with patch("check_model.base64.b64decode", side_effect=AssertionError("Unexpected decode")):
            report = self.run_check("--include", "paint.png", "--max-texture-bytes", self.png.stat().st_size,
                                    error="Embedded PNG exceeds --max-texture-bytes")
        self.assertEqual(report["density"]["textures_by_slot"]["1"]["source_comparison"]["status"], "unverified")

    def test_reuses_pixel_digests_only_within_one_delivery(self):
        from png_texture import pixel_digest
        from test_png_structure import INDEXED_PNG, RGBA_PNG

        self.png.write_bytes(INDEXED_PNG)
        texture = {"relative_path": "paint.png",
                   "source": "DATA:IMAGE/PNG;BASE64," + base64.b64encode(RGBA_PNG).decode("ascii")}
        self.save(texture, texture, texture)
        with patch("png_texture.pixel_digest", wraps=pixel_digest) as digest:
            for count in (2, 4):
                report = self.run_check("--include", "paint.png")
                for slot in report["density"]["textures_by_slot"].values():
                    self.assertEqual(slot["source_comparison"]["status"], "same_pixels")
                self.assertEqual(digest.call_count, count)

    def test_input_limits_are_checked_before_open_or_decode(self):
        self.save({"relative_path": "paint.png", "source": self.source})
        original = Path.open

        def guarded_open(path, *args, **kwargs):
            self.assertNotEqual(path, forbidden, f"Unexpected read of {path}")
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", guarded_open):
            forbidden = self.model
            self.run_check("--max-model-bytes", self.model.stat().st_size - 1, error="--max-model-bytes")
            forbidden = self.png
            with patch("check_model.base64.b64decode", side_effect=AssertionError("Unexpected decode")):
                report = self.run_check("--include", "paint.png", "--max-texture-bytes", len(self.raw) - 1,
                                        error="Embedded PNG exceeds --max-texture-bytes")
                self.assertIn("paint.png exceeds --max-texture-bytes", report["issues"][0]["message"])


if __name__ == "__main__":
    unittest.main()
