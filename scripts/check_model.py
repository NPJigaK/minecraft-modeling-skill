"""Inspect cuboid and mesh contact and UV density in a saved Generic .bbmodel."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import os
import re
import struct
import sys
import tempfile
import zlib
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path, PureWindowsPath


ZERO = (0.0, 0.0, 0.0)
BASIS = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
ONES = (1.0, 1.0, 1.0)
FACE_AXES = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}
AXIS_SIDES = (("west", "east"), ("down", "up"), ("north", "south"))
ANGLE_PRECISION = 32 * math.ulp(1.0)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
PNG_PIXEL_LIMIT = 4096 * 4096
MODEL_LIMIT = 32 * 1024**2
TEXTURE_LIMIT = 16 * 1024**2
REPORT_VERSION = 1


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_finite_numbers(value, location="$"):
    # json.loads also accepts NaN, Infinity and overflowing exponents. Check
    # metadata as well as numeric inputs before copying fields to the report.
    if isinstance(value, float):
        require(math.isfinite(value), f"Non-finite number at {location}")
    elif isinstance(value, dict):
        for key, item in value.items():
            check_finite_numbers(item, f"{location}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            check_finite_numbers(item, f"{location}[{index}]")


def number(value, label):
    require(type(value) in (int, float) and math.isfinite(value), f"Invalid {label}: {value!r}")
    return float(value)


def vector(value, size, label):
    require(isinstance(value, (list, tuple)) and len(value) == size, f"Expected {size} values for {label}")
    return tuple(number(entry, label) for entry in value)


def records(value, label):
    require(isinstance(value, list), f"Expected an array for {label}")
    result = {}
    for entry in value:
        require(isinstance(entry, dict), f"Expected an object in {label}")
        key = entry.get("uuid")
        require(isinstance(key, str) and key, f"Missing UUID in {label}")
        require(key not in result, f"Duplicate UUID in {label}: {key}")
        result[key] = entry
    return result


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scaled(v, factor):
    return tuple(x * factor for x in v)


def apply(axes, point):
    return tuple(dot(row, point) for row in zip(*axes))


def rotation_axes(degrees):
    # Generic model nodes use THREE's ZYX Euler order. Return matrix columns.
    x, y, z = (math.radians(math.remainder(a, 360)) for a in degrees)
    cx, cy, cz = math.cos(x), math.cos(y), math.cos(z)
    sx, sy, sz = math.sin(x), math.sin(y), math.sin(z)
    return (
        (cz * cy, sz * cy, -sy),
        (cz * sy * sx - sz * cx, sz * sy * sx + cz * cx, cy * sx),
        (cz * sy * cx + sz * sx, sz * sy * cx - cz * sx, cy * cx),
    )


@dataclass(frozen=True)
class Transform:
    axes: tuple = BASIS
    offset: tuple = ZERO
    magnitude: float = 0.0
    rotations: tuple = ()

    def about(self, pivot, axes):
        offset = self.point(subtract(pivot, apply(axes, pivot)))
        world_axes = tuple(apply(self.axes, axis) for axis in axes)
        magnitude = max(self.magnitude, *map(abs, pivot), *map(abs, offset))
        rotations = self.rotations if axes == BASIS else self.rotations + ((axes, world_axes),)
        return Transform(world_axes, offset, magnitude, rotations)

    def point(self, value):
        return add(self.offset, apply(self.axes, value))


@dataclass(frozen=True)
class Cuboid:
    uuid: str
    name: str
    path: str
    source: dict
    center: tuple
    axes: tuple
    half_sizes: tuple
    precision: float
    rotations: tuple = ()
    reversed_axes: tuple = ()

    def local_side(self, side):
        """Locate a saved face on the physical cuboid before rotation."""
        for axis in self.reversed_axes:
            low, high = AXIS_SIDES[axis]
            if side in (low, high):
                return high if side == low else low
        return side

    def radius(self, axis):
        return sum(size * abs(dot(edge, axis)) for edge, size in zip(self.axes, self.half_sizes))

    def identity(self):
        return {"uuid": self.uuid, "name": self.name, "path": self.path}


def saved_cube(key, name, path, element, parent):
    require(element.get("type", "cube") == "cube", f"Unsupported element type {element.get('type')!r}")
    require(vector(element.get("scale", ONES), 3, "cube scale") == ONES, "Use cube stretch or rescale for supported scaling")
    require(not (element.get("rotated") or element.get("size")), "Legacy cube transform fields are unsupported")
    start = vector(element.get("from"), 3, "from")
    stop = vector(element.get("to"), 3, "to")
    pivot = vector(element.get("origin", ZERO), 3, "origin")
    angles = vector(element.get("rotation", ZERO), 3, "rotation")
    inflate = number(element.get("inflate", 0), "inflate")
    stretch = vector(element.get("stretch", ONES), 3, "stretch")
    require(min(stretch) > 0, "Nonpositive cube stretch is unsupported")
    # Blockbench attaches the named faces to the original endpoints. Inflate
    # changes the signed span before stretch, including on reversed axes.
    signed_half = scaled(subtract(stop, start), 0.5)
    center = add(start, signed_half)
    reversed_axes = tuple(axis for axis, side in enumerate(signed_half) if side < 0)
    inflated = tuple(side + inflate for side in signed_half)
    require(all(after <= 0 if before < 0 else after >= 0 for before, after in zip(signed_half, inflated)),
            "Inflate inverts a cube axis")
    adjusted = tuple(abs(side) * factor for side, factor in zip(inflated, stretch))
    transform = parent.about(pivot, rotation_axes(angles))
    if element.get("rescale") is True:
        # Blockbench compensates rotated cubes by scaling each local axis
        # about the pivot using the factors from the other two angles.
        def rescale_angle(angle):
            angle = abs(angle)
            cosine = math.cos(math.radians(angle if angle <= 45 else 90 - angle))
            require(cosine > ANGLE_PRECISION, "Cube rotation rescale is singular or inverts an axis")
            return 1 / cosine

        x, y, z = (rescale_angle(angle) for angle in angles)
        factors = y * z, x * z, x * y
        center = add(pivot, tuple(delta * factor for delta, factor in zip(subtract(center, pivot), factors)))
        adjusted = tuple(side * factor for side, factor in zip(adjusted, factors))
    world_center = transform.point(center)
    require(all(map(math.isfinite, (*world_center, *adjusted))), "Transformed cube exceeds numeric range")
    magnitude = max(transform.magnitude, *map(abs, (*start, *stop, *center, *world_center)), *adjusted)
    precision = 64 * math.ulp(magnitude)
    return Cuboid(key, name, path, element, world_center, transform.axes, adjusted, precision,
                  transform.rotations, reversed_axes)


@dataclass(frozen=True)
class Triangle:
    face: str
    keys: tuple
    points: tuple
    precision: float
    quad: tuple


@dataclass(frozen=True)
class Mesh:
    uuid: str
    name: str
    path: str
    source: dict
    center: tuple
    half_sizes: tuple
    precision: float
    triangles: tuple
    invalid_uvs: dict

    def radius(self, axis):
        # Used only for the world-axis broad phase.
        return sum(size * abs(component) for size, component in zip(self.half_sizes, axis))

    def identity(self):
        return {"uuid": self.uuid, "name": self.name, "path": self.path, "type": "mesh"}


def mesh_face_order(ids, vertices):
    if len(ids) == 3:
        return ids
    # The editor first finds a perimeter by testing opposite sides of
    # candidate edges. Its starting vertex determines the rendered diagonal.
    def opposite(a, b, c, d):
        start = vertices[a]
        edge = subtract(vertices[b], start)
        return dot(cross(edge, subtract(vertices[c], start)), cross(edge, subtract(vertices[d], start))) < 0

    a, b, c, d = ids
    if opposite(b, c, a, d):
        return c, a, b, d
    if opposite(a, b, c, d):
        return a, c, b, d
    return ids


def saved_mesh(key, name, path, element, parent):
    vertices = element.get("vertices")
    faces = element.get("faces")
    require(isinstance(vertices, dict) and vertices, "Expected a nonempty mesh vertex map")
    require(isinstance(faces, dict) and faces, "Expected a nonempty mesh face map")
    require(vector(element.get("scale", ONES), 3, "mesh scale") == ONES
            and vector(element.get("stretch", ONES), 3, "mesh stretch") == ONES
            and not (element.get("inflate") or element.get("rescale")), "Unsupported mesh scaling")
    origin = vector(element.get("origin", ZERO), 3, "mesh origin")
    axes = rotation_axes(vector(element.get("rotation", ZERO), 3, "mesh rotation"))
    world, precisions = {}, {}
    magnitude = max(parent.magnitude, *map(abs, origin))
    for vertex, value in vertices.items():
        require(vertex, "Empty mesh vertex key")
        # Mesh positions are offsets from the mesh origin. Cuboid endpoints
        # are already in the parent frame and follow a different convention.
        local = vector(value, 3, f"mesh vertex {vertex!r}")
        point = parent.point(add(origin, apply(axes, local)))
        require(all(map(math.isfinite, point)), f"Mesh vertex {vertex!r} exceeds numeric range")
        precisions[vertex] = 64 * math.ulp(max(magnitude, *map(abs, local), *map(abs, point)))
        world[vertex] = point

    triangles, invalid_uvs = [], {}
    for side, face in faces.items():
        label = f"mesh face {side!r}"
        require(side and isinstance(face, dict), f"Invalid {label}")
        ids = face.get("vertices")
        require(isinstance(ids, list) and len(ids) in (3, 4), f"Expected a triangle or quad for {label}")
        require(all(isinstance(v, str) and v in world for v in ids), f"Unknown vertex in {label}")
        require(len(set(ids)) == len(ids), f"Repeated vertex in {label}")
        # Validate mappings independently. A broken UV must not hide a
        # geometrically valid triangle from the contact check.
        uv = face.get("uv")
        if (face.get("texture") is not None and face.get("texture") is not False) or uv:
            try:
                require(isinstance(uv, dict) and set(uv) == set(ids), f"Expected UVs for each vertex of {label}")
                for vertex in ids:
                    vector(uv[vertex], 2, f"UV at vertex {vertex!r}")
            except (ValueError, OverflowError) as error:
                invalid_uvs[side] = str(error)
        # Generic triangles use the first three keys. On an ordered quad
        # the second triangle shares the diagonal between keys 0 and 2.
        ids = mesh_face_order(ids, vertices)
        quad = tuple(world[v] for v in ids) if len(ids) == 4 else ()
        normals = []
        for i in range(1, len(ids) - 1):
            keys = ids[0], ids[i], ids[i + 1]
            points = tuple(world[v] for v in keys)
            precision = max(precisions[v] for v in keys)
            edge = subtract(points[1], points[0])
            other = subtract(points[2], points[0])
            normal = cross(edge, other)
            area = math.hypot(*normal)
            require(math.isfinite(area) and area > precision * max(math.hypot(*edge), math.hypot(*other)),
                    f"Degenerate or unmeasurable triangle in {label}")
            normals.append(tuple(value / area for value in normal))
            triangles.append(Triangle(side, keys, points, precision, quad))
        require(len(normals) == 1 or dot(*normals) > 0, f"Unsupported folded or unordered quad in {label}")

    used = {v for triangle in triangles for v in triangle.keys}
    low = tuple(min(world[v][axis] for v in used) for axis in range(3))
    high = tuple(max(world[v][axis] for v in used) for axis in range(3))
    half_sizes = scaled(subtract(high, low), 0.5)
    require(all(map(math.isfinite, half_sizes)), "Mesh bounds exceed numeric range")
    precision = max(triangle.precision for triangle in triangles)
    return Mesh(key, name, path, element, add(low, half_sizes), half_sizes, precision, tuple(triangles), invalid_uvs)


def issue(report, area, location, message):
    report["issues"].append({"area": area, "location": location, "message": str(message)})


class ElementIndex:
    """Resolve saved selectors before checking whether a part was measurable."""

    def __init__(self):
        self.parts = {}
        self.excluded = {}
        self.selectors = defaultdict(set)

    def register(self, key, name, path):
        for selector in (key, name, path):
            if selector is not None:
                self.selectors[selector].add(key)

    def select(self, selector):
        keys = self.selectors.get(selector)
        require(keys, f"Unknown element {selector!r}")
        require(len(keys) == 1, f"Ambiguous element {selector!r}. Use a unique path or UUID, "
                "or rename the conflicting parts")
        return self.measured(next(iter(keys)), selector)

    def measured(self, key, selector):
        if key in self.excluded:
            reason, detail = self.excluded[key]
            raise ValueError(f"Element {selector!r} ({key}) excluded ({reason}): {detail}")
        require(key in self.parts, f"Unknown element UUID {key!r}")
        return self.parts[key]


def visible_parts(model, report):
    elements = records(model.get("elements"), "elements")
    groups = records(model.get("groups", []), "groups")
    require(not (elements.keys() & groups.keys()), "Element and group UUIDs must be distinct")
    outliner = model.get("outliner")
    require(isinstance(outliner, list), "Missing or invalid outliner")
    index = ElementIndex()
    hidden, visited, failed_groups = [], set(), []

    def visit(node, hierarchy, parent, visible, failure=None):
        is_group = isinstance(node, dict)
        key = node.get("uuid") if is_group else node
        require(isinstance(key, str) and key, "Invalid node UUID in outliner")
        entries = groups if is_group else elements
        require(key in entries, f"Unresolved outliner {'group' if is_group else 'element'} {key}")
        require(key not in visited, f"Duplicate outliner node {key}")
        visited.add(key)
        entry = entries[key]
        name = entry.get("name") or key
        require(isinstance(name, str), f"Invalid name for outliner node {key}")
        path = "/".join((*hierarchy, name))
        visible = visible and entry.get("visibility", True) is not False
        if is_group:
            children = node.get("children", [])
            require(isinstance(children, list), f"Invalid children of {path}")
            if visible and failure is None:
                try:
                    require(vector(entry.get("scale", ONES), 3, "group scale") == ONES, "Scaled groups are unsupported")
                    pivot = vector(entry.get("origin", ZERO), 3, "group origin")
                    rotation = vector(entry.get("rotation", ZERO), 3, "group rotation")
                    parent = parent.about(pivot, rotation_axes(rotation))
                    require(all(map(math.isfinite, parent.offset)), "Group transform exceeds numeric range")
                except (ValueError, OverflowError) as error:
                    issue(report, "model", path, error)
                    failure = {"uuid": key, "path": path, "message": str(error), "skipped_elements": 0}
                    failed_groups.append(failure)
            for child in children:
                visit(child, (*hierarchy, name), parent, visible, failure)
            return

        index.register(key, name, path)
        if not visible:
            hidden.append({"uuid": key, "name": name, "path": path})
            index.excluded[key] = ("hidden", f"{path} is hidden in the saved outliner")
        elif failure is not None:
            failure["skipped_elements"] += 1
            detail = f"parent group {failure['path']} ({failure['uuid']}): {failure['message']}"
            index.excluded[key] = ("group_transform", detail)
        else:
            try:
                reader = saved_mesh if entry.get("type") == "mesh" else saved_cube
                index.parts[key] = reader(key, name, path, entry, parent)
            except (ValueError, OverflowError) as error:
                issue(report, "model", path, error)
                index.excluded[key] = ("unsupported_element", str(error))

    for node in outliner:
        visit(node, (), Transform(), True)
    for key in sorted((elements.keys() | groups.keys()) - visited):
        entry = elements[key] if key in elements else groups[key]
        name = str(entry.get("name") or key)
        message = f"Unresolved outliner placement for {key}"
        issue(report, "model", name, message)
        if key in elements:
            index.register(key, name, None)
            index.excluded[key] = ("unresolved_placement", message)
    if not index.parts:
        issue(report, "model", "elements", "No visible supported cuboids or meshes to measure")
    reasons = Counter(reason for reason, _ in index.excluded.values())
    counts = {"total": len(elements), "measured": len(index.parts), "hidden": reasons["hidden"],
              "group_transform": reasons["group_transform"], "unsupported_element": reasons["unsupported_element"],
              "unresolved_placement": reasons["unresolved_placement"]}
    report["scope"].update(hidden_parts=len(hidden), unsupported_elements=len(index.excluded) - len(hidden),
                           element_counts=counts, failed_groups=failed_groups)
    mesh_ids = {key for key, element in elements.items() if element.get("type") == "mesh"}
    if mesh_ids:
        valid = [part for part in index.parts.values() if isinstance(part, Mesh)]
        report["scope"]["mesh_coverage"] = {
            "elements": len(mesh_ids), "hidden": sum(entry["uuid"] in mesh_ids for entry in hidden),
            "geometry_valid": len(valid), "faces": sum(len(mesh.source["faces"]) for mesh in valid),
            "triangles": sum(len(mesh.triangles) for mesh in valid),
            "contact_triangles": None, "density_triangles": None, "density_faces": None, "unassigned_faces": None,
        }
    return index, hidden


def relative_edge_axes(a, b):
    # Form cross products before a common rotation can round nearly
    # parallel edges to the same direction. A single Euler rotation and
    # three nested rotations may reach the same frame at different depths.
    if not a.rotations or not b.rotations:
        return None, a.axes, b.axes
    depth = {frame: i for i, (_, frame) in enumerate(a.rotations, 1)}
    shared = [(depth[frame] + j, frame, depth[frame], j)
              for j, (_, frame) in enumerate(b.rotations, 1) if frame in depth]
    if not shared:
        return None, a.axes, b.axes

    def relative(cube, start):
        axes = BASIS
        for local, _ in cube.rotations[start:]:
            axes = tuple(apply(axes, axis) for axis in local)
        return axes

    # Prefer the shortest remaining chains, breaking ties symmetrically.
    _, frame, i, j = max(shared)
    return frame, relative(a, i), relative(b, j)


def separating_axes(a, b):
    faces = (*a.axes, *b.axes)
    common, edges_a, edges_b = relative_edge_axes(a, b)
    axes = list(faces)
    for edge_a in edges_a:
        for edge_b in edges_b:
            # With one exactly shared direction all cross axes duplicate
            # face axes. Normalizing a near-zero duplicate can distort it.
            if edge_a == edge_b or edge_a == scaled(edge_b, -1):
                return faces
            # Twice the cross product, with less cancellation for nearly
            # parallel (or antiparallel) edges.
            axis = cross(subtract(edge_a, edge_b), add(edge_a, edge_b))
            length = math.hypot(*axis)
            if length > 2 * ANGLE_PRECISION:
                axis = scaled(axis, 1 / length)
                axes.append(apply(common, axis) if common else axis)
    return axes


def separating_axis(a, b, delta, epsilon):
    axes = separating_axes(a, b)
    largest, normal = -math.inf, axes[0]
    supports = []
    for axis in axes:
        projected = dot(delta, axis)
        gap = abs(projected) - (a.radius(axis) + b.radius(axis))
        if abs(gap) <= epsilon:
            supports.append(axis if projected >= 0 else scaled(axis, -1))
        if gap > largest:
            largest = gap
            normal = axis if projected >= 0 else scaled(axis, -1)
    return largest, normal, supports


def section_kind(a, b, delta, normal, plane_offset, epsilon, *, supports=()):
    # Intersect the cuboids' half-spaces in the contact plane. Counting
    # independent directions in the section also detects vertex-on-face and
    # edge-on-face contact when the SAT has only one touching axis.
    horizontal = cross(normal, min(BASIS, key=lambda axis: abs(dot(normal, axis))))
    horizontal = scaled(horizontal, 1 / math.hypot(*horizontal))
    vertical = cross(normal, horizontal)
    plane_center = scaled(normal, plane_offset)
    limits = []
    for box, relative_center, side in ((a, ZERO, 1), (b, delta, -1)):
        offset = subtract(relative_center, plane_center)
        if supports:
            # A supporting plane fixes every non-tangent coordinate at an
            # extremum. The plane itself supplies the most normal coordinate.
            # Re-cutting that face would amplify roundoff at shallow angles.
            dominant = max(box.axes, key=lambda axis: abs(dot(axis, normal)))
        for axis, size in zip(box.axes, box.half_sizes):
            center = dot(axis, offset)
            if supports:
                if axis == dominant:
                    continue
                # Include edge-cross-edge supports even when a face has
                # the same gap. Crossed edges can meet at only one point.
                projection = max((dot(axis, direction) for direction in supports), key=abs)
                if abs(projection) > ANGLE_PRECISION:
                    center += side * math.copysign(size, projection)
                    size = 0.0
            for sign in (-1, 1):
                limits.append((sign * dot(axis, horizontal), sign * dot(axis, vertical), size + sign * center))
    points = []
    for (x, y, limit), (u, v, other_limit) in combinations(limits, 2):
        det = x * v - y * u
        if abs(det) <= ANGLE_PRECISION:
            continue
        # Recover one coordinate on the original line to avoid dividing
        # both coordinates by the small determinant of nearly parallel cuts.
        if abs(x) >= abs(y):
            t = (x * other_limit - limit * u) / det
            s = (limit - y * t) / x
        else:
            s = (limit * v - y * other_limit) / det
            t = (limit - x * s) / y
        if all(p * s + q * t <= bound + epsilon for p, q, bound in limits):
            points.append((s, t))
    if not points:
        return "uncertain_contact"
    start = points[0]
    furthest = max((subtract(point, start) for point in points), key=lambda point: math.hypot(*point))
    length = math.hypot(*furthest)
    if length <= 4 * epsilon:
        return "point_contact"
    perpendicular = (-furthest[1] / length, furthest[0] / length)
    if any(abs(dot(subtract(point, start), perpendicular)) > 4 * epsilon for point in points):
        return "surface_contact"
    return "edge_contact"


def triangle_frame(points):
    def unit(v):
        length = math.hypot(*v)
        require(0 < length < math.inf, "Triangle direction exceeds numeric precision")
        return tuple(x / length for x in v)

    sides = tuple(subtract(q, p) for p, q in zip(points, points[1:] + points[:1]))
    edges = tuple(map(unit, sides))
    longest = max(range(3), key=lambda i: math.hypot(*sides[i]))
    base = edges[longest]
    normal = unit(cross(base, edges[(longest + 1) % 3]))
    # Keep the longest edge in the plane, even on a thin sliver.
    return edges, unit(cross(base, cross(normal, base)))


def clip_polygon(points, axis, limit, epsilon):
    """Clip a convex polygon to dot(point, axis) <= limit, retaining boundary points."""
    result = []
    previous = points[-1]
    start = dot(previous, axis) - limit
    for current in points:
        end = dot(current, axis) - limit
        if (start < -epsilon and end > epsilon) or (end < -epsilon and start > epsilon):
            result.append(add(previous, scaled(subtract(current, previous), start / (start - end))))
        if end <= epsilon:
            result.append(current)
        previous, start = current, end
    return result


def coplanar_contact(points, other, normal, epsilon):
    """Use in-plane axes so a very thin coplanar overlap survives rotation."""
    kind = "surface_contact"
    best, witness = epsilon, ZERO
    for triangle, target, sign in ((points, other, 1), (other, points, -1)):
        for i, p in enumerate(triangle):
            q, r = triangle[(i + 1) % 3], triangle[(i + 2) % 3]
            length = math.dist(p, q)
            require(0 < length < math.inf, "Triangle edge exceeds numeric precision")
            edge = tuple(x / length for x in subtract(q, p))
            axis = cross(edge, normal)
            if dot(axis, subtract(r, p)) > 0:
                axis = scaled(axis, -1)
            relative = [subtract(vertex, p) for vertex in target]
            distances = [dot(axis, v) for v in relative]
            gap = min(distances)
            if gap > best:
                best, witness = gap, scaled(axis, sign)
            elif abs(gap) <= epsilon:
                support = [dot(edge, v) for v, h in zip(relative, distances) if h <= epsilon]
                extent = min(length, max(support)) - max(0, min(support))
                if extent <= 4 * epsilon:
                    kind = "point_contact"
                elif kind == "surface_contact":
                    kind = "edge_contact"
    if witness != ZERO:
        return "separated", best, witness
    return kind, 0.0, ZERO


def triangle_contact(triangle, target, epsilon):
    """Intersect one triangle with a box or another triangle, in a nearby frame."""
    box = isinstance(target, Cuboid)
    points = triangle.points
    other = target if box else target.points
    if not box:
        def altitude(triangle):
            u, v = subtract(triangle[1], triangle[0]), subtract(triangle[2], triangle[0])
            return math.hypot(*cross(u, v)) / max(math.hypot(*u), math.hypot(*v), math.dist(*triangle[1:]))

        # Use the better-conditioned triangle to define the clipping planes.
        if altitude(points) > altitude(other):
            kind, gap, axis = triangle_contact(target, triangle, epsilon)
            return kind, gap, scaled(axis, -1)
    origin = other.center if box else other[0]
    points = tuple(subtract(p, origin) for p in points)
    if box:
        other_edges = other.axes
        cuts = [(scaled(axis, sign), size) for axis, size in zip(other.axes, other.half_sizes)
                for sign in (-1, 1)]
    else:
        other = tuple(subtract(p, origin) for p in other)
        other_edges, normal = triangle_frame(other)
        if all(abs(dot(p, normal)) <= epsilon for p in points):
            return coplanar_contact(points, other, normal, epsilon)
        # A zero-thickness triangle lies in its plane and inside all three edges.
        cuts = [(normal, 0), (scaled(normal, -1), 0)]
        for edge, p in zip(other_edges, other):
            outward = cross(edge, normal)
            cuts.append((outward, dot(outward, p)))

    section = points
    for axis, limit in cuts:
        section = clip_polygon(section, axis, limit, epsilon)
        if not section:
            break
    if section:
        offsets = [subtract(p, section[0]) for p in section]
        longest = max(offsets, key=lambda v: math.hypot(*v))
        length = math.hypot(*longest)
        if length <= 4 * epsilon:
            return "point_contact", 0.0, ZERO
        direction = tuple(x / length for x in longest)
        if any(math.hypot(*cross(v, direction)) > 4 * epsilon for v in offsets):
            return "surface_contact", 0.0, ZERO
        if not box:
            def straddles(vertices, quad, axis, offset):
                heights = [dot(p, axis) - offset for p in vertices]
                if min(heights) < -epsilon and max(heights) > epsilon:
                    return True
                if not quad:
                    return False
                # The shared diagonal lies inside the saved quad. If it
                # coincides with the cut, check both sides of that diagonal.
                a, b, c, d = (dot(subtract(p, origin), axis) - offset for p in quad)
                return max(abs(a), abs(c)) <= epsilon and min(b, d) < -epsilon and max(b, d) > epsilon

            _, first = triangle_frame(points)
            if straddles(points, triangle.quad, normal, 0) and straddles(other, target.quad, first, dot(first, points[0])):
                return "crossing", 0.0, ZERO
        return "edge_contact", 0.0, ZERO

    # For a separation witness test face normals and edge cross products.
    edges, first = triangle_frame(points)
    axes = [first, *other_edges] if box else [first, normal]
    axes.extend(cross(e, f) for e in edges for f in other_edges)
    best, witness = epsilon, ZERO
    for axis in axes:
        length = math.hypot(*axis)
        if length <= ANGLE_PRECISION:
            continue
        axis = scaled(axis, 1 / length)
        a = [dot(p, axis) for p in points]
        if box:
            high = other.radius(axis)
            low = -high
        else:
            b = [dot(p, axis) for p in other]
            low, high = min(b), max(b)
        if low - max(a) > best:
            best, witness = low - max(a), axis
        if min(a) - high > best:
            best, witness = min(a) - high, scaled(axis, -1)
    if witness == ZERO:
        return "uncertain_contact", 0.0, ZERO
    require(math.isfinite(best), "Triangle projection exceeds numeric range")
    return "separated", best, witness


def contact_pieces(shape):
    if isinstance(shape, Cuboid):
        radius = tuple(shape.radius(axis) for axis in BASIS)
        yield shape, subtract(shape.center, radius), add(shape.center, radius)
    else:
        for triangle in shape.triangles:
            yield triangle, tuple(map(min, zip(*triangle.points))), tuple(map(max, zip(*triangle.points)))


def mesh_contact(a, b):
    # Fix the clipping order and tie breaks even when --pair is reversed.
    if isinstance(a, Cuboid) or (not isinstance(b, Cuboid) and a.uuid > b.uuid):
        kind, gap, axis = mesh_contact(b, a)
        return kind, gap, scaled(axis, -1)
    rank = ("separated", "point_contact", "edge_contact", "uncertain_contact", "surface_contact", "crossing")
    best = ("separated", math.inf, ZERO)
    for (triangle, lo, hi), (other, low, high) in product(contact_pieces(a), contact_pieces(b)):
        epsilon = max(triangle.precision, other.precision)
        # A positive bound on any world axis already rules this pair out.
        gaps = (low[0] - hi[0], low[1] - hi[1], low[2] - hi[2],
                lo[0] - high[0], lo[1] - high[1], lo[2] - high[2])
        gap = max(gaps)
        if gap > epsilon:
            if gap < best[1]:
                index = gaps.index(gap)
                best = ("separated", gap, scaled(BASIS[index % 3], 1 if index < 3 else -1))
            continue
        hit = triangle_contact(triangle, other, epsilon)
        if hit[0] == "crossing" or (hit[0] == "surface_contact" and isinstance(b, Cuboid)):
            return hit
        if rank.index(hit[0]) > rank.index(best[0]) or hit[1] < best[1]:
            best = hit
    require(math.isfinite(best[1]), "Mesh distance exceeds numeric range")
    return best


def contact(a, b):
    if isinstance(a, Mesh) or isinstance(b, Mesh):
        return mesh_contact(a, b)
    delta = subtract(b.center, a.center)
    require(all(map(math.isfinite, delta)), "Distance between transformed cuboids exceeds numeric range")
    epsilon = max(a.precision, b.precision)
    gap, normal, supports = separating_axis(a, b, delta, epsilon)
    require(math.isfinite(gap), "Cuboid projection exceeds numeric range")
    if gap > epsilon:
        return "separated", gap, normal
    if gap < -epsilon:
        # A plane or line can lie inside a solid without sharing volume.
        for box, center in ((a, ZERO), (b, delta)):
            for axis, size in zip(box.axes, box.half_sizes):
                if size == 0:
                    return section_kind(a, b, delta, axis, dot(axis, center), epsilon), 0.0, axis
        return "volume_overlap", 0.0, normal
    plane = a.radius(normal) + gap / 2
    return section_kind(a, b, delta, normal, plane, epsilon, supports=supports), 0.0, normal


def pair_result(a, b, measurement):
    kind, gap, axis = measurement
    result = {"elements": [a.identity(), b.identity()], "relation": kind, "axis_gap_model_units": gap}
    if kind == "separated":
        if isinstance(a, Mesh) or isinstance(b, Mesh):
            # A nonconvex mesh need not admit a single separating plane.
            result["primitive_separating_axis"] = axis
        else:
            result["separating_axis"] = axis
    return result


def measure_geometry(index, hidden, pairs, report):
    parts = list(index.parts.values())
    parent = list(range(len(parts)))
    radii = [tuple(part.radius(axis) for axis in BASIS) for part in parts]

    def root(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    weak_contacts = []
    for i, j in combinations(range(len(parts)), 2):
        a, b = parts[i], parts[j]
        epsilon = max(a.precision, b.precision)
        delta = subtract(b.center, a.center)
        if any(abs(d) > ra + rb + epsilon for d, ra, rb in zip(delta, radii[i], radii[j])):
            continue
        measurement = contact(a, b)
        kind = measurement[0]
        if kind in ("surface_contact", "volume_overlap", "crossing"):
            parent[root(j)] = root(i)
        elif kind != "separated":
            weak_contacts.append(pair_result(a, b, measurement))
            if kind == "uncertain_contact":
                issue(report, "geometry", f"{a.path} / {b.path}", "Could not resolve near-contact geometry at floating-point precision")

    members = defaultdict(list)
    for i in range(len(parts)):
        members[root(i)].append(i)
    components = list(members.values())
    closest = {}
    for (a_id, a_indices), (b_id, b_indices) in combinations(enumerate(components), 2):
        for i, j in product(a_indices, b_indices):
            a, b = parts[i], parts[j]
            measurement = contact(a, b)
            gap = measurement[1]
            for source, destination in ((a_id, b_id), (b_id, a_id)):
                if source not in closest or gap < closest[source][0]:
                    closest[source] = gap, destination, pair_result(a, b, measurement)

    entries = []
    for component, indices in enumerate(components):
        entry = {"id": component + 1, "members": [parts[index].identity() for index in indices]}
        if component in closest:
            _, destination, witness = closest[component]
            entry["nearest_witness"] = {"component": destination + 1, **witness}
        entries.append(entry)

    requested = []
    for first, second in pairs:
        selected = []
        for selector in (first, second):
            try:
                selected.append(index.select(selector))
            except ValueError as error:
                issue(report, "geometry", "--pair", error)
        if len(selected) != 2:
            continue
        try:
            a, b = selected
            require(a.uuid != b.uuid, "A named pair requires two different elements")
            requested.append(pair_result(a, b, contact(a, b)))
        except ValueError as error:
            issue(report, "geometry", "--pair", error)
    result = {"components": entries, "edge_or_point_contacts": weak_contacts, "requested_pairs": requested,
              "hidden": hidden, "cuboids": sum(isinstance(part, Cuboid) for part in parts)}
    coverage = report["scope"].get("mesh_coverage")
    if coverage:
        result["meshes"] = coverage["geometry_valid"]
        coverage["contact_triangles"] = coverage["triangles"]
    return result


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
        require(width * height <= PNG_PIXEL_LIMIT, f"PNG exceeds the {PNG_PIXEL_LIMIT} pixel comparison limit")
    passes = ((0, 0, 1, 1),) if interlace == 0 else (
        (0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
        (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2),
    )
    scanlines = []
    for x, y, dx, dy in passes:
        if x < width and y < height:
            columns = (width - x + dx - 1) // dx
            rows = (height - y + dy - 1) // dy
            stride = 1 + (columns * PNG_CHANNELS[color] * depth + 7) // 8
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
    require(image.color in (0, 2) and len(alpha) == 2 * PNG_CHANNELS[image.color], "Invalid PNG transparency key")
    key = struct.unpack(f">{PNG_CHANNELS[image.color]}H", alpha)
    require(max(key) < 1 << image.depth, "PNG transparency key exceeds sample depth")
    return None, key


def pixel_digest(data):
    """Hash dimensions and unpremultiplied RGBA16 samples in display row order."""
    image = read_png(data, for_comparison=True)
    width, height = image.size
    channels = PNG_CHANNELS[image.color]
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


def package_path(value):
    """A portable path relative to the directory containing the model."""
    path = Path(value.replace("\\", "/"))
    require(path.parts and not path.anchor and not PureWindowsPath(value).anchor and ".." not in path.parts
            and ":" not in value, f"{value!r} must be relative to the package root")
    require(path.suffix.lower() == ".png", f"Expected a PNG file: {value!r}")
    return path


def read_bounded(root, relative, limit, option):
    # Check directory spelling on case-insensitive hosts too. Reject links
    # outside the root before descending into a directory or opening a file.
    path = root
    for part in relative.parts:
        names = {child.name for child in path.iterdir()}
        if part not in names:
            match = next((name for name in names if name.casefold() == part.casefold()), None)
            require(match is None, f"Case mismatch in {relative}: expected {match!r}, found {part!r}")
            raise ValueError(f"Missing file in allowed root {root}: {relative}")
        path = (path / part).resolve(strict=True)
        require(path.is_relative_to(root), f"{relative} resolves outside allowed root {root}")
    require(path.is_file(), f"Expected a regular file in {root}: {relative}")
    size = path.stat().st_size
    require(size <= limit, f"{relative} exceeds {option} ({limit} bytes)")
    with path.open("rb") as stream:
        data = stream.read(size + 1)
    require(len(data) == size, f"{relative} changed during validation")
    return data


@dataclass(frozen=True)
class Delivery:
    source_root: Path
    shared_roots: tuple[Path, ...]
    model_limit: int
    texture_limit: int

    def read_png(self, package, value):
        link = Path(value.replace("\\", "/"))
        if not link.anchor and not PureWindowsPath(value).anchor and ".." not in link.parts:
            relative = package_path(value)
            return read_bounded(package, relative, self.texture_limit, "--max-texture-bytes"), "package"
        # Only explicit shared roots may supply absolute or sibling links.
        # Normalize lexically first so an arbitrary saved path is never probed.
        require(not value.replace("\\", "/").startswith("//") and ":" not in value[len(link.drive):]
                and (not link.drive or link.is_absolute()), f"Outside allowed roots: {value!r}")
        candidate = Path(os.path.abspath(self.source_root / link))
        for root in self.shared_roots:
            if candidate.is_relative_to(root):
                require(candidate.parts[:len(root.parts)] == root.parts,
                        f"Case mismatch for shared root {root} in {value!r}")
                relative = package_path(candidate.relative_to(root).as_posix())
                return read_bounded(root, relative, self.texture_limit, "--max-texture-bytes"), "shared"
        raise ValueError(f"{value!r} is outside the package root and configured --shared-root directories")


def embedded_png(source, delivery):
    prefix = "data:image/png;base64,"
    require(isinstance(source, str) and source[:len(prefix)].lower() == prefix,
            "Embedded texture is not a PNG data URL")
    encoded = source[len(prefix):]
    if delivery:
        padding = 2 if encoded.endswith("==") else int(encoded.endswith("="))
        decoded_size = len(encoded) // 4 * 3 - padding
        require(len(encoded) % 4 == 0, "Invalid base64 length for embedded PNG")
        require(decoded_size <= delivery.texture_limit,
                f"Embedded PNG exceeds --max-texture-bytes ({delivery.texture_limit} bytes)")
    return base64.b64decode(encoded, validate=True)


def image_source(entry, model_path, backup, delivery):
    failed_links = []
    for field in ("relative_path", "path"):
        value = entry.get(field)
        if value and not (field == "path" and backup):
            require(isinstance(value, str), f"Invalid texture {field}")
            try:
                if delivery:
                    data, origin = delivery.read_png(model_path.parent, value)
                else:
                    data = (model_path.parent / value.replace("\\", "/")).read_bytes()
            except (OSError, ValueError, RuntimeError) as error:
                failed_links.append({"path": value, "error": getattr(error, "strerror", None) or str(error)})
            else:
                result = {"measurement_source": "linked", "linked_png": value, "unavailable_links": failed_links}
                if delivery:
                    result["origin"] = origin
                return data, result
    source = entry.get("source")
    if source:
        return embedded_png(source, delivery), {"measurement_source": "embedded", "embedded_png": True,
                                                "unavailable_links": failed_links}
    details = ", ".join(f"{link['path']}: {link['error']}" for link in failed_links)
    raise ValueError(f"No linked or embedded PNG resolves from the saved texture{f' ({details})' if details else ''}")


def measure_texture(entry, model, model_path, delivery, *, pixel_cache=None):
    require(isinstance(entry, dict), "Invalid texture record")
    require(not entry.get("layers_enabled"), "Editable texture layers are unsupported")
    resolution = model.get("resolution", {})
    require(isinstance(resolution, dict), "Invalid project UV resolution")
    logical_width = number(entry.get("uv_width", resolution.get("width", 16)), "texture UV width")
    logical_height = number(entry.get("uv_height", resolution.get("height", 16)), "texture UV height")
    require(logical_width > 0 and logical_height > 0, "Texture UV dimensions must be positive")
    wrap = entry.get("wrap_mode", "limited")
    require(wrap in ("limited", "repeat", "clamp"), f"Unsupported wrap mode {wrap!r}")
    data, source = image_source(entry, model_path, model["meta"].get("backup"), delivery)
    width, height = png_size(data)
    saved = entry.get("source")
    if "linked_png" in source and isinstance(saved, str) and saved[:5].lower() == "data:":
        try:
            embedded = embedded_png(saved, delivery)
        except ValueError as error:
            source["source_comparison"] = {"status": "unverified", "error": str(error)}
        else:
            source["source_comparison"] = compare_png(data, embedded, linked_size=(width, height), pixel_cache=pixel_cache)
    # Generic models use the per-texture UV aspect and infer vertical frames.
    frames = max(1, math.ceil((logical_width / logical_height) / (width / height) - 0.05))
    return {"name": entry.get("name"), "png_size": (width, height), "uv_size": (logical_width, logical_height),
            "frame_count": frames, "frame_height": height / frames, "wrap_mode": wrap, **source}


def texture_slot(reference, textures):
    if isinstance(reference, str):
        if reference.isascii() and reference.isdecimal() and len(reference) <= len(str(len(textures))):
            index = int(reference)
            if str(index) == reference and index < len(textures):
                return index
        matches = [index for index, entry in enumerate(textures) if isinstance(entry, dict) and entry.get("uuid") == reference]
        require(len(matches) == 1, f"Unresolved or ambiguous texture reference {reference!r}")
        return matches[0]
    require(type(reference) is int and 0 <= reference < len(textures), f"Unresolved texture reference {reference!r}")
    return reference


def box_uv_mappings(cube, textures):
    """Expand a Generic Box UV net while keeping each saved face's metadata."""
    source = cube.source
    start = vector(source["from"], 3, "from")
    stop = vector(source["to"], 3, "to")
    offset_u, offset_v = vector(source.get("uv_offset", (0, 0)), 2, "Box UV offset")
    # Blockbench 5.2.4 floors signed edit spans with an epsilon before
    # expanding the net. Density still uses the transformed physical lengths.
    x, y, z = (float(math.floor(span + 1e-7)) for span in subtract(stop, start))
    sections = {
        "east": (0, z, z, y),
        "west": (z + x, z, z, y),
        "up": (z + x, z, -x, -z),
        "down": (z + 2 * x, 0, -x, z),
        "south": (2 * z + x, z, x, y),
        "north": (z, z, x, y),
    }
    mirrored = source.get("mirror_uv") is True
    if mirrored:
        sections["east"], sections["west"] = sections["west"], sections["east"]

    saved = source.get("faces")
    if saved is None:
        # A cube without face records uses the default texture on reopen.
        default_slot = 0 if textures else None
        if len(textures) > 1 and any(isinstance(t, dict) and t.get("render_mode") == "layered" for t in textures):
            default_slot = next((i for i in range(len(textures) - 1, -1, -1)
                                 if isinstance(textures[i], dict) and textures[i].get("visible") is not False), None)
        saved = {side: {"texture": default_slot} for side in sections}
    else:
        require(isinstance(saved, dict) and all(isinstance(saved.get(side), dict) for side in sections),
                "Expected all six face records when a Box UV cube saves face metadata")

    expanded = {}
    for side, (left, top, width, height) in sections.items():
        right = left + width
        if mirrored:
            left, right = right, left
        expanded[side] = {**saved[side], "uv": (left + offset_u, top + offset_v,
                                                right + offset_u, top + height + offset_v)}
    return expanded


