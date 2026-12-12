#!/usr/bin/env python3
"""Check release-package text and supported metadata for private references."""

import argparse
import hashlib
import io
import os
import re
import stat
import struct
import sys
import zipfile
import zlib
from collections import Counter
from pathlib import Path

from check_public_records import MAX_TEXT_BYTES, decode_text, private_reference


MIB = 1024 * 1024
MAX_ZIP_BYTES = 32 * MIB
MAX_TOTAL_BYTES = 128 * MIB
MAX_ENTRIES = 4096
MAX_ZIP_DEPTH = 4
MAX_DIRECTORY_DEPTH = 32
MAX_IMAGE_RECORDS = 4096
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
GIF_SIGNATURES = (b"GIF87a", b"GIF89a")
ZIP_SIGNATURES = (b"PK\x03\x04", b"PK\x05\x06")
ZIP_SUFFIXES = {".zip", ".jar", ".mcpack", ".mcaddon"}
PNG_TEXT = {b"tEXt", b"iTXt", b"zTXt"}
PNG_IMAGE = {
    b"IHDR", b"PLTE", b"IDAT", b"IEND", b"cHRM", b"gAMA", b"sBIT", b"sRGB",
    b"bKGD", b"hIST", b"tRNS", b"pHYs", b"tIME", b"acTL", b"fcTL", b"fdAT",
}


class Problem(Exception):
    """An incomplete scan, with a fixed message safe to print."""


def link(info):
    return stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


