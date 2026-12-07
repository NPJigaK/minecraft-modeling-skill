"""Render the lantern comparison using the previous trial's saved-model reader."""
import argparse
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import readback as rb


def java_materials(jar):
    with zipfile.ZipFile(jar) as z:
        root = "assets/minecraft/"
        template = json.loads(z.read(root + "models/block/template_lantern.json"))
        def load_first_frame(name):
            with Image.open(io.BytesIO(z.read(root + "textures/block/" + name + ".png"))) as image:
                assert image.width == 16
                return np.asarray(image.convert("RGBA").crop((0, 0, 16, 16)))
        light = load_first_frame("lantern")
        wood = load_first_frame("oak_planks")
    tris, vertices = [], []
    for entry in template["elements"]:
        corners = np.where(rb.CORNERS, entry["to"], entry["from"]).astype(float)
        rot = entry.get("rotation")
        if rot:
            assert not rot.get("rescale")
            angles = [0., 0., 0.]
            angles["xyz".index(rot["axis"])] = rot["angle"]
            corners = (corners - rot["origin"]) @ rb.angles_matrix(angles, "Java").T + rot["origin"]
        vertices.extend(corners)
        for side, face in entry["faces"].items():
            u0, v0, u1, v1 = face["uv"]
            uv = np.array(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
            pts = corners[rb.FACE_CORNERS[side]]
            for ids in ([0, 3, 2], [0, 2, 1]):
                tris.append(rb.Triangle(pts[ids], uv[ids], light, entry.get("shade", True)))
    return (tris, np.array(vertices)), wood


def model(path):
    audit, triangles, points = rb.read_model(path)
    if audit["errors"]:
        raise ValueError(audit["errors"])
    return triangles, points


def pose(scene, yaw):
    triangles, pts = scene
    center = (pts.min(axis=0) + pts.max(axis=0)) * .5
    center[1] = 0
    rotation = rb.angles_matrix((0, yaw, 0), "view")
    def transform(p):
        return (p - center) @ rotation.T
    return [rb.Triangle(transform(t.world), t.pixel_uv, t.texture, t.shade) for t in triangles], transform(pts)


def surface(wood):
    corners = np.where(rb.CORNERS, (8, 0, 8), (-8, -2, -8))
    tris = []
    for side, indices in rb.FACE_CORNERS.items():
        h = 16 if side in ("up", "down") else 2
        uv = np.array(((0, 0), (16, 0), (16, h), (0, h)))
        for ids in ([0, 3, 2], [0, 2, 1]):
            tris.append(rb.Triangle(corners[indices][ids], uv[ids], wood, True))
    return tris, corners


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("jar", type=Path, help="Original Java 1.21.1 client JAR")
    parser.add_argument("--codex-yaw", type=float, default=180)
    parser.add_argument("--copilot-yaw", type=float, default=180)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--matched", type=Path, help="Also write a reference-view sheet at equal subject height")
    parser.add_argument("--first-pass", action="store_true", help="Render the intermediate skill revision instead of the final revision")
    args = parser.parse_args()
    vanilla, wood = java_materials(args.jar)
    run = HERE / "first-pass" if args.first_pass else HERE
    panels = {
        (0, 1): pose(vanilla, 180),
        (1, 0): pose(model(HERE.parent / "codex" / "lantern.bbmodel"), 180),
        (2, 0): pose(model(HERE.parent / "copilot" / "tabletop_lantern.bbmodel"), 180),
        (1, 1): pose(model(next((run / "codex").glob("*.bbmodel"))), args.codex_yaw),
        (2, 1): pose(model(next((run / "copilot").glob("*.bbmodel"))), args.copilot_yaw),
    }
    table, corners = surface(wood)
    camera = rb.camera_basis(rb.TABLE_CAMERA)
    lengths = np.concatenate([corners] + [p[1] for p in panels.values()]) @ camera[:2].T
    center = (lengths.max(axis=0) + lengths.min(axis=0)) * .5
    render_size = (156, 135)
    scale = float(np.min((np.array(render_size) - (8, 8)) / np.ptp(lengths, axis=0)))
    size = tuple(2*v for v in render_size)
    board = Image.new("RGB", (1000, 666), "#182027")
    draw = ImageDraw.Draw(board)
    def font(name, size):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            return ImageFont.load_default(size=size)
    heading = font("segoeuib.ttf", 23)
    label = font("segoeuib.ttf", 17)
    fine = font("segoeui.ttf", 14)
    draw.text((18, 6), "Lantern study", font=heading, fill="#f3f0e7")
    draw.text((180, 13), "Same camera, lighting and scale. Each oak surface is one block wide.", font=fine, fill="#c1ced5")
    for (col,row), title in {
        (0,0): "Source image", (0,1): "Java 1.21.1 ground lantern",
        (1,0): "Codex  /  first trial", (1,1): "Codex  /  revised skill",
        (2,0): "GitHub Copilot  /  first trial", (2,1): "GitHub Copilot  /  revised skill"
    }.items():
        x, y = 18 + col * 326, 44 + row * 306
        draw.text((x, y), title, font=label, fill="#f3f0e7")
        if (col,row) in panels:
            tri, _ = panels[col,row]
            image = rb.render(table+tri,camera,center,scale,render_size).resize(size, Image.Resampling.NEAREST)
        else:
            with Image.open(HERE.parent / "reference.png") as ref:
                image = ImageOps.pad(ref.convert("RGB"), size, Image.Resampling.LANCZOS, color=rb.BACKGROUND)
        board.paste(image,(x,y+27))
    board.save(args.out)
    if args.matched:
        matched_sheet(panels, args.matched)


def matched_sheet(panels, output):
    """Match the on-screen extent of each subject for an independent fidelity check."""
    panel_size = (240, 260)
    basis = rb.camera_basis(rb.TABLE_CAMERA)
    board = Image.new("RGB", (772, 322), "#182027")
    draw = ImageDraw.Draw(board)
    try:
        font = ImageFont.truetype("segoeuib.ttf", 16)
    except OSError:
        font = ImageFont.load_default(size=16)
    draw.text((14, 6), "Reference view at equal subject height", font=font, fill="#f3f0e7")
    for i, name in enumerate(("Source image", "Codex", "GitHub Copilot")):
        if i == 0:
            with Image.open(HERE.parent / "reference.png") as im:
                # Tight subject box in the shared 1254-pixel reference.
                subject = im.crop((255, 34, 960, 1194)).convert("RGB")
                subject.thumbnail((230, 232), Image.Resampling.LANCZOS)
                frame = Image.new("RGB", panel_size, rb.BACKGROUND)
                frame.paste(subject, ((240-subject.width)//2, (260-subject.height)//2))
        else:
            tris, points = panels[i, 1]
            projected = points @ basis[:2].T
            center = .5 * (projected.max(axis=0) + projected.min(axis=0))
            scale = min(232 / np.ptp(projected[:,1]), 230 / np.ptp(projected[:,0]))
            frame = rb.render(tris, basis, center, scale, panel_size)
        x = 14 + i * 252
        draw.text((x, 36), name, font=font, fill="#f3f0e7")
        board.paste(frame, (x, 58))
    board.save(output)


if __name__ == "__main__":
    main()