def check_uv_range(left, top, right, bottom, texture):
    logical_width, logical_height = texture["uv_size"]
    outside_u = min(left, right) < -8 * math.ulp(logical_width) or max(left, right) > logical_width + 8 * math.ulp(logical_width)
    outside_v = min(top, bottom) < -8 * math.ulp(logical_height) or max(top, bottom) > logical_height + 8 * math.ulp(logical_height)
    if outside_u or outside_v:
        require(texture["wrap_mode"] == "repeat", "UV leaves a clamped texture; density is not uniform across this face")
        require(not outside_v or texture["frame_count"] == 1, "UV crosses a flipbook frame boundary")


def texture_density(cube, side, face, texture):
    left, top, right, bottom = vector(face.get("uv"), 4, "UV rectangle")
    rotation = number(face.get("rotation", 0), "UV rotation")
    require(rotation in (0, 90, 180, 270), f"Unsupported UV rotation {rotation:g}")
    check_uv_range(left, top, right, bottom, texture)
    logical_width, logical_height = texture["uv_size"]
    u_axis, v_axis = FACE_AXES[side]
    if rotation in (90, 270):
        u_axis, v_axis = v_axis, u_axis
    model_size = (2 * cube.half_sizes[u_axis], 2 * cube.half_sizes[v_axis])
    texel_size = (abs(right - left) * texture["png_size"][0] / logical_width,
                  abs(bottom - top) * texture["frame_height"] / logical_height)
    u, v = (pixels / size for pixels, size in zip(texel_size, model_size))
    ratio = max(u, v) / min(u, v) if min(u, v) > 0 else None
    require(all(map(math.isfinite, (*model_size, *texel_size, u, v))) and (ratio is None or math.isfinite(ratio)),
            "UV density exceeds numeric range")
    return {"side": side, "local_side": cube.local_side(side), "uv": (left, top, right, bottom), "rotation": rotation,
            "model_axes_for_uv": ("XYZ"[u_axis], "XYZ"[v_axis]), "model_units_for_uv": model_size,
            "texel_span_uv": texel_size, "texels_per_model_unit_uv": (u, v),
            "anisotropy": ratio, "collapsed_uv": min(u, v) == 0}


