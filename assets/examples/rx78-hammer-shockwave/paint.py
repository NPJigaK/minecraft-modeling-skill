"""Repaint the two original PNG assets. Optional, requires Python and Pillow.

The air atlas has six horizontal strips, 96 × 24 texels each. U runs out
from the impact and V crosses a stroke. Polygons are drawn at texel scale.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
CELL_W, CELL_H = 96, 24


def points(path):
    return [tuple(map(int, pair.split(","))) for pair in path.split()]


def paint_air():
    # Each brush has a pale outer wash, a split opaque body, a few slivers
    # and cuts through the paint. The split shape is different in each row.
    brushes = [
        [ # 0 — broad, slightly bent main sheet with a long torn leading edge
            (86, "0,15 12,11 29,12 48,7 78,1 60,7 93,2 80,8 94,6 78,13 61,15 83,16 49,19 34,17 15,17"),
            (222,"3,15 23,13 32,14 55,8 75,4 60,9 91,4 78,9 91,8 75,13 51,16 34,17 20,15"),
            (249,"25,15 41,14 59,10 80,6 63,11 83,8 69,12 47,15"),
            (158,"2,19 26,19 47,17 64,17 48,19 24,20"),
            (184,"21,11 38,8 55,6 39,10"),
            (0,  "52,14 64,12 76,11 63,13"),
        ],
        [ # 1 — long lance and a separated parallel filament
            (76, "0,15 12,12 38,11 72,7 95,6 65,11 48,14 26,15 5,17"),
            (234,"3,15 22,13 40,12 66,9 91,7 65,11 46,13 22,15"),
            (253,"25,13 48,11 82,8 57,11 41,13"),
            (168,"9,18 24,16 36,16 57,13 43,16 24,18"),
            (132,"39,9 55,7 71,6 54,8"),
        ],
        [ # 2 — flat fan with a bite out of the inside edge
            (126,"1,11 18,8 38,7 61,3 52,6 88,1 75,6 95,4 85,10 95,9 78,15 90,17 56,18 69,21 43,17 28,16 12,14"),
            (235,"1,11 20,10 39,8 65,4 55,7 87,2 75,7 93,5 84,10 91,10 75,14 85,16 56,17 64,19 42,16 27,15 13,13"),
            (245,"12,11 34,10 54,8 74,6 65,9 87,7 77,11 83,11 66,14 45,15 24,13"),
            (165,"11,16 23,16 35,18 50,17 37,20 21,18"),
            (0,  "25,14 32,13 43,13 34,15"),
            (145,"41,7 47,5 64,3 49,6"),
        ],
        [ # 3 — brush torn into three separate marks
            (84, "1,17 12,14 24,15 45,9 75,4 65,8 89,5 56,13 45,14 69,13 48,18 27,17 10,19"),
            (224,"2,17 14,15 25,16 43,11 68,6 58,10 85,6 53,13 30,17 13,17"),
            (240,"29,15 45,11 61,9 55,11 71,8 49,13"),
            (204,"14,20 25,19 39,16 64,14 51,17 36,18 22,21"),
            (149,"20,12 38,8 61,5 40,9"),
            (0,  "35,15 44,12 50,12 40,15"),
        ],
        [ # 4 — a wide, blunt pressure tongue, carved into pointed tips
            (125,"0,12 16,9 33,7 52,5 44,8 71,1 62,6 86,0 78,6 94,3 84,9 95,8 80,14 92,14 77,17 88,19 64,18 77,23 51,20 32,17 12,15"),
            (235,"1,12 18,10 37,8 51,6 45,9 68,3 61,7 85,1 77,7 92,4 83,9 93,9 78,14 87,15 73,17 83,18 61,17 72,21 50,19 33,17 14,14"),
            (245,"7,12 29,10 39,10 60,7 55,9 80,4 72,8 87,6 80,10 88,9 75,13 82,13 66,16 72,17 49,17 30,15 17,13"),
            (151,"9,16 26,16 44,18 58,20 41,20 27,18"),
            (0,  "48,15 62,14 72,14 62,15"),
        ],
        [ # 5 — a short, angular group with clear air between two strands
            (82, "0,14 14,11 32,12 47,8 66,6 53,10 87,3 70,10 91,8 66,15 42,17 25,15 7,18"),
            (230,"3,14 14,13 28,14 45,10 64,8 51,11 82,5 66,11 86,9 62,14 43,15 28,15 11,16"),
            (248,"32,14 55,11 72,8 62,11 73,10 54,13"),
            (171,"16,19 30,17 40,18 61,16 50,19 32,19 19,21"),
            (0,  "38,15 47,13 57,12 47,15"),
        ],
    ]
    atlas = Image.new("RGBA", (CELL_W, CELL_H * len(brushes)))
    for i, layers in enumerate(brushes):
        cell = Image.new("RGBA", (CELL_W, CELL_H))
        draw = ImageDraw.Draw(cell)
        for alpha, path in layers:
            rgb = (253, 252, 250) if alpha > 200 else (242, 241, 238)
            draw.polygon(points(path), fill=(*rgb, alpha))
        atlas.paste(cell, (0, i * CELL_H))
    atlas.save(OUT / "air-streaks.png", optimize=True)


def hash_value(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return n ^ (n >> 16)


def make_block(bx, by):
    # Two adjoining forged plates form one 16-texel Minecraft floor block.
    key = hash_value(bx, by, 1)
    base = 107 + key % 14
    tile = [[base for _ in range(16)] for _ in range(16)]
    for i in range(19):
        h = hash_value(bx, by, 3 + i)
        u, v = (h >> 8) % 16, (h >> 18) % 16
        length = 1 + (h >> 12) % 5
        k = int(h % 13) - 6
        for x in range(u, min(16, u + length)):
            tile[v][x] += k
            if h % 4 == 0 and v < 15:
                tile[v + 1][x] += k // 2
    for v in range(16):
        for u in range(16):
            if v in (0, 15) or u in (0, 15):
                tile[v][u] += (4 if v == 0 or u == 0 else -6)
            if (u, v) in ((2, 2), (13, 13)) and key % 3 != 0:
                tile[v][u] -= 15
    return tile


def paint_floor():
    width, height = 960, 529
    floor = Image.new("RGB", (width, height))
    pix = floor.load()
    tiles = {}
    yaw = math.radians(12)
    co, si = math.cos(yaw), math.sin(yaw)
    for y in range(height):
        # Inverse projection of a gently pitched ground plane. Contact point at
        # the preview reticle stays on one fixed plate in every exported pose.
        depth = 1.0 / (1 + (y - 258) / 1250)
        for x in range(width):
            wx = (x - 480) * depth / 105
            wz = (y - 258) * depth / 87
            gx, gz = wx * co - wz * si + 0.31, wx * si + wz * co + 0.54
            bx, bz = math.floor(gx), math.floor(gz)
            if (bx, bz) not in tiles:
                tiles[bx, bz] = make_block(bx, bz)
            u, v = (gx - bx) * 16, (gz - bz) * 16
            light = tiles[bx, bz][int(v)][int(u)]
            # Narrow joints keep the floor readable through the white paint.
            if min(u, v) < 0.22:
                light -= 19
            elif min(u, v) < 0.42:
                light += 7
            vignette = ((x - 515) / 720) ** 2 + ((y - 211) / 570) ** 2
            light += round(8 - 14 * vignette)
            pix[x, y] = (light, light, light)
    floor.save(OUT / "floor.png", optimize=True)


if __name__ == "__main__":
    paint_air()
    paint_floor()
