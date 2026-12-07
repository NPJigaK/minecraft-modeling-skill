"""Read and render the two saved cuboid projects in the lantern trial."""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


# Top-left, top-right, bottom-right, bottom-left viewed from outside.
# Each index encodes the selection of max X, Y, Z in bits 0-2.
FACE_CORNERS = {
    "north": [3, 2, 0, 1],
    "east": [7, 3, 1, 5],
    "south": [6, 7, 5, 4],
    "west": [2, 6, 4, 0],
    "up": [2, 3, 7, 6],
    "down": [4, 5, 1, 0],
}
CORNERS = [[(index >> axis) & 1 for axis in range(3)] for index in range(8)]
ZERO = (0.0, 0.0, 0.0)
BACKGROUND = (41, 46, 53)
TABLE_CAMERA = (-0.50, 0.44, -1)
CAMERAS = {
    "Front (-Z)": (0, 0, -1),
    "Side (+X)": (1, 0, 0),
    "Front 3/4": (0.8, 0.50, -1),
    "Back 3/4": (-0.8, 0.42, 1),
}


@dataclass
class Triangle:
    world: np.ndarray
    pixel_uv: np.ndarray
    texture: np.ndarray
    shade: bool


def require(condition, message):
    if not condition:
        raise ValueError(message)


def vector(value, count, label):
    output = np.array(value, dtype=float)
    require(output.shape == (count,) and np.isfinite(output).all(), f"{label}: invalid vector {value}")
    return output


def unit(value):
    return value / np.linalg.norm(value)


def dimensions(bounds):
    return np.ptp(bounds, axis=0).round(6).tolist()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def angles_matrix(degrees, label, order="ZYX"):
    x, y, z = np.deg2rad(vector(degrees, 3, label))
    cx, cy, cz = np.cos((x, y, z))
    sx, sy, sz = np.sin((x, y, z))
    rx = np.array(((1, 0, 0), (0, cx, -sx), (0, sx, cx)))
    ry = np.array(((cy, 0, sy), (0, 1, 0), (-sy, 0, cy)))
    rz = np.array(((cz, -sz, 0), (sz, cz, 0), (0, 0, 1)))
    return rz @ ry @ rx if order == "ZYX" else rx @ ry @ rz


def transform_about(pivot, rotation, parent):
    matrix, offset = parent
    return matrix @ rotation, offset + matrix @ (pivot - rotation @ pivot)


def apply_transform(points, transform):
    matrix, offset = transform
    return points @ matrix.T + offset


def read_png(data):
    with Image.open(io.BytesIO(data)) as image:
        require(image.format == "PNG", f"Expected a PNG, found {image.format}")
        return np.asarray(image.convert("RGBA"))