def density_exceptions(index, selectors, report):
    exceptions = []
    for selector in selectors:
        try:
            if isinstance(selector, str):
                # A saved name can contain slashes, including a literal /north.
                matches = {(key, None) for key in index.selectors.get(selector, ())}
                element, slash, side = selector.rpartition("/")
                if slash:
                    for key in index.selectors.get(element, ()):
                        part = index.parts.get(key)
                        if side in FACE_AXES or isinstance(part, Mesh) and side in part.source["faces"]:
                            matches.add((key, side))
                require(matches, f"Unknown element or face {selector!r}")
                require(len(matches) == 1, f"Ambiguous density selector {selector!r}. "
                        "Use --allow-density-part UUID or --allow-density-face UUID SIDE")
                key, side = matches.pop()
            else:
                key, side = selector
            index.measured(key, selector)
            exceptions.append({"selector": selector, "uuid": key, "side": side, "matched_faces": []})
        except ValueError as error:
            issue(report, "density", "--allow-density", error)
    return exceptions


def density_roundoff(value, start, end):
    # For a short span far from zero, the endpoint rounding can dominate
    # the conversion error. Propagate it separately from the chosen band.
    span = abs(end - start)
    rounding = 8 * math.ulp(value)
    if span:
        rounding += value * ((math.ulp(start) + math.ulp(end)) / span / 2)
    return rounding


