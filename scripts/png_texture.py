"""Validate saved texture dimensions and compare distinct static PNG encodings."""

import hashlib
import struct
import zlib
from dataclasses import dataclass


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
PIXEL_LIMIT = 4096 * 4096


def require(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class ScanPass:
    x: int
    y: int
    dx: int
    dy: int
    columns: int
    rows: int
    stride: int


@dataclass(frozen=True)
class Raster:
    size: tuple
    depth: int
    color: int
    palette: bytes | None
    transparency: bytes | None
    passes: list[ScanPass]
    raw: bytes


def png_size(data):
    """Check the PNG structure and scanline layout without reconstructing pixels."""
    return read_png(data).size


def read_png(data, *, for_comparison=False):
    require(data.startswith(PNG_SIGNATURE), "Expected a PNG image")
    view = memoryview(data)
    offset = len(PNG_SIGNATURE)
    header = palette = transparency = None
    blocks = []
    ended = False
    while offset + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s", data, offset)
        start, end = offset + 8, offset + 8 + size
        require(end + 4 <= len(data), "Truncated PNG chunk")
        checksum = struct.unpack_from(">I", data, end)[0]
        require(zlib.crc32(view[offset + 4:end]) == checksum, f"Invalid PNG {kind!r} checksum")
        offset = end + 4
        if header is None:
            require(kind == b"IHDR" and size == 13, "Missing PNG header")
            header = struct.unpack_from(">IIBBBBB", data, start)
        elif kind == b"IDAT":
            blocks.append(view[start:end])
        elif kind == b"PLTE":
            require(palette is None and not blocks and 0 < size <= 768 and size % 3 == 0, "Invalid PNG palette")
            palette = data[start:end]
        elif kind == b"tRNS" and for_comparison:
            require(transparency is None and not blocks and 0 < size <= 256, "Invalid PNG transparency chunk")
            require(header[3] != 3 or palette is not None, "PNG transparency precedes palette")
            transparency = data[start:end]
        elif kind == b"IEND":
            require(size == 0 and offset == len(data), "Invalid PNG end chunk")
            ended = True
            break
        elif kind == b"acTL":
            raise ValueError("APNG image animation is unsupported; use a PNG or a Blockbench flipbook strip")
        else:
            require(kind[0] & 32, f"Unsupported PNG critical chunk {kind!r}")
    require(ended and blocks and header is not None, "PNG image data is incomplete")
    width, height, depth, color, compression, filter_method, interlace = header
    depths = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8), 4: (8, 16), 6: (8, 16)}
    require(0 < width < 2**31 and 0 < height < 2**31 and depth in depths.get(color, ()), "Unsupported PNG dimensions or color format")
    require(compression == filter_method == 0 and interlace in (0, 1), "Unsupported PNG encoding")
    require(color != 3 or palette is not None and len(palette) // 3 <= 2**depth, "Missing or invalid indexed PNG palette")
    if for_comparison:
        require(width * height <= PIXEL_LIMIT, f"PNG exceeds the {PIXEL_LIMIT} pixel comparison limit")
    passes = ((0, 0, 1, 1),) if interlace == 0 else (
        (0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
        (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2),
    )
    scanlines = []
    for x, y, dx, dy in passes:
        if x < width and y < height:
            columns = (width - x + dx - 1) // dx
            rows = (height - y + dy - 1) // dy
            stride = 1 + (columns * CHANNELS[color] * depth + 7) // 8
            scanlines.append(ScanPass(x, y, dx, dy, columns, rows, stride))
    expected = sum(p.rows * p.stride for p in scanlines)
    require(expected <= 256 * 1024**2, "Decoded PNG scanlines exceed the 256 MiB validation limit")
    inflater = zlib.decompressobj()
    raw = inflater.decompress(b"".join(blocks), expected + 1)
    require(inflater.eof and not inflater.unused_data and len(raw) == expected, "Invalid PNG scanline length")
    start = 0
    for p in scanlines:
        stop = start + p.rows * p.stride
        require(all(raw[index] <= 4 for index in range(start, stop, p.stride)), "Invalid PNG scanline filter")
        start = stop
    return Raster((width, height), depth, color, palette, transparency, scanlines, raw)


def paeth(left, above, diagonal):
    estimate = left + above - diagonal
    a, b, c = abs(estimate - left), abs(estimate - above), abs(estimate - diagonal)
    if a <= b and a <= c:
        return left
    return above if b <= c else diagonal


def unfilter(row, method, previous, step):
    if method == 0:
        return
    for i in range(len(row)):
        left = row[i - step] if i >= step else 0
        above = previous[i]
        if method == 1:
            predictor = left
        elif method == 2:
            predictor = above
        elif method == 3:
            predictor = (left + above) // 2
        else:  # Filter codes were validated before reconstruction.
            predictor = paeth(left, above, previous[i - step] if i >= step else 0)
        row[i] = (row[i] + predictor) & 255


def samples(row, columns, depth, channels):
    if depth < 8:
        # Only grayscale and palette indices can be packed. Skip row padding.
        for bit in range(0, columns * depth, depth):
            yield ((row[bit // 8] >> (8 - depth - bit % 8)) & ((1 << depth) - 1),)
    else:
        yield from struct.iter_unpack(f">{channels}{'B' if depth == 8 else 'H'}", row)


def color_table(image):
    """Expand palette alpha or recover a grayscale/RGB transparency key in native precision."""
    alpha = image.transparency
    if image.color == 3:
        entries = len(image.palette) // 3
        require(alpha is None or len(alpha) <= entries, "Invalid PNG palette transparency")
        alpha = (alpha or b"").ljust(entries, b"\xff")
        return [(r * 257, g * 257, b * 257, a * 257)
                for (r, g, b), a in zip(struct.iter_unpack("BBB", image.palette), alpha)], None
    if alpha is None:
        return None, None
    require(image.color in (0, 2) and len(alpha) == 2 * CHANNELS[image.color], "Invalid PNG transparency key")
    key = struct.unpack(f">{CHANNELS[image.color]}H", alpha)
    require(max(key) < 1 << image.depth, "PNG transparency key exceeds sample depth")
    return None, key


def pixel_digest(data):
    """Hash dimensions and unpremultiplied RGBA16 samples in display row order."""
    image = read_png(data, for_comparison=True)
    width, height = image.size
    channels = CHANNELS[image.color]
    step = (channels * image.depth + 7) // 8
    scale = 65535 // ((1 << image.depth) - 1)
    palette, key = color_table(image)
    pixels = bytearray(width * height * 8)
    raw = memoryview(image.raw)
    offset = 0
    for p in image.passes:
        previous = bytes(p.stride - 1)
        for y in range(p.y, height, p.dy):
            row = bytearray(raw[offset + 1:offset + p.stride])
            unfilter(row, raw[offset], previous, step)
            previous = row
            offset += p.stride
            dest = (width * y + p.x) * 8
            for values in samples(row, p.columns, image.depth, channels):
                if palette is not None:
                    require(values[0] < len(palette), "PNG index exceeds palette")
                    r, g, b, a = palette[values[0]]
                else:
                    if image.color in (0, 4):
                        r = g = b = values[0] * scale
                    else:
                        r, g, b = values[0] * scale, values[1] * scale, values[2] * scale
                    a = values[-1] * scale if image.color in (4, 6) else (0 if values == key else 65535)
                struct.pack_into(">4H", pixels, dest, r, g, b, a)
                dest += 8 * p.dx
    digest = hashlib.sha256(struct.pack(">II", width, height))
    digest.update(pixels)
    return digest.digest()


def compare_png(linked, embedded, *, linked_size=None, pixel_cache=None):
    """Compare two copies, reusing only pixel digests within a single model check."""
    def fingerprint(data):
        return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

    result = {"linked": fingerprint(linked), "embedded": fingerprint(embedded)}
    if result["linked"] == result["embedded"]:
        return {**result, "status": "identical"}
    if pixel_cache is None:
        pixel_cache = {}

    def digest(data, identity):
        key = identity["bytes"], identity["sha256"]
        if key not in pixel_cache:
            pixel_cache[key] = pixel_digest(data)
        return pixel_cache[key]

    try:
        # The caller already measured the link. Resolve broken streams and
        # different dimensions before reconstructing potentially large images.
        same = (linked_size or png_size(linked)) == read_png(embedded, for_comparison=True).size
        if same:
            same = digest(embedded, result["embedded"]) == digest(linked, result["linked"])
    except (ValueError, zlib.error) as error:
        return {**result, "status": "unverified", "error": str(error)}
    return {**result, "status": "same_pixels" if same else "different_pixels"}
