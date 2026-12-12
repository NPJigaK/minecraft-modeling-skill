import contextlib
import io
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_package.py"
sys.path.insert(0, str(SCRIPT.parent))
import check_package
from check_public_records import private_reference


IDENTIFIER = "thread" + "_" + "123456789abc"
RECORD_URL = "/".join(("https:", "", "chatgpt.com", "c", "synthetic-record"))
PRIVATE_TEXT = RECORD_URL.encode("utf-8")


def png_chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


def png(*chunks):
    header = struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0)
    pixels = zlib.compress(b"\0" * 5)
    return b"".join((
        check_package.PNG_SIGNATURE, png_chunk(b"IHDR", header), *chunks,
        png_chunk(b"IDAT", pixels), png_chunk(b"IEND", b""),
    ))


def gif(comment):
    screen = b"GIF89a\x01\x00\x01\x00\x80\x00\x00" + b"\0\0\0\xff\xff\xff"
    frame = b"\x2c" + b"\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00"
    # Split the reference across sub-blocks so neither block contains it by itself.
    blocks = b"".join(bytes((len(part),)) + part for part in (comment[:4], comment[4:]) if part)
    return screen + b"\x21\xfe" + blocks + b"\x00" + frame + b"\x3b"


def archive(entries, comment=b"", *, compression=zipfile.ZIP_DEFLATED):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=compression) as output:
        output.comment = comment
        for name, data in entries:
            output.writestr(name, data)
    return buffer.getvalue()


class PackageCheckTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def write(self, name, data):
        path = self.root / name
        path.write_bytes(data)
        return path

    def check(self, path=None, *args):
        run = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(path or self.root), *args],
            capture_output=True, text=True,
        )
        output = run.stdout + run.stderr
        self.assert_redacted(output)
        return run.returncode, output

    def check_with_limits(self, **limits):
        output = io.StringIO()
        with (patch.multiple(check_package, **limits), patch.object(sys, "argv", [str(SCRIPT), str(self.root)]),
              contextlib.redirect_stdout(output), contextlib.redirect_stderr(output)):
            code = check_package.main()
        self.assert_redacted(output.getvalue())
        return code, output.getvalue()

    def assert_redacted(self, output):
        self.assertNotIn(IDENTIFIER, output)
        self.assertNotIn(RECORD_URL, output)
        self.assertNotIn("synthetic-record", output)
        self.assertNotIn("Traceback", output)

    def test_clean_directory_and_opaque_coverage(self):
        self.write("model.bbmodel", b'{"name": "example"}')
        self.write("preview.png", png(png_chunk(b"tEXt", b"Description\0Public preview")))
        self.write("preview.gif", gif(b"Public preview"))
        self.write("preview.mp4", b"\x00\x00\x00\x18ftypisom")
        self.write("minecraft.zip", archive([("pack.mcmeta", b"{}")]))
        code, output = self.check()
        self.assertEqual(code, 0, output)
        self.assertIn("2 text files, 1 ZIP archives, 1 PNG files, 1 GIF files", output)
        self.assertIn("Opaque coverage: 1 other binary files.", output)

    def test_private_file_name_and_utf16_content(self):
        self.write(IDENTIFIER + ".txt", RECORD_URL.encode("utf-16"))
        code, output = self.check()
        self.assertEqual(code, 1, output)
        self.assertEqual(output.count("value withheld"), 2, output)
        self.assertIn(" name, line 1:", output)
        self.assertIn(" text, line 1:", output)

    def test_private_zip_names_comments_extra_fields_and_nested_text(self):
        member = zipfile.ZipInfo("models/" + RECORD_URL.removeprefix("https://"))
        member.comment = PRIVATE_TEXT
        member.extra = struct.pack("<HH", 0xCAFE, len(PRIVATE_TEXT)) + PRIVATE_TEXT
        nested = archive([(member, PRIVATE_TEXT)], PRIVATE_TEXT)
        package = self.write("pack.zip", archive([("pack/inner.zip", nested)], PRIVATE_TEXT))
        code, output = self.check(package)
        self.assertEqual(code, 1, output)
        self.assertEqual(output.count("value withheld"), 7, output)
        self.assertIn("ZIP member 1, ZIP member 1 name", output)
        self.assertIn("ZIP member 1 comment", output)
        self.assertIn("ZIP member 1 local extra field", output)
        self.assertIn("ZIP member 1 central extra field", output)

    def test_streamed_zip_data_descriptor_is_supported(self):
        class NonSeekable(io.BytesIO):
            def seek(self, *args):
                raise OSError("non-seekable fixture")

        buffer = NonSeekable()
        with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as output:
            output.writestr("record.txt", PRIVATE_TEXT)
        code, output = self.check(self.write("streamed.zip", buffer.getvalue()))
        self.assertEqual(code, 1, output)
        self.assertIn("ZIP member 1 text", output)

    def test_private_png_text_and_gif_comments(self):
        self.write("preview.png", png(
            png_chunk(b"tEXt", b"Description\0" + PRIVATE_TEXT),
            png_chunk(b"zTXt", b"Description\0\0" + zlib.compress(PRIVATE_TEXT)),
            png_chunk(b"iTXt", b"Description\0\0\0en\0" + PRIVATE_TEXT + b"\0" + PRIVATE_TEXT),
            png_chunk(b"iTXt", b"Description\0\1\0en\0Translated\0" + zlib.compress(PRIVATE_TEXT)),
        ))
        self.write("preview.gif", gif(PRIVATE_TEXT))
        code, output = self.check()
        self.assertEqual(code, 1, output)
        self.assertEqual(output.count("value withheld"), 6, output)
        for field in ("PNG tEXt", "PNG zTXt", "PNG iTXt", "GIF comment"):
            self.assertIn(field, output)

    def test_invalid_international_png_text_cannot_pass_as_clean(self):
        for compressed in (False, True):
            with self.subTest(compressed=compressed):
                body = b"Caf\xe9"
                field = b"Title\0" + bytes([compressed, 0]) + b"en\0Translated\0"
                field += zlib.compress(body) if compressed else body
                self.write("invalid.png", png(png_chunk(b"iTXt", field)))
                code, output = self.check()
                self.assertEqual(code, 2, output)
                self.assertIn("1 incomplete check(s)", output)

    def test_corrupt_supported_payloads_fail_without_echoing_names(self):
        self.write(IDENTIFIER + ".zip", b"PK\x03\x04" + PRIVATE_TEXT)
        self.write("corrupt.png", png(png_chunk(b"zTXt", b"Description\0\0" + PRIVATE_TEXT)))
        self.write("corrupt.gif", gif(PRIVATE_TEXT)[:-1])
        code, output = self.check()
        self.assertEqual(code, 2, output)
        self.assertIn("3 incomplete check(s)", output)
        self.assertIn("value withheld", output)

    def test_missing_path_and_bad_arguments_withhold_values(self):
        code, output = self.check(self.root / IDENTIFIER)
        self.assertEqual(code, 2, output)
        self.assertIn("could not access input", output)
        code, output = self.check(self.root, RECORD_URL)
        self.assertEqual(code, 2, output)
        self.assertIn("Usage:", output)

    def test_size_and_total_byte_limits(self):
        self.write("record.txt", b"x" * 80)
        code, output = self.check_with_limits(MAX_TEXT_BYTES=80, MAX_TOTAL_BYTES=80)
        self.assertEqual(code, 0, output)
        code, output = self.check_with_limits(MAX_TEXT_BYTES=79)
        self.assertEqual(code, 2, output)
        self.assertIn("file exceeds its size limit", output)
        code, output = self.check_with_limits(MAX_TOTAL_BYTES=79)
        self.assertEqual(code, 2, output)
        self.assertIn("total package byte limit", output)

    def test_nested_depth_and_entry_limits(self):
        package = archive([("record.txt", PRIVATE_TEXT)])
        self.write("outer.zip", archive([("inner.zip", package)]))
        code, output = self.check_with_limits(MAX_ENTRIES=2)
        self.assertEqual(code, 2, output)
        self.assertIn("ZIP directory exceeds its size or entry limit", output)
        code, output = self.check_with_limits(MAX_ZIP_DEPTH=1)
        self.assertEqual(code, 2, output)
        self.assertIn("ZIP nesting limit exceeded", output)

    def test_png_inflate_has_individual_and_aggregate_limits(self):
        chunk = png_chunk(b"zTXt", b"Description\0\0" + zlib.compress(b"x" * 1025))
        image = png(chunk)
        self.write("preview.png", image)
        code, output = self.check_with_limits(MAX_TEXT_BYTES=1024)
        self.assertEqual(code, 2, output)
        self.assertIn("decompressed data exceeds its size limit", output)
        code, output = self.check_with_limits(MAX_TOTAL_BYTES=len(image) + 1024)
        self.assertEqual(code, 2, output)
        self.assertIn("total package byte limit", output)

    def test_zip_overexpanded_member_is_rejected(self):
        # Put a smaller declared size in both headers than the DEFLATE stream produces.
        packaged = bytearray(archive([("text.txt", b"x" * 2048)]))
        struct.pack_into("<I", packaged, 22, 1)
        start = packaged.index(b"PK\x01\x02")
        struct.pack_into("<I", packaged, start + 24, 1)
        code, output = self.check(self.write("pack.zip", packaged))
        self.assertEqual(code, 2, output)
        self.assertIn("decompressed data exceeds its size limit", output)

    def test_zip_unsupported_version_is_reported_without_a_traceback(self):
        packaged = bytearray(archive([("text.txt", PRIVATE_TEXT)]))
        start = packaged.index(b"PK\x01\x02")
        packaged[start + 6] = 0xFF
        code, output = self.check(self.write("pack.zip", packaged))
        self.assertEqual(code, 2, output)
        self.assertIn("invalid package or metadata", output)

    def test_zip_link_and_unsupported_compression_are_incomplete(self):
        member = zipfile.ZipInfo("link.txt")
        member.create_system = 3
        member.external_attr = (stat.S_IFLNK | 0o777) << 16
        self.write("linked.zip", archive([(member, PRIVATE_TEXT)]))
        self.write("lzma.zip", archive([("text.txt", PRIVATE_TEXT)], compression=zipfile.ZIP_LZMA))
        code, output = self.check()
        self.assertEqual(code, 2, output)
        self.assertIn("ZIP link or reparse point skipped", output)
        self.assertIn("unsupported ZIP compression", output)
        self.assertIn("0 finding(s), 2 incomplete check(s)", output)

    def test_windows_directory_reparse_point_is_not_traversed(self):
        directory = self.root / "junction"
        directory.mkdir()
        (directory / "record.txt").write_bytes(PRIVATE_TEXT)
        lstat = Path.lstat

        def windows_lstat(path):
            if path == directory:
                return SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            return lstat(path)

        with patch.object(Path, "lstat", windows_lstat):
            code, output = self.check_with_limits(MAX_ENTRIES=2)
        self.assertEqual(code, 2, output)
        self.assertIn("0 finding(s), 1 incomplete check(s)", output)
        self.assertIn("link or reparse point skipped", output)

    def test_file_and_directory_symlinks_are_skipped(self):
        with tempfile.TemporaryDirectory() as external:
            folder = Path(external)
            outside = folder / "private.txt"
            outside.write_bytes(PRIVATE_TEXT)
            try:
                (self.root / "file.txt").symlink_to(outside)
                (self.root / "directory").symlink_to(folder, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation is unavailable")
            code, output = self.check()
        self.assertEqual(code, 2, output)
        self.assertIn("0 finding(s), 2 incomplete check(s)", output)
        self.assertEqual(output.count("link or reparse point skipped"), 2, output)

    def test_source_and_synthetic_fixtures_are_safe_to_commit(self):
        self.assertIsNone(private_reference(SCRIPT.read_text(encoding="utf-8")))
        self.assertIsNone(private_reference(Path(__file__).read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
