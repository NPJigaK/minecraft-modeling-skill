import hashlib
import io
import struct
import sys
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_model import png_size
from png_texture import compare_png, pixel_digest

try:
    from PIL import Image
except ModuleNotFoundError as error:
    if error.name != "PIL":
        raise
    Image = None


def png_chunk(kind, data=b""):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def make_png(width, height, scanlines, *, color_type=6, depth=8, interlace=0, chunks=()):
    header = struct.pack(">IIBBBBB", width, height, depth, color_type, 0, 0, interlace)
    return b"".join((
        b"\x89PNG\r\n\x1a\n",
        png_chunk(b"IHDR", header),
        *(png_chunk(kind, data) for kind, data in chunks),
        png_chunk(b"IDAT", zlib.compress(scanlines)),
        png_chunk(b"IEND"),
    ))


# The red pixel is fully transparent. The second palette entry defaults to opaque.
THREE_PIXELS = bytes((192, 16, 8, 0, 32, 208, 64, 255, 192, 16, 8, 0))
RGBA_PNG = make_png(3, 1, b"\x00" + THREE_PIXELS)
INDEXED_PNG = make_png(3, 1, b"\x00\x40", color_type=3, depth=1, chunks=(
    (b"PLTE", bytes((192, 16, 8, 32, 208, 64))),
    (b"tRNS", b"\x00"),
))

# A 5 x 5 image exercises every Adam7 pass. List row-major pixel indices in
# each pass's scanline order so the fixture does not reuse the checker's strides.
ADAM7_PIXELS = tuple(bytes((index, 255 - index, 64, 10 * index)) for index in range(25))
ADAM7_PASS_ROWS = (
    ((0,),),
    ((4,),),
    ((20, 24),),
    ((2,), (22,)),
    ((10, 12, 14),),
    ((1, 3), (11, 13), (21, 23)),
    ((5, 6, 7, 8, 9), (15, 16, 17, 18, 19)),
)
ADAM7_SCANLINES = b"".join(
    b"\x00" + b"".join(ADAM7_PIXELS[index] for index in row)
    for image_pass in ADAM7_PASS_ROWS
    for row in image_pass
)
ADAM7_PNG = make_png(5, 5, ADAM7_SCANLINES, interlace=1)

OPAQUE_PIXEL = bytes((1, 2, 3, 255))
UNKNOWN_CRITICAL = make_png(1, 1, b"\x00" + OPAQUE_PIXEL, chunks=((b"VPAG", b""),))
MISSING_PALETTE = make_png(1, 1, b"\x00\x00", color_type=3)
SHORT_PHYS = make_png(1, 1, b"\x00" + OPAQUE_PIXEL, chunks=((b"pHYs", b"\xff"),))
BAD_FILTER = make_png(1, 1, b"\x05" + OPAQUE_PIXEL)

VALID_IMAGES = (
    ("RGBA", RGBA_PNG, (3, 1), THREE_PIXELS),
    ("packed palette with transparency", INDEXED_PNG, (3, 1), THREE_PIXELS),
    ("Adam7", ADAM7_PNG, (5, 5), b"".join(ADAM7_PIXELS)),
)


class PngComparisonTest(unittest.TestCase):
    def test_identical_is_decided_by_size_and_sha256_alone(self):
        with patch("png_texture.pixel_digest", side_effect=AssertionError("Unexpected pixel decode")):
            result = compare_png(INDEXED_PNG, INDEXED_PNG)
        fingerprint = {"bytes": len(INDEXED_PNG), "sha256": hashlib.sha256(INDEXED_PNG).hexdigest()}
        self.assertEqual(result, {"status": "identical", "linked": fingerprint, "embedded": fingerprint})

    def test_interlace_and_palette_do_not_change_pixels(self):
        flat = make_png(5, 5, b"".join(b"\0" + b"".join(ADAM7_PIXELS[i:i + 5]) for i in range(0, 25, 5)))
        for first, second in ((ADAM7_PNG, flat), (INDEXED_PNG, RGBA_PNG)):
            self.assertEqual(compare_png(first, second)["status"], "same_pixels")

    def test_different_dimensions_or_damaged_scanlines_need_no_pixel_decode(self):
        with patch("png_texture.pixel_digest", side_effect=AssertionError("Unexpected pixel decode")):
            self.assertEqual(compare_png(RGBA_PNG, ADAM7_PNG)["status"], "different_pixels")
            self.assertEqual(compare_png(RGBA_PNG, BAD_FILTER)["status"], "unverified")

    def test_filters_and_channel_stride(self):
        # Two grayscale + alpha samples. The filter byte changes on each row.
        row = bytes((10, 80, 20, 40))
        filtered = (b"\0" + row + b"\1\x0a\x50\x0a\xd8" + b"\2\0\0\0\0"
                    + b"\3\x05\x28\x05\xec" + b"\4\0\0\0\0")
        first = make_png(2, 5, filtered, color_type=4)
        second = make_png(2, 5, (b"\0" + bytes((10, 10, 10, 80, 20, 20, 20, 40))) * 5)
        self.assertEqual(compare_png(first, second)["status"], "same_pixels")

    def test_native_transparency_and_low_bits_of_16_bit_color(self):
        gray = make_png(2, 1, b"\0\x10", depth=2, color_type=0, chunks=((b"tRNS", b"\0\1"),))
        rgba = make_png(2, 1, b"\0\0\0\0\xff\x55\x55\x55\0")
        self.assertEqual(compare_png(gray, rgba)["status"], "same_pixels")
        rgb = make_png(1, 1, b"\0\1\2\3", color_type=2, chunks=((b"tRNS", b"\0\1\0\2\0\3"),))
        for low, expected in ((3, "same_pixels"), (4, "different_pixels")):
            other = make_png(1, 1, bytes((0, 1, 1, 2, 2, 3, low, 0, 0)), depth=16)
            self.assertEqual(compare_png(rgb, other)["status"], expected)

    def test_layout_and_out_of_range_samples(self):
        vertical = make_png(1, 3, b"".join(b"\0" + THREE_PIXELS[i:i + 4] for i in range(0, 12, 4)))
        self.assertEqual(compare_png(RGBA_PNG, vertical)["status"], "different_pixels")
        bad_index = make_png(1, 1, b"\0\1", color_type=3, chunks=((b"PLTE", b"\0\0\0"),))
        bad_alpha = make_png(1, 1, b"\0\1\2\3", color_type=2, chunks=((b"tRNS", b"\0"),))
        reference = make_png(1, 1, b"\0" + OPAQUE_PIXEL)
        for data in (bad_index, bad_alpha, BAD_FILTER):
            self.assertEqual(compare_png(reference, data)["status"], "unverified")
        with patch("png_texture.PIXEL_LIMIT", 2):
            self.assertEqual(compare_png(RGBA_PNG, INDEXED_PNG)["status"], "unverified")
            self.assertEqual(png_size(RGBA_PNG), (3, 1))
            with patch("png_texture.zlib.decompressobj", side_effect=AssertionError("Unexpected inflation")):
                result = compare_png(reference, RGBA_PNG, linked_size=(1, 1))
                self.assertEqual(result["status"], "unverified")
                self.assertIn("comparison limit", result["error"])