def texture_records(model, model_path, out):
    resolution = model.get("resolution", {})
    textures = []
    for index, entry in enumerate(model.get("textures", [])):
        name = entry.get("name", f"texture {index}")
        relative = entry.get("relative_path")
        raw_path = entry.get("path")
        candidate = None
        if relative:
            candidate = (model_path.parent / relative.replace("\\", "/")).resolve()
            if not candidate.is_file():
                out["warnings"].append(f"{name}: saved relative texture path does not resolve")
                candidate = None
        if candidate is None and raw_path:
            raw_absolute = Path(raw_path)
            if raw_absolute.is_absolute() and raw_absolute.is_file():
                candidate = raw_absolute
                out["warnings"].append(f"{name}: found only via absolute path")
        source = entry.get("source", "")
        embedded = None
        if source.startswith("data:image/png;base64,"):
            embedded = base64.b64decode(source.partition(",")[2], validate=True)
        elif source.startswith("data:"):
            out["warnings"].append(f"{name}: embedded source is not a PNG data URL")
        local_png = model_path.with_name(Path(name).name)
        loose = local_png if local_png.is_file() and local_png.suffix.lower() == ".png" else None
        if candidate is None and loose is not None:
            out["warnings"].append(f"{name}: sibling PNG exists, but model has no working texture path")
        evidence_path = candidate or loose
        evidence_data = evidence_path.read_bytes() if evidence_path else None
        if candidate is not None and evidence_path != loose and loose is not None:
            require(sha256(evidence_data) == sha256(loose.read_bytes()),
                    f"{name}: file read by model differs from sibling PNG")
        actual_data = evidence_data if candidate is not None else embedded
        if actual_data is None:
            out["errors"].append(f"{name}: no PNG is resolved by the saved project")
        if evidence_data is None:
            out["errors"].append(f"{name}: external PNG is missing")
        same = None if embedded is None or evidence_data is None else (
            len(evidence_data) == len(embedded) and sha256(evidence_data) == sha256(embedded)
        )
        if same is False:
            out["errors"].append(f"{name}: embedded and external PNGs differ")
        pixels = read_png(actual_data) if actual_data is not None else None
        height, width = pixels.shape[:2] if pixels is not None else (0, 0)
        uv_size = vector([
            entry.get("uv_width") or resolution.get("width"),
            entry.get("uv_height") or resolution.get("height"),
        ], 2, f"{name} UV dimensions")
        require((uv_size > 0).all(), f"{name}: UV dimensions must be positive")
        frames = max(1, math.ceil(uv_size[0] * height / (uv_size[1] * width) - 0.05)) if width else 1
        wrap = entry.get("wrap_mode")
        if wrap not in (None, "clamp", "clamp_to_edge", "repeat", "mirrored_repeat"):
            out["warnings"].append(f"{name}: unexpected wrap mode {wrap!r}")
        out["textures"].append({
            "slot": index, "name": name, "id": entry.get("id"), "uuid": entry.get("uuid"),
            "relative_path": relative, "saved_file_resolves": candidate is not None,
            "external_png": str(evidence_path) if evidence_path else None,
            "pixel_size": [width, height],
            "uv_size": uv_size.tolist(),
            "inferred_frames": frames,
            "external_sha256": sha256(evidence_data) if evidence_data is not None else None,
            "embedded_sha256": sha256(embedded) if embedded is not None else None,
            "embedded_matches_external": same,
            "render_source": "external PNG" if candidate is not None else "embedded PNG",
        })
        textures.append((entry.get("uuid"), pixels, uv_size, frames))
    return textures


def texture_slot(reference, textures):
    if type(reference) is int and 0 <= reference < len(textures):
        return reference
    if isinstance(reference, str):
        if reference.isascii() and reference.isdecimal():
            index = int(reference)
            if str(index) == reference and index < len(textures):
                return index
        matches = [index for index, slot in enumerate(textures) if slot[0] == reference]
        if len(matches) == 1:
            return matches[0]
    return None


def box_uv(size, offset, mirror):
    x, y, z = np.floor(size + 1e-7)
    u, v = offset
    faces = {
        "east": [u, v + z, u + z, v + z + y],
        "west": [u + z + x, v + z, u + z * 2 + x, v + z + y],
        "up": [u + z + x, v + z, u + z, v],
        "down": [u + z + x * 2, v, u + z + x, v + z],
        "south": [u + z * 2 + x, v + z, u + z * 2 + x * 2, v + z + y],
        "north": [u + z, v + z, u + z + x, v + z + y],
    }
    if mirror:
        faces = {key: [rect[2], rect[1], rect[0], rect[3]] for key, rect in faces.items()}
        faces["east"], faces["west"] = faces["west"], faces["east"]
    return faces


def validate_face(face, corners_uv, textures, audit, name):
    if "texture" in face and face["texture"] is None:
        audit["removed"] += 1
        return None
    reference = face.get("texture")
    slot = texture_slot(reference, textures)
    if slot is None:
        audit["errors"].append(f"{name}: unresolved face texture {reference!r}")
        return None
    _, pixels, uv_size, frames = textures[slot]
    if pixels is None:
        audit["errors"].append(f"{name}: texture slot {slot} has no image")
        return None
    low, high = corners_uv.min(axis=0), corners_uv.max(axis=0)
    if np.any(low < -1e-7) or np.any(high > uv_size + 1e-7):
        audit["errors"].append(f"{name}: UV extent {low.tolist()}–{high.tolist()} outside {uv_size.tolist()}")
    pixel_uv = corners_uv / uv_size * (pixels.shape[1], pixels.shape[0] / frames)
    audit["references"][f"{reference!r} -> slot {slot}"] += 1
    return pixel_uv, pixels


