"""Read the original editable model/texture and glTF hinge keys for the trial renderer."""
import argparse
import base64
import itertools
import json
import math
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Per-face corner order follows Blockbench's UVToLocal conversion.
FACES = {
    "north": ((0, 0, -1), ((1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0))),
    "south": ((0, 0, 1), ((0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1))),
    "east": ((1, 0, 0), ((1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1))),
    "west": ((-1, 0, 0), ((0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0))),
    "up": ((0, 1, 0), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1))),
    "down": ((0, -1, 0), ((0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0))),
}


def values(sequence):
    return ", ".join(f"{value:.8g}F" for value in sequence)


def emit_part(group, cube, width, height):
    name = group["name"].upper()
    pivot = group["origin"]
    if cube.get("type") != "cube":
        raise ValueError(f"Unsupported cube type in {name}: {cube.get('type')!r}")
    if cube.get("origin") != pivot:
        raise ValueError(f"Unsupported cube origin in {name}: {cube.get('origin')!r}")

    # The trial renderer builds axis-aligned quads from the raw cube bounds.
    for source, kind, defaults in (
        (group, "group", {"rotation": [0, 0, 0], "scale": [1, 1, 1]}),
        (cube, "cube", {
            "rotation": [0, 0, 0],
            "inflate": 0,
            "stretch": [1, 1, 1],
            "scale": [1, 1, 1],
            "rescale": False,
            "rotated": False,
            "size": None,
        }),
    ):
        for field, default in defaults.items():
            if source.get(field, default) != default:
                part = source.get("name") or source.get("uuid") or name
                raise ValueError(f"Unsupported {kind} {field} in {part}: {source[field]!r}")

    lines = [f"    static final Part {name} = new Part({values(pivot)}, new Quad[] {{"]
    for side, (normal, corners) in FACES.items():
        face = cube["faces"][side]
        if face["texture"] != 0 or face.get("rotation", 0):
            raise ValueError(f"Unsupported face data in {name}/{side}")
        u0, v0, u1, v1 = face["uv"]
        if not (0 <= u0 < u1 <= width and 0 <= v0 < v1 <= height):
            raise ValueError(f"UV outside the texture in {name}/{side}")
        uv = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
        lines.append(f"        new Quad({values(normal)}, new Point[] {{")
        for corner, (u, v) in zip(corners, uv, strict=True):
            position = [(cube["to"] if bound else cube["from"])[axis] - pivot[axis]
                        for axis, bound in enumerate(corner)]
            lines.append(f"            new Point({values((*position, u / width, v / height))}),")
        lines.append("        }),")
    lines.append("    });")
    return "\n".join(lines)


def fold_keys(gltf):
    binary = base64.b64decode(gltf["buffers"][0]["uri"].split(",", 1)[1])

    def read(accessor_id):
        accessor = gltf["accessors"][accessor_id]
        size = {"SCALAR": 1, "VEC4": 4}[accessor["type"]]
        view = gltf["bufferViews"][accessor["bufferView"]]
        start = view["byteOffset"] + accessor.get("byteOffset", 0)
        return struct.unpack_from("<" + "f" * size * accessor["count"], binary, start)

    fold = next(animation for animation in gltf["animations"] if animation["name"] == "fold")
    result = {}
    for channel in fold["channels"]:
        sampler = fold["samplers"][channel["sampler"]]
        start, end = read(sampler["input"])
        qx, qy, qz, qw, x, y, z, w = read(sampler["output"])
        if (qx, qy, qz, qw, x, z) != (0, 0, 0, 1, 0, 0) or start != 0:
            raise ValueError("Expected an identity start and rotation about Y")
        if channel["target"]["path"] != "rotation" or sampler["interpolation"] != "LINEAR":
            raise ValueError("Expected two linearly interpolated rotation keys")
        node = gltf["nodes"][channel["target"]["node"]]
        result[node["name"]] = (node["translation"], round(math.degrees(2 * math.atan2(y, w)), 5), end)
    return result