class PngStructureTest(unittest.TestCase):
    def test_dimensions_for_supported_encodings(self):
        for encoding, data, size, _ in VALID_IMAGES:
            with self.subTest(encoding=encoding):
                self.assertEqual(png_size(data), size)

    def test_rejects_damaged_chunks_and_scanlines(self):
        damaged = (
            ("bad CRC", RGBA_PNG[:-1] + bytes((RGBA_PNG[-1] ^ 1,)), "checksum"),
            ("truncated ending", RGBA_PNG[:-1], "(?:incomplete|Truncated)"),
            ("invalid filter", BAD_FILTER, "scanline filter"),
            ("short Adam7", make_png(5, 5, ADAM7_SCANLINES[:-1], interlace=1), "scanline length"),
        )
        for damage, data, message in damaged:
            with self.subTest(damage=damage), self.assertRaisesRegex(ValueError, message):
                png_size(data)

    def test_requires_recognized_critical_chunks_and_an_indexed_palette(self):
        with self.assertRaisesRegex(ValueError, "critical chunk"):
            png_size(UNKNOWN_CRITICAL)
        with self.assertRaisesRegex(ValueError, "indexed PNG palette"):
            png_size(MISSING_PALETTE)

    def test_checks_ancillary_chunk_crc_but_allows_unread_metadata(self):
        self.assertEqual(png_size(SHORT_PHYS), (1, 1))
        bad_crc = SHORT_PHYS.replace(b"pHYs\xff", b"pHYs\x00", 1)
        with self.assertRaisesRegex(ValueError, "pHYs.*checksum"):
            png_size(bad_crc)


@unittest.skipIf(Image is None, "Pillow is optional")
class PngDecoderTest(unittest.TestCase):
    def rgba(self, data):
        with Image.open(io.BytesIO(data)) as image:
            image.load()
            return image.size, image.convert("RGBA").tobytes()

    def test_decodes_pixels_for_supported_encodings(self):
        for encoding, data, size, pixels in VALID_IMAGES:
            with self.subTest(encoding=encoding):
                decoded_size, decoded = self.rgba(data)
                self.assertEqual((decoded_size, decoded), (size, pixels))
                rgba16 = b"".join(bytes((value, value)) for value in decoded)
                self.assertEqual(pixel_digest(data), hashlib.sha256(struct.pack(">II", *size) + rgba16).digest())

    def test_decoder_and_structure_check_reject_invalid_filter(self):
        with self.assertRaisesRegex(ValueError, "scanline filter"):
            png_size(BAD_FILTER)
        with self.assertRaises(OSError):
            self.rgba(BAD_FILTER)

    def test_decoder_and_structure_check_differ_on_chunk_validation(self):
        # Pillow can load both images despite the unsupported or missing
        # critical chunks. Their structural failures are covered above.
        self.assertEqual(self.rgba(UNKNOWN_CRITICAL), ((1, 1), OPAQUE_PIXEL))
        self.assertEqual(self.rgba(MISSING_PALETTE)[0], (1, 1))
        # pHYs is ancillary. Its valid CRC passes the structural check, while
        # Pillow tries to parse its payload and needs nine bytes.
        with self.assertRaises((OSError, ValueError)):
            self.rgba(SHORT_PHYS)


if __name__ == "__main__":
    unittest.main()