def compare_density(value, start, end, minimum, maximum):
    rounding = density_roundoff(value, start, end)
    if value < minimum and (value == 0 or minimum - value > rounding):
        return "sparse"
    if value > maximum and value - maximum > rounding:
        return "dense"
    return "in_range"


def show_anisotropy(face):
    if face["collapsed_uv"]:
        return True
    u, v = face["texels_per_model_unit_uv"]
    left, top, right, bottom = face["uv"]
    # Allow for rounded UV endpoints and tiny differences in saved model
    # spans. This only filters the untargeted summary, never measurements.
    uncertainty = density_roundoff(u, left, right) + density_roundoff(v, top, bottom)
    return abs(u - v) > max(uncertainty, 1e-12 * max(u, v))


def triangle_density(triangle, face, texture):
    uv = tuple(vector(face["uv"][key], 2, "mesh UV") for key in triangle.keys)
    u, v = zip(*uv)
    check_uv_range(min(u), min(v), max(u), max(v), texture)
    width, height = texture["uv_size"]
    sx, sy = texture["png_size"][0] / width, texture["frame_height"] / height
    a, b, c = triangle.points
    first, second = subtract(b, a), subtract(c, a)
    area = math.hypot(*cross(first, second))
    du1, du2 = (u[1] - u[0]) * sx, (u[2] - u[0]) * sx
    dv1, dv2 = (v[1] - v[0]) * sy, (v[2] - v[0]) * sy

    # The gradient along each texture coordinate is a vector in the triangle
    # plane. Its magnitude is invariant under rigid rotations and UV flips.
    def gradient(d1, d2):
        return math.hypot(*subtract(scaled(second, d1), scaled(first, d2))) / area

    densities = gradient(du1, du2), gradient(dv1, dv2)
    texel_area = abs(du1 * dv2 - du2 * dv1)
    area_density = math.sqrt(texel_area / area)
    require(all(map(math.isfinite, (*densities, texel_area, area_density))), "Mesh UV density exceeds numeric range")
    return {"face": triangle.face, "vertices": triangle.keys, "uv": uv, "model_area": area / 2,
            "texel_area": texel_area / 2, "texels_per_model_unit_uv": densities,
            "area_density": area_density, "collapsed_uv": texel_area == 0}