def posed_bounds(parts, angles):
    points = []
    for group, cube in parts:
        px, py, pz = group["origin"]
        angle = math.radians(angles.get(group["name"], 0))
        for x, y, z in itertools.product(*zip(cube["from"], cube["to"], strict=True)):
            points.append((px + (x - px) * math.cos(angle) + (z - pz) * math.sin(angle),
                           y,
                           pz - (x - px) * math.sin(angle) + (z - pz) * math.cos(angle)))
    return [[round(bound(axis), 4) for axis in zip(*points)] for bound in (min, max)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("originals", type=Path)
    args = parser.parse_args()
    model = json.loads((args.originals / "bird-mech.bbmodel").read_text(encoding="utf-8"))
    gltf = json.loads((args.originals / "bird.gltf").read_text(encoding="utf-8"))
    png = (args.originals / "bird-mech.png").read_bytes()
    width, height = struct.unpack_from(">II", png, 16)
    if model["meta"]["model_format"] != "free" or model["resolution"] != {"width": width, "height": height}:
        raise ValueError("Expected a Generic Model with matching texture dimensions")
    if base64.b64decode(model["textures"][0]["source"].split(",", 1)[1]) != png:
        raise ValueError("Embedded and external PNG differ")

    groups = {group["uuid"]: group for group in model["groups"]}
    elements = {element["uuid"]: element for element in model["elements"]}
    body, = model["outliner"]
    body_cube, left, right = body["children"]
    if any(len(wing["children"]) != 1 for wing in (left, right)):
        raise ValueError("Expected both wings to contain exactly one cube")
    parts = [
        (groups[body["uuid"]], elements[body_cube]),
        (groups[left["uuid"]], elements[left["children"][0]]),
        (groups[right["uuid"]], elements[right["children"][0]]),
    ]
    if [group["name"] for group, _ in parts] != ["body", "left_wing", "right_wing"]:
        raise ValueError("Unexpected model hierarchy")

    fold = fold_keys(gltf)
    for wing, _ in parts[1:]:
        if [p * 2 for p in fold[wing["name"]][0]] != wing["origin"]:
            raise ValueError("Editing model and glTF hinge locations disagree")
    _, left_angle, left_time = fold["left_wing"]
    _, right_angle, right_time = fold["right_wing"]
    if left_time != right_time or left_time <= 0:
        raise ValueError("Both wings must have an equal positive fold duration")
    angles = {"left_wing": left_angle, "right_wing": right_angle}

    java_parts = "\n\n".join(emit_part(group, cube, width, height) for group, cube in parts)
    java = f"""// Generated by generate.py from bird-mech.bbmodel and bird.gltf.
package trial.birdmech;

final class BirdMechMesh {{
    static final float FOLD_TICKS = {values((left_time * 20,))};
    static final float LEFT_FOLDED_DEGREES = {values((left_angle,))};
    static final float RIGHT_FOLDED_DEGREES = {values((right_angle,))};

{java_parts}

    record Part(float x, float y, float z, Quad[] faces) {{}}
    record Quad(float nx, float ny, float nz, Point[] corners) {{}}
    record Point(float x, float y, float z, float u, float v) {{}}

    private BirdMechMesh() {{}}
}}
"""
    (HERE / "src/trial/birdmech/BirdMechMesh.java").write_text(java, encoding="utf-8", newline="\n")
    (HERE / "resources/assets/birdmechtrial/textures/entity/bird_mech.png").write_bytes(png)
    print(f"Texture {width} × {height}; embedded PNG matches the sidecar.")
    print(f"Open bounds {posed_bounds(parts, {})}")
    print(f"Folded bounds {posed_bounds(parts, angles)}")
    print(f"Angles {angles} degrees, at {left_time:g} seconds")


if __name__ == "__main__":
    main()
