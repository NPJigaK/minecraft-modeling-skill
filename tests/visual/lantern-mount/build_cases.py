"""Rebuild the two review inputs from the bundled tabletop lantern at cf99b20."""

import argparse
import json
from pathlib import Path
import shutil


def write_case(source, destination, offset):
    model = json.loads((source / "lantern.bbmodel").read_bytes())
    groups = {group["name"]: group for group in model["groups"]}
    groups["Bail handle · rotate X"]["rotation"][0] = 12
    clasp = groups["Scarlet side clasp"]
    node = next(item for item in model["outliner"][0]["children"] if item["uuid"] == clasp["uuid"])
    members = set(node["children"])
    assert len(members) == 7
    if offset:
        clasp["origin"][0] += offset
        for cube in model["elements"]:
            if cube["uuid"] in members:
                for key in ("from", "to", "origin"):
                    cube[key][0] = round(cube[key][0] + offset, 6)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "lantern.bbmodel").write_bytes(
        (json.dumps(model, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    shutil.copyfile(source / "lantern.png", destination / "lantern.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--source", type=Path,
        default=Path(__file__).resolve().parents[3] / "assets/examples/tabletop-lantern",
    )
    args = parser.parse_args()
    for case, offset in [("01", -1.5), ("02", 0)]:
        destination = args.destination / case
        write_case(args.source, destination, offset)
        shutil.copyfile(Path(__file__).with_name(f"{case}-preview.png"), destination / "preview.png")