def mesh_density(meshes, textures, load_texture, matches, band, report):
    triangles = []
    measured_faces = unassigned = 0
    for mesh in meshes:
        groups = defaultdict(list)
        for triangle in mesh.triangles:
            groups[triangle.face].append(triangle)
        for side, group in groups.items():
            location = f"{mesh.path}/{side}"
            if side in mesh.invalid_uvs:
                issue(report, "density", location, mesh.invalid_uvs[side])
                continue
            face = mesh.source["faces"][side]
            reference = face.get("texture")
            if reference is None or reference is False:
                unassigned += 1
                continue
            try:
                slot = texture_slot(reference, textures)
                texture = load_texture(slot)
                require("error" not in texture, f"Texture {slot}: {texture.get('error')}")
                records = [triangle_density(triangle, face, texture) for triangle in group]
            except (ValueError, OverflowError) as error:
                issue(report, "density", location, error)
                continue
            measured_faces += 1
            matched = match_exceptions(mesh.uuid, side, matches)
            for item in records:
                item.update(element=mesh.identity(), texture_slot=slot, target_exception=matched)
                if band is not None:
                    item["target_comparison_uv"] = tuple(
                        compare_density(value, min(coords), max(coords), *band)
                        for value, coords in zip(item["texels_per_model_unit_uv"], zip(*item["uv"]))
                    )
                triangles.append(item)
    report["scope"]["mesh_coverage"].update(density_triangles=len(triangles), density_faces=measured_faces,
                                            unassigned_faces=unassigned)
    outside = [t for t in triangles if any(state != "in_range" for state in t.get("target_comparison_uv", ()))]
    declared = sum(t["target_exception"] for t in outside)
    return {"triangles": triangles, "summary_uv": density_statistics(triangles),
            "collapsed_uv_triangles": sum(t["collapsed_uv"] for t in triangles),
            "triangles_outside_target": len(outside) - declared, "exceptions_outside_target": declared}