def triangle_weights(samples, points):
    rest = (samples - points[0]) @ np.linalg.inv(points[1:] - points[0])
    return np.concatenate((1 - rest.sum(axis=-1, keepdims=True), rest), axis=-1)


def audit_paint(triangles, texture, element, audit):
    points = np.concatenate(triangles)
    (left, top) = np.maximum(np.floor(points.min(axis=0)).astype(int), 0)
    (right, bottom) = np.minimum(np.ceil(points.max(axis=0)).astype(int), texture.shape[:2][::-1])
    if left >= right or top >= bottom:
        audit["errors"].append(f"{element}: no texture pixels fall within UV extent")
        return
    rows, columns = np.mgrid[top:bottom, left:right]
    centers = np.stack((columns + .5, rows + .5), axis=-1)
    mask = np.zeros(rows.shape, dtype=bool)
    for triangle in triangles:
        if abs(np.linalg.det(triangle[1:] - triangle[0])) >= 1e-9:
            mask |= np.all(triangle_weights(centers, triangle) >= -1e-7, axis=-1)
    if not np.any(mask):
        # Subpixel UV islands can legitimately sample a texel without covering its center.
        column, row = np.clip(points.mean(axis=0).astype(int), (left, top), (right - 1, bottom - 1))
        texels = texture[row:row + 1, column]
        audit["subpixel_faces"] += 1
    else:
        texels = texture[rows[mask], columns[mask]]
    alpha = texels[:, 3]
    if np.all(alpha == 0):
        audit["transparent"].append(element)
    elif np.any(alpha < 255):
        audit["partial"].append(element)


def checked_mesh_faces(element, path):
    # Generic mesh coordinates are local to the element origin. Blockbench writes
    # mesh polygon vertices in sorted winding order in standard .bbmodel saves.
    vertices = {
        key: vector(coords, 3, f"{path}/{key}")
        for key, coords in element["vertices"].items()
    }
    faces = []
    for key, face in element["faces"].items():
        ordered = face["vertices"]
        if len(ordered) < 3:
            continue
        require(len(ordered) in (3, 4), f"{path}/{key}: unsupported polygon")
        points = np.stack([vertices[vertex] for vertex in ordered])
        uv = np.stack([vector(face["uv"][vertex], 2, f"{path}/{key} UV") for vertex in ordered])
        if len(points) == 4:
            normal = unit(np.cross(points[1] - points[0], points[2] - points[0]))
            require(abs((points[3] - points[0]) @ normal) < 1e-5, f"{path}/{key}: nonplanar quad")
            signs = [np.cross(points[(i + 1) % 4] - points[i], points[(i + 2) % 4] - points[i]) @ normal
                     for i in range(4)]
            require(min(signs) > 0, f"{path}/{key}: nonconvex or unordered quad")
        splits = [(0, 1, 2)] if len(ordered) == 3 else [(0, 1, 2), (0, 2, 3)]
        faces.append((key, face, points, uv, splits))
    return np.stack(list(vertices.values())), faces