class Scan:
    def __init__(self):
        self.findings = 0
        self.errors = 0
        self.entries_left = MAX_ENTRIES
        self.bytes_left = MAX_TOTAL_BYTES
        self.checked = Counter()
        self.opaque = Counter()

    def error(self, location, reason):
        self.errors += 1
        print(f"{location}: {reason}", file=sys.stderr)

    def entry(self):
        if not self.entries_left:
            raise Problem("package entry limit exceeded")
        self.entries_left -= 1

    def byte_limit(self, size):
        if size > self.bytes_left:
            raise Problem("total package byte limit exceeded")

    def inspect(self, value, location):
        if finding := private_reference(value):
            self.findings += 1
            description, line = finding
            print(f"{location}, line {line}: {description} (value withheld)", file=sys.stderr)

    def name(self, name, location):
        # Preserve URL suffixes when a hostname appears inside a package path.
        name = name.replace("\\", "/")
        name = re.sub(r"(?<=/)(?=(?:[a-z0-9.-]+\.[a-z0-9.-]+[/?]|codex:))", " ", name, flags=re.I)
        self.inspect(name, f"{location} name")

    def metadata(self, data, location, encoding="utf-8"):
        self.checked["metadata fields"] += 1
        if encoding == "utf-8" and data.startswith((b"\xff\xfe", b"\xfe\xff")):
            encoding = "utf-16"
        self.inspect(data.decode(encoding, "replace"), location)

    def inflate(self, data, limit, *, raw=False):
        bound = min(limit, self.bytes_left)
        decoder = zlib.decompressobj(-zlib.MAX_WBITS if raw else zlib.MAX_WBITS)
        try:
            result = decoder.decompress(data, bound + 1)
        except zlib.error:
            self.bytes_left -= bound
            raise
        if len(result) > self.bytes_left:
            self.bytes_left = 0
            raise Problem("total package byte limit exceeded")
        self.bytes_left -= len(result)
        if len(result) > limit:
            raise Problem("decompressed data exceeds its size limit")
        if not decoder.eof or decoder.unused_data:
            raise Problem("invalid compressed data")
        return result

    def directory(self, root, depth=0, relative=""):
        if depth >= MAX_DIRECTORY_DEPTH:
            raise Problem("directory nesting limit exceeded")
        with os.scandir(root) as children:
            for child in children:
                self.entry()
                name = relative + child.name
                fingerprint = hashlib.sha256(name.encode("utf-8", "surrogatepass")).hexdigest()[:12]
                location = f"package path {fingerprint}"
                self.name(name, location)
                try:
                    path = Path(child.path)
                    info = path.lstat()
                    if link(info):
                        raise Problem("link or reparse point skipped")
                    if stat.S_ISDIR(info.st_mode):
                        self.directory(path, depth + 1, name + "/")
                    else:
                        self.file(path, info, location)
                except Problem as error:
                    self.error(location, error)
                except OSError:
                    self.error(location, "could not access package entry")

    def file(self, path, info, location, *, zip_only=False):
        if not stat.S_ISREG(info.st_mode):
            raise Problem("non-regular file skipped")
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
        flags |= getattr(os, "O_NONBLOCK", 0)
        self.byte_limit(info.st_size)
        with os.fdopen(os.open(path, flags), "rb") as stream:
            opened = os.fstat(stream.fileno())
            if not os.path.samestat(info, opened) or opened.st_size != info.st_size:
                raise Problem("package entry changed during scan")
            prefix = stream.read(min(8, info.st_size))
            is_zip = zip_only or path.suffix.lower() in ZIP_SUFFIXES or prefix.startswith(ZIP_SIGNATURES)
            limit = MAX_ZIP_BYTES if is_zip else MAX_TEXT_BYTES
            if info.st_size > limit:
                raise Problem("package file exceeds its size limit")
            data = prefix + stream.read(info.st_size + 1 - len(prefix))
        if len(data) != info.st_size:
            raise Problem("package file size changed during scan")
        self.bytes_left -= len(data)
        self.payload(data, path.suffix.lower(), location, 0, zip_only=zip_only)

    def payload(self, data, suffix, location, zip_depth, *, zip_only=False):
        try:
            if zip_only or suffix in ZIP_SUFFIXES or data.startswith(ZIP_SIGNATURES):
                self.zip(data, location, zip_depth)
                self.checked["ZIP archives"] += 1
                return
            if len(data) > MAX_TEXT_BYTES:
                raise Problem("package file exceeds its size limit")
            if suffix == ".png" or data.startswith(PNG_SIGNATURE):
                self.png(data, location)
                self.checked["PNG files"] += 1
            elif suffix == ".gif" or data.startswith(GIF_SIGNATURES):
                self.gif(data, location)
                self.checked["GIF files"] += 1
            elif (value := decode_text(data)) is not None:
                self.inspect(value, f"{location} text")
                self.checked["text files"] += 1
            else:
                self.opaque["other binary files"] += 1
        except Problem as error:
            self.error(location, error)
        except (NotImplementedError, OSError, ValueError, struct.error, zipfile.BadZipFile, zlib.error):
            self.error(location, "invalid package or metadata")

    def zip(self, data, location, depth):
        if depth >= MAX_ZIP_DEPTH:
            raise Problem("ZIP nesting limit exceeded")
        if len(data) > MAX_ZIP_BYTES:
            raise Problem("ZIP exceeds its size limit")
        # Bound the actual central directory before ZipFile allocates its member objects.
        end = data.rfind(ZIP_SIGNATURES[1], max(0, len(data) - 65557))
        if end < 0:
            raise Problem("ZIP directory missing")
        _, disk, directory_disk, disk_count, count, size, start, comment = struct.unpack_from(
            "<4s4H2IH", data, end
        )
        if disk or directory_disk or disk_count != count or start + size != end:
            raise Problem("unsupported ZIP layout")
        if end >= 20 and data[end - 20:end - 16] == b"PK\x06\x07":
            raise Problem("ZIP64 layout is unsupported")
        if end + 22 + comment != len(data):
            raise Problem("invalid ZIP comment length")
        if size > MAX_TEXT_BYTES or count > self.entries_left:
            raise Problem("ZIP directory exceeds its size or entry limit")
        position = start
        for _ in range(count):
            if position + 46 > end or data[position:position + 4] != b"PK\x01\x02":
                raise Problem("invalid ZIP directory record")
            name_size, extra_size, comment_size, member_disk = struct.unpack_from("<4H", data, position + 28)
            if member_disk:
                raise Problem("unsupported split ZIP member")
            position += 46 + name_size + extra_size + comment_size
        if position != end:
            raise Problem("invalid ZIP directory size or entry count")

        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = sorted(archive.infolist(), key=lambda member: member.header_offset)
            self.metadata(archive.comment, f"{location} ZIP comment")
            position = 0
            for index, member in enumerate(members):
                self.entry()
                next_offset = members[index + 1].header_offset if index + 1 < len(members) else start
                member_location = f"{location}, ZIP member {index + 1}"
                self.name(member.orig_filename, member_location)
                self.metadata(member.comment, f"{member_location} comment")
                try:
                    if member.header_offset != position or next_offset > start or next_offset <= position:
                        raise Problem("overlapping or missing ZIP member data")
                    self.zip_member(data, member, next_offset, member_location, depth)
                except Problem as error:
                    self.error(member_location, error)
                except (ValueError, struct.error, zlib.error):
                    self.error(member_location, "invalid ZIP member data")
                position = next_offset
            if position != start:
                raise Problem("unsupported ZIP member layout")

    def zip_extra(self, data, location):
        while data:
            tag, size = struct.unpack_from("<HH", data)
            if 4 + size > len(data):
                raise Problem("truncated ZIP extra field")
            value = bytes(data[4:4 + size])
            if tag == 0x7075 and len(value) >= 5 and value[0] == 1:
                self.checked["metadata fields"] += 1
                self.name(value[5:].decode("utf-8", "replace"), location)
            elif tag == 0x6375 and len(value) >= 5 and value[0] == 1:
                self.metadata(value[5:], location)
            # A timestamp has one flag byte and up to three four-byte values.
            elif not (tag == 0x5455 and len(value) in (1, 5, 9, 13) and not value[0] & ~7):
                self.metadata(value, location)
                self.opaque["ZIP extra fields with unparsed structure"] += 1
            data = data[4 + size:]

    def zip_member(self, data, member, next_offset, location, depth):
        offset = member.header_offset
        header = struct.unpack_from("<4s5H3I2H", data, offset)
        magic, _, flags, method, _, _, crc, compressed, size, name_size, extra_size = header
        name_start = offset + 30
        extra_start = name_start + name_size
        data_start = extra_start + extra_size
        data_end = data_start + member.compress_size
        if magic != ZIP_SIGNATURES[0] or data_end > next_offset:
            raise Problem("invalid ZIP local header")
        if flags != member.flag_bits or method != member.compress_type or flags & ~0x080E:
            raise Problem("unsupported ZIP member flags or method")
        encoding = "utf-8" if flags & 0x0800 else "cp437"
        local_name = data[name_start:extra_start].decode(encoding)
        if local_name != member.orig_filename:
            self.name(local_name, f"{location} local header")
            raise Problem("inconsistent ZIP member name")
        view = memoryview(data)
        self.zip_extra(view[extra_start:data_start], f"{location} local extra field")
        self.zip_extra(memoryview(member.extra), f"{location} central extra field")
        expected = (member.CRC, member.compress_size, member.file_size)
        if flags & 8:
            descriptor = view[data_end:next_offset]
            if len(descriptor) == 16 and descriptor[:4] == b"PK\x07\x08":
                descriptor = descriptor[4:]
            if len(descriptor) != 12 or struct.unpack("<3I", descriptor) != expected:
                raise Problem("invalid ZIP data descriptor")
        elif (crc, compressed, size) != expected or data_end != next_offset:
            raise Problem("inconsistent ZIP member sizes or checksum")
        if stat.S_ISLNK(member.external_attr >> 16) or member.external_attr & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise Problem("ZIP link or reparse point skipped")
        if member.file_size > MAX_ZIP_BYTES:
            raise Problem("ZIP member exceeds its size limit")
        self.byte_limit(member.file_size)
        if method == zipfile.ZIP_DEFLATED:
            payload = self.inflate(view[data_start:data_end], member.file_size, raw=True)
        elif method == zipfile.ZIP_STORED and member.file_size == member.compress_size:
            payload = data[data_start:data_end]
            self.bytes_left -= len(payload)
        else:
            raise Problem("unsupported ZIP compression method or sizes")
        if len(payload) != member.file_size or zlib.crc32(payload) != member.CRC:
            raise Problem("invalid ZIP member size or checksum")
        if member.is_dir():
            if payload:
                raise Problem("ZIP directory contains unexpected data")
        else:
            suffix = Path(member.orig_filename.replace("\\", "/")).suffix.lower()
            self.payload(payload, suffix, location, depth + 1)

    def png(self, data, location):
        if not data.startswith(PNG_SIGNATURE):
            raise Problem("invalid PNG signature")
        view = memoryview(data)
        position = len(PNG_SIGNATURE)
        image_data = False
        for index in range(MAX_IMAGE_RECORDS):
            size, kind = struct.unpack_from(">I4s", data, position)
            end = position + 8 + size
            checksum, = struct.unpack_from(">I", data, end)
            if checksum != zlib.crc32(view[position + 4:end]):
                raise Problem("invalid PNG chunk checksum")
            chunk = view[position + 8:end]
            position = end + 4
            if (index == 0) != (kind == b"IHDR") or (kind == b"IHDR" and size != 13):
                raise Problem("invalid PNG header")
            if kind == b"IEND":
                if size or not image_data or position != len(data):
                    raise Problem("invalid PNG trailer")
                return
            if kind == b"IDAT":
                image_data = True
            if kind in PNG_TEXT:
                self.png_text(bytes(chunk), kind, f"{location} PNG {kind.decode('ascii')}")
            elif kind not in PNG_IMAGE:
                self.opaque["other PNG chunks"] += 1
        raise Problem("PNG chunk limit exceeded")

    def png_text(self, chunk, kind, location):
        keyword, separator, data = chunk.partition(b"\0")
        if not separator or not 1 <= len(keyword) <= 79:
            raise Problem("invalid PNG text keyword")
        self.metadata(keyword, f"{location} keyword", "latin-1")
        if kind == b"iTXt":
            flags, data = data[:2], data[2:]
            if flags not in (b"\0\0", b"\1\0"):
                raise Problem("invalid PNG international text compression flags")
            fields = data.split(b"\0", 2)
            if len(fields) != 3:
                raise Problem("invalid PNG international text fields")
            language, translated_keyword, data = fields
            self.metadata(language, f"{location} language")
            self.metadata(translated_keyword, f"{location} translated keyword")
            if flags[0]:
                data = self.inflate(data, MAX_TEXT_BYTES)
            self.metadata(data, location)
            return
        if kind == b"zTXt":
            if not data.startswith(b"\0"):
                raise Problem("invalid PNG text compression method")
            data = self.inflate(data[1:], MAX_TEXT_BYTES)
        self.metadata(data, location, "latin-1")

    def gif(self, data, location):
        if not data.startswith(GIF_SIGNATURES) or len(data) < 13:
            raise Problem("invalid GIF header")
        packed = data[10]
        position = 13 + (3 * (2 << (packed & 7)) if packed & 0x80 else 0)
        for _ in range(MAX_IMAGE_RECORDS):
            if position >= len(data):
                raise Problem("GIF trailer missing")
            marker = data[position]
            position += 1
            if marker == 0x3B:
                if position != len(data):
                    raise Problem("invalid GIF trailer")
                return
            if marker == 0x2C and position + 9 < len(data):
                packed = data[position + 8]
                position += 10 + (3 * (2 << (packed & 7)) if packed & 0x80 else 0)
                position, _ = gif_blocks(data, position, collect=False)
            elif marker == 0x21 and position < len(data):
                label = data[position]
                position += 1
                if label == 0xFE:
                    position, body = gif_blocks(data, position, collect=True)
                    self.metadata(body, f"{location} GIF comment")
                elif label == 0xF9:
                    if data[position:position + 1] != b"\x04" or data[position + 5:position + 6] != b"\0":
                        raise Problem("invalid GIF graphics control block")
                    position += 6
                else:
                    position, _ = gif_blocks(data, position, collect=False)
                    self.opaque["other GIF extensions"] += 1
            else:
                raise Problem("invalid GIF block")
        raise Problem("GIF block limit exceeded")

    def result(self):
        scope = ", ".join(f"{self.checked[kind]} {kind}" for kind in (
            "text files", "ZIP archives", "PNG files", "GIF files", "metadata fields"
        ))
        print(f"Package coverage: {scope}.")
        print("PNG pixels and GIF image data are outside the text scan.")
        opaque = ", ".join(f"{count} {kind}" for kind, count in sorted(self.opaque.items()))
        if opaque:
            print(f"Opaque coverage: {opaque}.")
        print(f"Package check: {self.findings} finding(s), {self.errors} incomplete check(s).")
        return 2 if self.errors else int(bool(self.findings))


def gif_blocks(data, position, *, collect):
    body = bytearray()
    while position < len(data):
        size = data[position]
        position += 1
        if size == 0:
            return position, body
        if position + size > len(data):
            break
        if collect:
            body.extend(data[position:position + size])
        position += size
    raise Problem("truncated GIF sub-blocks")


class PackageArguments(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Usage: check_package.py DIRECTORY_OR_ZIP\n")


def main():
    parser = PackageArguments(description=__doc__)
    parser.add_argument("package", type=Path, help="unpacked release directory or ZIP archive")
    path = parser.parse_args().package
    scan = Scan()
    try:
        path = path.absolute()
        for parent in reversed(path.parents):
            if link(parent.lstat()):
                raise Problem("link or reparse point skipped")
        info = path.lstat()
        if link(info):
            raise Problem("link or reparse point skipped")
        if stat.S_ISDIR(info.st_mode):
            scan.directory(path)
        else:
            scan.name(path.name, "package ZIP")
            scan.file(path, info, "package ZIP", zip_only=True)
    except Problem as error:
        scan.error("package input", error)
    except (OSError, ValueError):
        scan.error("package input", "could not access input")
    return scan.result()


if __name__ == "__main__":
    sys.exit(main())