def match_exceptions(uuid, side, matches):
    matched = False
    for key in ((uuid, None), (uuid, side)):
        for entry in matches.get(key, ()):
            entry["matched_faces"].append(side)
            matched = True
    return matched


def density_statistics(faces):
    statistics_uv = []
    for values in zip(*(face["texels_per_model_unit_uv"] for face in faces)):
        # Adding two finite nonnegative densities can overflow. Average
        # the central values via their difference instead.
        ordered = sorted(values)
        low, high = ordered[(len(ordered) - 1) // 2], ordered[len(ordered) // 2]
        statistics_uv.append({"min": ordered[0], "median": low + (high - low) / 2, "max": ordered[-1]})
    return statistics_uv


def measure_density(index, model, model_path, target, tolerance, selectors, report, delivery):
    cubes = [part for part in index.parts.values() if isinstance(part, Cuboid)]
    textures = model.get("textures", [])
    require(isinstance(textures, list), "Expected an array for textures")
    exceptions = density_exceptions(index, selectors, report)
    matches = defaultdict(list)
    for entry in exceptions:
        matches[entry["uuid"], entry["side"]].append(entry)
    images, faces, pixel_cache = {}, [], {}
    skipped = Counter()

    def load_texture(slot):
        if slot not in images:
            try:
                images[slot] = measure_texture(textures[slot], model, model_path, delivery, pixel_cache=pixel_cache)
            except (ValueError, OSError, OverflowError, zlib.error) as error:
                images[slot] = {"error": str(error)}
            else:
                texture = images[slot]
                comparison = texture.get("source_comparison", {})
                if comparison.get("status") in ("different_pixels", "unverified"):
                    reason = (f"Could not compare PNGs ({comparison['error']})" if "error" in comparison
                              else "Linked and embedded PNG pixels differ")
                    issue(report, "density", f"textures[{slot}]",
                          f"{reason}. Measured linked PNG {texture['linked_png']!r}. Check both copies before delivery.")
        return images[slot]

    if delivery:
        for slot in range(len(textures)):
            texture = load_texture(slot)
            location = f"textures[{slot}]"
            if "error" in texture:
                issue(report, "delivery", location, texture["error"])
            elif texture.get("embedded_png") or texture["unavailable_links"]:
                failures = ", ".join(f"{link['path']}: {link['error']}" for link in texture["unavailable_links"])
                fallback = "embedded PNG" if texture.get("embedded_png") else texture["linked_png"]
                issue(report, "delivery", location,
                      f"Required external PNG unavailable ({failures or 'no link'}). Used {fallback}.")
    if target is not None:
        minimum, maximum = target * (1 - tolerance), target * (1 + tolerance)
    for cube in cubes:
        try:
            if cube.source.get("box_uv", model["meta"].get("box_uv", False)):
                mappings = box_uv_mappings(cube, textures)
            else:
                mappings = cube.source.get("faces")
                require(isinstance(mappings, dict), "Expected explicit cuboid face mappings")
        except (ValueError, OverflowError) as error:
            issue(report, "density", cube.path, error)
            continue
        for side, face in mappings.items():
            location = f"{cube.path}/{side}"
            if side not in FACE_AXES or not isinstance(face, dict):
                issue(report, "density", location, "Invalid cuboid face record")
                continue
            if any(cube.half_sizes[axis] == 0 for axis in FACE_AXES[side]):
                skipped["zero_area"] += 1
                continue
            reference = face.get("texture")
            if reference is None or reference is False:
                skipped["unmapped"] += 1
                continue
            try:
                slot = texture_slot(reference, textures)
                texture = load_texture(slot)
                require("error" not in texture, f"Texture {slot}: {texture.get('error')}")
                measured = texture_density(cube, side, face, texture)
            except (ValueError, OverflowError) as error:
                issue(report, "density", location, error)
                continue
            matched = match_exceptions(cube.uuid, side, matches)
            measured.update(element=cube.identity(), texture_slot=slot, target_exception=matched)
            if target is not None:
                uv = measured["uv"]
                measured["target_comparison_uv"] = tuple(
                    compare_density(value, start, end, minimum, maximum)
                    for value, start, end in zip(measured["texels_per_model_unit_uv"], uv[:2], uv[2:])
                )
            faces.append(measured)
    mesh_report = {}
    if "mesh_coverage" in report["scope"]:
        meshes = [part for part in index.parts.values() if isinstance(part, Mesh)]
        band = (minimum, maximum) if target is not None else None
        mesh_report["mesh"] = mesh_density(meshes, textures, load_texture, matches, band, report)
    for entry in exceptions:
        if not entry["matched_faces"]:
            issue(report, "density", "--allow-density",
                  f"No measured faces for {entry['selector']!r} (UUID {entry['uuid']}, {entry['side'] or 'all sides'})")

    statistics_uv = density_statistics(faces)
    outside = [face for face in faces if any(axis != "in_range" for axis in face.get("target_comparison_uv", ()))]
    unexpected = [face for face in outside if not face["target_exception"]]
    concentrations = Counter(face["element"]["uuid"] for face in unexpected)
    by_part = [{**cube.identity(), "faces_outside_target": concentrations[cube.uuid]} for cube in cubes if concentrations[cube.uuid]]
    by_part.sort(key=lambda entry: -entry["faces_outside_target"])
    report["scope"]["measured_faces"] = len(faces)
    report["scope"]["unassigned_faces"] = skipped["unmapped"]
    return {"target_texels_per_model_unit": target, "relative_tolerance": tolerance if target is not None else None,
            "textures_by_slot": images, "faces": faces, "summary_uv": statistics_uv,
            "skipped_faces": dict(skipped), "collapsed_uv_faces": sum(face["collapsed_uv"] for face in faces),
            "faces_outside_target": len(unexpected), "exceptions_outside_target": len(outside) - len(unexpected),
            "concentrations": by_part, "exceptions": exceptions, **mesh_report}


def empty_report(path):
    scope = {"pose": "static_saved_pose", "clips_evaluated": False, "saved_clips": None,
             "element_counts": None, "failed_groups": None,
             "hidden_parts": None, "unsupported_elements": None, "measured_faces": None, "unassigned_faces": None}
    return {"report_version": REPORT_VERSION, "model": str(path), "format_version": None, "model_format": None,
            "scope": scope, "geometry": None, "density": None, "issues": []}


def check_project_format(meta, report):
    version = report["format_version"] = meta.get("format_version")
    kind = report["model_format"] = meta.get("model_format")
    if not isinstance(version, str) or not re.fullmatch(r"(?:0|[1-9][0-9]*)\.[0-9]+(?:\.[0-9]+)?", version):
        issue(report, "model", "meta.format_version",
              "Malformed file version. Reopen the original in Blockbench and save a fresh copy with a numeric version such as '5.0'.")
    elif not version.startswith("5."):
        issue(report, "model", "meta.format_version",
              f"Unsupported file version {version!r}. Use a compatible checker or save a copy in file format 5.x.")
    if kind != "free":
        issue(report, "model", "meta.model_format",
              f"Unsupported project format {kind!r}. Check it in its native editor or convert a copy to Generic Model ('free').")


def validate_density_options(target, tolerance, exceptions):
    if target is not None:
        require(type(target) in (int, float) and 0 < target <= sys.float_info.max,
                "--target must be finite and positive")
    require(type(tolerance) in (int, float) and 0 <= tolerance < 1,
            "--relative-tolerance must be at least 0 and below 1")
    require(not exceptions or target is not None, "--allow-density requires --target")
    for selector in exceptions:
        if isinstance(selector, str):
            continue
        require(isinstance(selector, (tuple, list)) and len(selector) == 2 and isinstance(selector[0], str)
                and (selector[1] is None or isinstance(selector[1], str) and selector[1] in FACE_AXES),
                "Expected a density selector string or (UUID, face or None)")


def inspect_model(path, target=None, tolerance=0.2, pairs=(), exceptions=(), *, delivery=None):
    """Return a versioned report. Invalid density options raise ValueError before file access."""
    for items, label in ((exceptions, "density exceptions"), (pairs, "pairs")):
        require(isinstance(items, Iterable) and not isinstance(items, (str, bytes)),
                f"Pass {label} as a sequence of selectors")
    exceptions = tuple(exceptions)
    validate_density_options(target, tolerance, exceptions)
    pairs = tuple(pairs)
    for pair in pairs:
        require(isinstance(pair, (tuple, list)) and len(pair) == 2 and all(isinstance(s, str) for s in pair),
                "Each pair must contain two element selectors")
    path = Path(path)
    report = empty_report(path)
    try:
        if delivery:
            data = read_bounded(path.parent, Path(path.name), delivery.model_limit, "--max-model-bytes")
            model = json.loads(data.decode("utf-8-sig"))
        else:
            model = json.loads(path.read_text(encoding="utf-8-sig"))
        check_finite_numbers(model)
        require(isinstance(model, dict) and isinstance(model.get("meta"), dict), "Expected a .bbmodel project")
        clips = model.get("animations", [])
        if isinstance(clips, list):
            report["scope"]["saved_clips"] = len(clips)
        check_project_format(model["meta"], report)
        if report["issues"]:
            report["status"] = "incomplete"
            return report
        index, hidden = visible_parts(model, report)
    except (OSError, ValueError, OverflowError, RecursionError) as error:
        issue(report, "model", "project", error)
    else:
        try:
            report["geometry"] = measure_geometry(index, hidden, pairs, report)
        except (ValueError, OverflowError) as error:
            issue(report, "geometry", "project", error)
        try:
            report["density"] = measure_density(index, model, path, target, tolerance, exceptions, report, delivery)
        except (ValueError, OverflowError) as error:
            issue(report, "density", "project", error)
    report["status"] = "incomplete" if report["issues"] else "complete"
    return report


def inspect_delivery(args):
    report = empty_report(args.model)
    errors = []
    try:
        root = args.model.parent.resolve(strict=True)
        shared = tuple(path.resolve(strict=True) for path in args.shared_root)
        require(all(path.is_dir() for path in shared), "Each --shared-root must be a directory")
        delivery = Delivery(root, shared, args.max_model_bytes, args.max_texture_bytes)
        with tempfile.TemporaryDirectory() as folder:
            package = Path(folder).resolve()
            model = package / args.model.name
            model.write_bytes(read_bounded(root, Path(model.name), delivery.model_limit, "--max-model-bytes"))
            for value in args.include:
                try:
                    relative = package_path(value)
                    data = read_bounded(root, relative, delivery.texture_limit, "--max-texture-bytes")
                    destination = package / relative
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with destination.open("xb") as output:
                        output.write(data)
                except (OSError, ValueError, RuntimeError) as error:
                    errors.append({"area": "delivery", "location": value, "message": str(error)})
            report = inspect_model(model, args.target, args.relative_tolerance, args.pair, args.allow_density,
                                   delivery=delivery)
            report["model"] = str(args.model)
    except (OSError, ValueError, RuntimeError) as error:
        issue(report, "delivery", str(args.model), error)
    report["issues"][:0] = errors
    report["delivery"] = {"declared_pngs": args.include, "shared_roots": list(map(str, args.shared_root)),
                          "max_model_bytes": args.max_model_bytes, "max_texture_bytes": args.max_texture_bytes}
    report["status"] = "incomplete" if report["issues"] else "complete"
    return report


def pair_text(measurement):
    first, second = (entry["path"] for entry in measurement["elements"])
    relation = measurement["relation"].replace("_", " ")
    if measurement["axis_gap_model_units"]:
        relation += f", axis gap {measurement['axis_gap_model_units']:.5g} model units"
    return f"{first} / {second} ({relation})"


def print_summary(report):
    print(f"{report['model']} [{report['status']}]")
    if "delivery" in report:
        print("Delivery: relocated model and declared PNGs. External PNGs required for all texture slots.")
        for slot, texture in (report["density"] or {}).get("textures_by_slot", {}).items():
            if texture.get("origin") == "shared":
                print(f"  Texture {slot} uses a shared PNG: {texture['linked_png']}")
    scope = report["scope"]
    clip_count = scope["saved_clips"]
    print(f"Scope: static saved pose only. Saved clips not evaluated ({clip_count if clip_count is not None else 'unknown'}).")
    counts = scope["element_counts"]
    if counts and scope["unsupported_elements"]:
        print(f"  Of {counts['total']} elements, {counts['group_transform']} skipped under failed groups, "
              f"{counts['unsupported_element']} unsupported individually, {counts['unresolved_placement']} unplaced.")
        for failure in scope["failed_groups"][:5]:
            print(f"  {failure['path']} ({failure['uuid']}): {failure['skipped_elements']} visible descendants skipped.")
    geometry = report["geometry"]
    if geometry:
        components = sorted(geometry["components"], key=lambda entry: -len(entry["members"]))
        meshes = f" and {geometry['meshes']} meshes" if "meshes" in geometry else ""
        noun = "component" if len(components) == 1 else "components"
        print(f"Geometry: {geometry['cuboids']} visible cuboids{meshes} in {len(components)} {noun}; "
              f"{scope['hidden_parts']} hidden parts, {scope['unsupported_elements']} unsupported elements.")
        for component in components[:8]:
            paths = [member["path"] for member in component["members"]]
            extra = f" (+{len(paths) - 6} more)" if len(paths) > 6 else ""
            print(f"  {component['id']}. {', '.join(paths[:6])}{extra}")
            if "nearest_witness" in component:
                print(f"     Nearest witness: {pair_text(component['nearest_witness'])}")
        if len(components) > 8:
            print(f"  {len(components) - 8} additional components (see --json).")
        contacts = geometry["edge_or_point_contacts"]
        if contacts:
            print(f"  {len(contacts)} edge, point, or unresolved contacts (see --json).")
            for measurement in contacts[:3]:
                print(f"     {pair_text(measurement)}")
        for measurement in geometry["requested_pairs"]:
            print(f"  Requested pair: {pair_text(measurement)}")
    coverage = scope.get("mesh_coverage")
    if coverage:
        def count(value):
            return "unavailable" if value is None else str(value)

        print(f"Mesh coverage: {coverage['geometry_valid']} of {coverage['elements']} meshes validated "
              f"({coverage['hidden']} hidden). Of {coverage['triangles']} triangles, "
              f"contact {count(coverage['contact_triangles'])}, UV density {count(coverage['density_triangles'])}.")
    density = report["density"]
    if density:
        faces = density["faces"]
        label = "Cuboid UV density" if coverage else "UV density"
        print(f"{label}: {scope['measured_faces']} measured mapped faces, {scope['unassigned_faces']} unassigned faces, "
              f"{density['collapsed_uv_faces']} with collapsed UVs.")
        fallback_count = sum(bool(texture.get("unavailable_links")) for texture in density["textures_by_slot"].values())
        if fallback_count:
            print(f"  Used alternate saved PNG sources for {fallback_count} textures with unavailable links (see --json).")
        for slot, texture in density["textures_by_slot"].items():
            if texture.get("source_comparison", {}).get("status") == "same_pixels":
                print(f"  Texture {slot} has different PNG encodings with the same pixels. "
                      f"Measured linked PNG {texture['linked_png']!r}.")
        for axis, summary in zip("UV", density["summary_uv"]):
            print(f"  {axis}: {summary['min']} to {summary['max']} texels/model unit (median {summary['median']})")
        target = density["target_texels_per_model_unit"]
        if target is not None:
            fraction = density["relative_tolerance"]
            print(f"  Target {target} +/-{fraction * 100:.12g}%: {density['faces_outside_target']} faces outside range, "
                  f"{density['exceptions_outside_target']} outside range with declared exceptions.")
            for entry in density["exceptions"][:5]:
                sides = ", ".join(entry["matched_faces"]) or "no measured faces"
                print(f"     Exception for {entry['uuid']}: {sides}")
            if len(density["exceptions"]) > 5:
                print("     Additional density exceptions in --json.")
            for entry in density["concentrations"][:5]:
                print(f"     {entry['path']}: {entry['faces_outside_target']} faces outside range")
        ranked = [face for face in faces if not face["target_exception"]]
        if target is None:
            ranked.sort(key=lambda face: (face["collapsed_uv"], face["anisotropy"] or 0), reverse=True)
            ranked = [face for face in ranked if show_anisotropy(face)]
        else:
            ranked = [face for face in ranked if any(axis != "in_range" for axis in face["target_comparison_uv"])]
            ranked.sort(key=lambda face: max(abs(value - target) for value, result in
                                             zip(face["texels_per_model_unit_uv"], face["target_comparison_uv"])
                                             if result != "in_range"), reverse=True)
        for face in ranked[:5]:
            axes = []
            for index, (axis, value) in enumerate(zip("UV", face["texels_per_model_unit_uv"])):
                label = f"{axis}={value}"
                if target is not None:
                    result = face["target_comparison_uv"][index]
                    label += f" ({result}, delta {value - target:+.6g})"
                axes.append(label)
            print(f"     {face['element']['path']}/{face['side']}: {', '.join(axes)} texels/model unit")
        if coverage:
            mesh = density["mesh"]
            print(f"Mesh UV density: {coverage['density_faces']} of {coverage['faces']} faces measured, "
                  f"{coverage['unassigned_faces']} unassigned faces, {mesh['collapsed_uv_triangles']} triangles with collapsed UVs.")
            for axis, summary in zip("UV", mesh["summary_uv"]):
                print(f"  {axis}: {summary['min']:.6g} to {summary['max']:.6g} texels/model unit "
                      f"(median {summary['median']:.6g})")
            if target is not None:
                print(f"  {mesh['triangles_outside_target']} triangles outside range, "
                      f"{mesh['exceptions_outside_target']} outside range with declared exceptions.")
            shown = 0
            for triangle in mesh["triangles"]:
                outside = any(result != "in_range" for result in triangle.get("target_comparison_uv", ()))
                if not triangle["collapsed_uv"] and (not outside or triangle["target_exception"]):
                    continue
                u, v = triangle["texels_per_model_unit_uv"]
                reason = "collapsed UV" if triangle["collapsed_uv"] else "outside target"
                print(f"     {triangle['element']['path']}/{triangle['face']} {triangle['vertices']} "
                      f"({reason}): U={u:.6g}, V={v:.6g} texels/model unit")
                shown += 1
                if shown == 5:
                    break
    # Keep a requested part's diagnostic visible even in a large unsupported model.
    issues = sorted(report["issues"], key=lambda item: item["location"] not in ("--pair", "--allow-density"))
    for entry in issues[:10]:
        print(f"  {entry['area']} / {entry['location']}: {entry['message']}")
    if len(report["issues"]) > 10:
        print(f"  {len(report['issues']) - 10} additional issues (see --json).")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Measure cuboid and mesh contact and UV density in a saved Blockbench Generic v5 .bbmodel.",
        epilog="A component joins overlapping volume, positive-area contact or crossing mesh interiors. "
               "Axis gap is a model-unit lower bound. "
               "Findings require design interpretation. Exit 0 means measurements completed; exit 2 means incomplete coverage or invalid arguments.",
    )
    parser.add_argument("model", type=Path, help="saved .bbmodel file")
    parser.add_argument("--json", action="store_true", help="emit the full machine-readable report")
    parser.add_argument("--target", type=float, metavar="TEXELS_PER_UNIT", help="expected physical texels per model unit on both UV axes")
    parser.add_argument("--relative-tolerance", type=float, default=0.2, metavar="FRACTION", help="target comparison tolerance (default: 0.2)")
    parser.add_argument("--pair", action="append", default=[], nargs=2, metavar=("ELEMENT", "ELEMENT"),
                        help="measure a named pair; repeat as needed, with exact names, outliner paths, or UUIDs")
    parser.add_argument("--allow-density", action="append", default=[], metavar="ELEMENT_OR_FACE",
                        help="annotate an intentional target deviation by element selector or element/face; repeat as needed")
    parser.add_argument("--allow-density-part", action="append", default=[], metavar="UUID",
                        help="annotate all measured faces of this exact element UUID")
    parser.add_argument("--allow-density-face", action="append", default=[], nargs=2, metavar=("UUID", "SIDE"),
                        help="annotate one side of this exact element UUID")
    group = parser.add_argument_group("delivery validation")
    group.add_argument("--delivery", action="store_true", help="relocate the model with only the PNGs declared by --include")
    group.add_argument("--include", action="append", default=[], metavar="PNG", help="PNG relative to the model folder; repeat as needed")
    group.add_argument("--shared-root", action="append", type=Path, default=[], metavar="DIR",
                       help="also allow links to an existing shared asset directory; repeat as needed")
    group.add_argument("--max-model-bytes", type=int, help="delivery model input limit (default: 32 MiB)")
    group.add_argument("--max-texture-bytes", type=int, help="per-PNG delivery input limit (default: 16 MiB)")
    args = parser.parse_args(argv)
    args.allow_density.extend((key, None) for key in args.allow_density_part)
    args.allow_density.extend(args.allow_density_face)
    try:
        validate_density_options(args.target, args.relative_tolerance, args.allow_density)
    except ValueError as error:
        parser.error(str(error))
    if args.delivery:
        if args.max_model_bytes is None:
            args.max_model_bytes = MODEL_LIMIT
        if args.max_texture_bytes is None:
            args.max_texture_bytes = TEXTURE_LIMIT
        if min(args.max_model_bytes, args.max_texture_bytes) <= 0:
            parser.error("delivery byte limits must be positive")
        report = inspect_delivery(args)
    else:
        if args.include or args.shared_root or args.max_model_bytes is not None or args.max_texture_bytes is not None:
            parser.error("delivery file, shared root and size options require --delivery")
        report = inspect_model(args.model, args.target, args.relative_tolerance, args.pair, args.allow_density)
    if args.json:
        print(json.dumps(report, ensure_ascii=True, allow_nan=False, indent=2))
    else:
        print_summary(report)
    return 0 if report["status"] == "complete" else 2


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