def checked_cube_faces(element, model, path):
    start = vector(element["from"], 3, f"{path} from")
    end = vector(element["to"], 3, f"{path} to")
    require((start <= end).all(), f"{path}: reversed cube axis unsupported")
    require(not element.get("rescale", False), f"{path}: rescaled rotation unsupported")
    stretch = vector(element.get("stretch", (1, 1, 1)), 3, f"{path} stretch")
    require(np.all(stretch == 1), f"{path}: stretch unsupported")
    inflate = float(element.get("inflate", 0))
    require(math.isfinite(inflate) and np.all(end - start + 2 * inflate >= 0), f"{path}: invalid inflate")
    corners = np.where(CORNERS, end + inflate, start - inflate)
    source_faces = element["faces"]
    require(set(source_faces).issubset(FACE_CORNERS), f"{path}: invalid cube face key")
    box = bool(element.get("box_uv", model["meta"].get("box_uv", False)))
    box_mapping = box_uv(end - start, element.get("uv_offset", (0, 0)), element.get("mirror_uv", False)) if box else {}
    faces = []
    for key, indices in FACE_CORNERS.items():
        face = source_faces[key]
        uv_rect = box_mapping.get(key, face.get("uv", (0, 0, 0, 0)))
        left, top, right, bottom = vector(uv_rect, 4, f"{path}/{key} UV")
        uv = np.array(((left, top), (right, top), (right, bottom), (left, bottom)))
        turn = face.get("rotation", 0)
        require(turn in (0, 90, 180, 270), f"{path}/{key}: unsupported UV rotation {turn}")
        uv = np.roll(uv, turn // 90, axis=0)
        face_points = corners[indices]
        if np.linalg.norm(np.cross(face_points[1] - face_points[0], face_points[2] - face_points[0])) < 1e-9:
            continue
        faces.append((key, face, face_points, uv, [(0, 3, 2), (0, 2, 1)]))
    return corners, faces


def read_model(path):
    data = path.read_bytes()
    model = json.loads(data)
    format_version = model["meta"]["format_version"]
    require(format_version.split(".")[0] in ("4", "5"), f"Unsupported version {format_version}")
    require(model["meta"]["model_format"] == "free", "Expected Blockbench Generic Model")
    elements = {element["uuid"]: element for element in model["elements"]}
    groups = {group["uuid"]: group for group in model.get("groups", [])}
    require(len(elements) == len(model["elements"]), "Duplicate element UUID")
    require(len(groups) == len(model.get("groups", [])), "Duplicate group UUID")
    audit = {
        "model": str(path), "model_sha256": sha256(data), "format": format_version,
        "errors": [], "warnings": [], "textures": [], "elements": [], "groups": [],
        "references": Counter(), "removed": 0, "transparent": [], "partial": [],
        "subpixel_faces": 0, "animations": len(model.get("animations", [])),
    }
    textures = texture_records(model, path, audit)
    unique = [uuid for uuid, _, _, _ in textures if uuid is not None]
    require(len(unique) == len(set(unique)), "Duplicate texture UUID")
    triangles = []
    world_parts = []
    used_elements, used_groups = set(), set()

    def visit(node, parent, ancestors, visible):
        if isinstance(node, dict):
            key = node["uuid"]
            require(key not in used_groups and key not in elements, f"Duplicate outliner group id {key}")
            used_groups.add(key)
            # In format 5, hierarchy stubs are resolved against top-level groups.
            group = groups.get(key, node)
            require("origin" in group or "name" in group, f"Outliner group metadata missing for {key}")
            name = group.get("name", key)
            pivot = vector(group.get("origin", ZERO), 3, f"{name} origin")
            rotation = group.get("rotation", ZERO)
            require(np.all(vector(group.get("scale", (1, 1, 1)), 3, f"{name} scale") == 1),
                    f"{name}: scaled groups unsupported")
            current = transform_about(pivot, angles_matrix(rotation, name), parent)
            visible = visible and group.get("visibility", True)
            audit["groups"].append({
                "name": name, "uuid": key, "parent": ancestors, "origin": pivot.tolist(),
                "world_origin": apply_transform(pivot, parent).round(6).tolist(),
                "rotation": list(rotation), "visible": visible,
            })
            for child in node.get("children", []):
                visit(child, current, [*ancestors, name], visible)
            return

        require(node in elements and node not in used_elements, f"Unknown or duplicate outliner element {node}")
        used_elements.add(node)
        element = elements[node]
        name = element["name"]
        label = "/".join([*ancestors, name])
        pivot = vector(element.get("origin", ZERO), 3, f"{label} origin")
        rotation = element.get("rotation", ZERO)
        kind = element.get("type", "cube")
        visible = visible and element.get("visibility", True)
        if kind == "cube":
            points, faces = checked_cube_faces(element, model, label)
            transform = transform_about(pivot, angles_matrix(rotation, label), parent)
        elif kind == "mesh":
            points, faces = checked_mesh_faces(element, label)
            parent_matrix, parent_offset = parent
            transform = (parent_matrix @ angles_matrix(rotation, label, "XYZ"),
                         parent_offset + parent_matrix @ pivot)
        else:
            require(False, f"{label}: {kind} elements are unsupported")
        points = apply_transform(points, transform)
        if visible:
            world_parts.append(points)
        audit["elements"].append({
            "name": name, "uuid": node, "type": kind, "parent": ancestors,
            "origin": pivot.tolist(), "world_origin": apply_transform(pivot, parent).round(6).tolist(),
            "rotation": list(rotation), "visible": visible,
            "bounds": np.array((points.min(axis=0), points.max(axis=0))).round(6).tolist(),
        })
        for side, face, world, uv, splits in faces:
            face_name = f"{label}/{side}"
            mapping = validate_face(face, uv, textures, audit, face_name)
            if mapping is None:
                continue
            pixels_uv, texture = mapping
            world = apply_transform(world, transform)
            audit_paint([pixels_uv[list(split)] for split in splits], texture, face_name, audit)
            if visible:
                for split in splits:
                    triangle = list(split)
                    triangles.append(Triangle(world[triangle], pixels_uv[triangle], texture,
                                              element.get("shade", True)))

    for node in model["outliner"]:
        visit(node, (np.eye(3), np.zeros(3)), [], True)
    require(used_elements == set(elements), "Every element must be reachable from the outliner")
    require(set(groups) <= used_groups, "Every group must be reachable from the outliner")
    require(world_parts and triangles, "No visible painted geometry could be read back")
    points = np.concatenate(world_parts)
    audit["bounds"] = np.array((points.min(axis=0), points.max(axis=0))).round(6).tolist()
    audit["dimensions"] = dimensions(points)
    audit["base_y"] = audit["bounds"][0][1]
    audit["base_elements"] = [entry["name"] for entry in audit["elements"] if entry["visible"]
                              and entry["bounds"][0][1] == audit["base_y"]]
    audit["textured_faces"] = sum(audit["references"].values())
    return audit, triangles, points


def camera_basis(camera):
    forward = unit(np.array(camera, dtype=float))
    right = unit(np.cross((0, 1, 0), forward))
    down = np.cross(right, forward)
    return np.stack((right, down, forward))


def ui_font(size):
    try:
        return ImageFont.truetype("segoeui.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def render(triangles, basis, center, scale, size):
    width, height = size
    image = np.full((height, width, 3), BACKGROUND, dtype=np.uint8)
    depth_buffer = np.full((height, width), -np.inf)
    light = unit(np.array((-0.52, 0.80, -0.58)))
    partial = []
    for face in triangles:
        points = face.world @ basis.T
        screen = (points[:, :2] - center) * scale + np.asarray(size) / 2
        (x0, y0) = np.maximum(np.floor(screen.min(axis=0)).astype(int), 0)
        (x1, y1) = np.minimum(np.ceil(screen.max(axis=0)).astype(int), size)
        if x0 >= x1 or y0 >= y1 or abs(np.linalg.det(screen[1:] - screen[0])) < 1e-8:
            continue
        rows, columns = np.mgrid[y0:y1, x0:x1]
        samples = np.stack((columns + .5, rows + .5), axis=-1)
        weights = triangle_weights(samples, screen)
        depth = weights @ points[:, 2]
        region = depth_buffer[y0:y1, x0:x1]
        mask = np.all(weights >= -1e-8, axis=-1) & (depth > region)
        rows, columns = np.where(mask)
        if not len(rows):
            continue
        samples = weights[mask] @ face.pixel_uv
        texels = np.clip(np.floor(samples).astype(int), 0, np.array(face.texture.shape[:2][::-1]) - 1)
        rgba = face.texture[texels[:, 1], texels[:, 0]]
        outward = unit(np.cross(face.world[1] - face.world[0], face.world[2] - face.world[0]))
        if outward @ basis[2] < 0:
            outward = -outward
        shade = 0.65 + 0.35 * max(0, outward @ light) if face.shade else 1
        color = np.round(rgba[:, :3] * shade).astype(np.uint8)
        opaque = rgba[:, 3] == 255
        region[rows[opaque], columns[opaque]] = depth[rows[opaque], columns[opaque]]
        image[y0 + rows[opaque], x0 + columns[opaque]] = color[opaque]
        blend = (rgba[:, 3] > 0) & ~opaque
        if np.any(blend):
            partial.extend(zip(y0 + rows[blend], x0 + columns[blend], depth[rows[blend], columns[blend]],
                               color[blend], rgba[blend, 3] / 255))
    seen = {}
    for row, column, depth, color, alpha in sorted(partial, key=lambda entry: entry[2]):
        last = seen.get((row, column), -np.inf)
        if depth > depth_buffer[row, column] and abs(depth - last) > 1e-8:
            image[row, column] = np.round(image[row, column] * (1 - alpha) + color * alpha)
            seen[(row, column)] = depth
    return Image.fromarray(image)


def previews(entries, destination):
    views = {title: camera_basis(camera) for title, camera in CAMERAS.items()}
    size = (420, 440)
    spans = [np.ptp(points @ basis[:2].T, axis=0)
             for _, _, _, points in entries for basis in views.values()]
    zoom = float(np.min((np.array(size) - 52) / np.max(spans, axis=0)))
    width = len(views) * size[0] + (len(views) + 1) * 12
    row_height = size[1] + 62
    combined = Image.new("RGB", (width, len(entries) * row_height + 12), (28, 32, 37))
    font = ui_font(19)
    for row, (label, audit, triangles, points) in enumerate(entries):
        sheet = Image.new("RGB", (width, row_height), (28, 32, 37))
        draw = ImageDraw.Draw(sheet)
        extent = " × ".join(f"{value:g}" for value in audit["dimensions"])
        draw.text((12, 8), f"{label}   |   {extent} units (X × Y × Z)", fill="white", font=font)
        for index, (title, basis) in enumerate(views.items()):
            projected = points @ basis[:2].T
            center = (projected.max(axis=0) + projected.min(axis=0)) * .5
            panel = render(triangles, basis, center, zoom, size)
            x = 12 + index * (size[0] + 12)
            sheet.paste(panel, (x, 36))
            draw.text((x + 10, size[1] + 41), title, fill="white", font=font)
        sheet.save(destination / f"{label}-fixed-views.png")
        combined.paste(sheet, (0, row * row_height))
    combined.save(destination / "comparison-fixed-views.png")


def tabletop():
    # The reference is a display prop exactly 16 units from edge to edge.
    # It is added in this evidence render only. The lantern rests on world Y=0.
    corners = np.where(CORNERS, (8, 0, 8), (-8, -1.1, -8))
    rng = np.random.default_rng(76)
    plank, run = np.mgrid[:128, :128]
    grain = (
        2.4 * np.sin(plank * 1.65 + 0.12 * np.sin(run * 0.16))
        + 1.7 * np.sin(plank * .7 + run * 0.10)
        + rng.choice([-1, 0, 1], size=(128, 128))
    )
    plank_tone = np.array([6, -3, 2, -1])[plank // 32]
    seam = -np.where(plank % 32 == 0, 17, np.where(plank % 32 == 1, -5, 0))
    wood = np.full((128, 128, 4), (163, 131, 95, 255), dtype=np.uint8)
    wood[:, :, :3] = np.clip(wood[:, :, :3] + (grain + plank_tone + seam)[:, :, None], 0, 255)
    edging = np.full((3, 128, 4), (132, 104, 76, 255), dtype=np.uint8)
    edging[0, :, :3] = (162, 128, 92)
    edging[-1, :, :3] = (99, 78, 62)
    triangles = []
    for side, indices in FACE_CORNERS.items():
        texture = wood if side == "up" else edging
        height, width = texture.shape[:2]
        uv = np.array(((0, 0), (width, 0), (width, height), (0, height)))
        world = corners[indices]
        for split in ([0, 3, 2], [0, 2, 1]):
            triangles.append(Triangle(world[split], uv[split], texture, True))
    return triangles, corners


def compare_on_table(entries, yaws, dest):
    table, corners = tabletop()
    basis = camera_basis(TABLE_CAMERA)
    size = (560, 530)
    models = []
    for label, audit, faces, points in entries:
        yaw = yaws.get(label, 0)
        rotation = angles_matrix((0, yaw, 0), label)
        center = (points.max(axis=0) + points.min(axis=0)) * .5
        center[1] = 0
        transform = rotation, -rotation @ center
        model_faces = [
            Triangle(apply_transform(face.world, transform), face.pixel_uv, face.texture, face.shade)
            for face in faces
        ]
        models.append((label, yaw, audit, model_faces, apply_transform(points, transform)))
    line_world = np.array(((-8.7, -.35, 8), (-8.7, -.35, -8)))
    line_marks = [
        np.array(((-8.3, -.35, z), (-9.1, -.35, z)))
        for z in (8, -8)
    ]
    all_points = np.concatenate([corners, line_world, *line_marks, *(row[4] for row in models)])
    project = all_points @ basis[:2].T
    center = (project.max(axis=0) + project.min(axis=0)) * .5
    zoom = float(np.min((np.array(size) - (72, 58)) / np.ptp(project, axis=0)))
    line_screen = (line_world @ basis[:2].T - center) * zoom + np.asarray(size) / 2
    kind_font = ui_font(20)
    detail_font = ui_font(16)
    title_font = ui_font(25)
    width = len(models) * (size[0] + 16) + 16
    sheet = Image.new("RGB", (width, size[1] + 134), (28, 32, 37))
    draw = ImageDraw.Draw(sheet)
    draw.text((16, 12), "Saved models on a 16 × 16 unit tabletop", font=title_font, fill="white")
    draw.text((17, 44), "Same orthographic camera, lighting, and scale", font=detail_font, fill=(190, 196, 204))
    for index, (label, yaw, audit, faces, _) in enumerate(models):
        panel = render([*table, *faces], basis, center, zoom, size)
        panel_draw = ImageDraw.Draw(panel)
        color = (189, 197, 207)
        panel_draw.line([tuple(point) for point in line_screen], fill=color, width=1)
        for mark in line_marks:
            stroke = (mark @ basis[:2].T - center) * zoom + np.asarray(size) / 2
            panel_draw.line([tuple(point) for point in stroke], fill=color, width=1)
        line_mid = line_screen.mean(axis=0)
        panel_draw.text((line_mid[0] + 4, line_mid[1] + 10), "16 units", font=detail_font, fill=color)
        x = 16 + index * (size[0] + 16)
        sheet.paste(panel, (x, 93))
        draw.text((x, 67), label, font=kind_font, fill="white")
        extents = " × ".join(f"{value:g}" for value in audit["dimensions"])
        draw.text((x, size[1] + 104), f"Envelope {extents} model units", font=detail_font, fill=(197, 202, 210))
    sheet.save(dest / "comparison-table.png")
    (dest / "comparison-table-camera.json").write_text(json.dumps({
        "camera_direction": list(TABLE_CAMERA),
        "camera_center": center.tolist(),
        "pixels_per_unit": zoom,
        "tabletop": {"width": 16, "depth": 16, "surface_y": 0},
        "yaw_degrees": {label: yaw for label, yaw, *_ in models},
        "model_placement": "Shifted each model to center its XZ bounds at 0, preserving saved Y.",
    }, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="+", help="Each model as label=path")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--yaw", action="append", default=[], help="Table orientation as label=degrees")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    entries = []
    failed = False
    for model in args.models:
        label, sep, filename = model.partition("=")
        require(sep and label.replace("-", "").isalnum(), f"Invalid label in {model!r}")
        try:
            audit, triangles, points = read_model(Path(filename).resolve(strict=True))
        except (OSError, ValueError, TypeError, KeyError) as exc:
            audit = {"errors": [str(exc)]}
        else:
            entries.append((label, audit, triangles, points))
        (args.output / f"{label}-readback.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
        failed |= bool(audit["errors"])
        print(f"{label}: {len(audit['errors'])} errors, {len(audit.get('warnings', []))} warnings, "
              f"{audit.get('textured_faces', 0)} verified face texture references")
        for error in audit["errors"]:
            print(f"  {error}")
    if entries:
        previews(entries, args.output)
        yaws = {label: float(angle) for option in args.yaw for label, angle in [option.split("=", 1)]}
        compare_on_table(entries, yaws, args.output)
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
