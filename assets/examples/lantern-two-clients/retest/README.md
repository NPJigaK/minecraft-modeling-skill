# Lantern retest after revising the modeling skill

[日本語](README.ja.md)

Both clients completed two fresh modeling runs with the same [reference](../reference.png), [English request](../request.txt) and [run instructions](../harness.txt) on December 7, 2026. In the final run, both mounted the external hardware and used a consistent pixel scale throughout the model. They chose different overall sizes and densities. Their paint conveyed the amber light differently.

![Original and final client outputs beside the reference and vanilla lantern at the same world scale](before-after.png)

## What changed in the skill

The [first revision](https://github.com/NPJigaK/minecraft-modeling-skill/tree/99eae0da4ee04c88efe5cf68af4e54a14054ff56) added a standard-library [cuboid checker](../../../../scripts/check_model.py), instructions for verifying individual mounts and both UV axes, and a [worked field satchel](../../field-satchel/comparison.png). Its 126 faces each use one physical texel per model unit on both axes. The existing wing mech's 18 faces also meet that scale. Eight regression cases exercise rotation, contact, texture resolution, UV turns, and unsupported or unavailable inputs.

In the [first retest](first-pass/before-after.png), the fittings connected, but the proportions and the light painted on the glass still looked different. The [final revision](https://github.com/NPJigaK/minecraft-modeling-skill/tree/6f6f6c5593612d8fe4878829cb355b79d5b98135) added a separate comparison at equal subject height, checks of important openings and their supports, and a material pass at the intended display size. The [art guide](../../../../references/finish-quality.md) links the source examples, including Cobblemon's Porygon2 and its Charmander texturing tutorial.

## What the models actually did

Counts below cover all mapped faces, including faces occluded in the final view. A face is inside the shared band when both U and V fall within ±20% of one physical texel per model unit. One block spans 16 model units.

| Skill and client | Faces in the shared band | Geometry observed in the saved model |
|---|---:|---|
| Original · Codex | 0 / 324 | One connected assembly. Small fittings reuse large UV rectangles. |
| Original · Copilot | 0 / 192 | The handle and latch assemblies sit 0.20 and 0.55 units away from the body. |
| First revision · Codex | 204 / 240 | Both hinges and the latch connect. The largest remaining density differences are on small hardware. |
| First revision · Copilot | 312 / 312 | Both handle brackets connect to the roof. The clasp connects through the hinge and screws. |
| Final · Codex | 0 / 372 | All 372 faces use **2** texels/unit on both axes. Both handle ends and the clasp plate meet their intended supports. Height **13.5 units (0.84 blocks)**. |
| Final · Copilot | 330 / 330 | All 330 faces use **1** texel/unit. The handle meets the hinges and the clasp mounts to the right pane. The plate is 4 units from the front corner post. The internal wick/core sits 1 unit above the sill, reported by the client as intentional. Height **30 units (1.88 blocks)**. |

The checker measures local consistency and deviation from the comparison asset separately. Codex's final model has no internal density variation and is uniformly twice as fine as the vanilla comparison. The measurements include the named attachment pairs and their separating-axis gaps. [Measurements for all six models](measurements.json)

![Final models and reference framed at equal subject height](matched-height.png)

At equal height, the Codex model preserves the open handle, roof vents, bright chamber, and red clasp by the corner post. Its pale, broad center reads as light, while the glass has less depth than the reference. Copilot preserves the navy, amber, brass and red, but the thick fittings and dark chamber compete with the highlight. From this view the yellow center reads like a mark on a panel. At equal world scale the models stand on opposite sides of one block in height. This fixture establishes editable delivery and measurable improvements in the two specific defects. Consistent art direction across clients remains open.

## Inspect or reproduce

| Final client | Saved files | Client views | Independent editor check |
|---|---|---|---|
| Codex CLI `0.174.0-alpha.17`, `gpt-6.2-sol` | [Model](codex/lantern.bbmodel) · [PNG](codex/lantern.png) | [Table](codex/lantern-table.png) · [Detail](codex/lantern-detail.png) | [Blockbench Desktop 5.2.4](codex/blockbench.png) |
| GitHub Copilot CLI `1.0.121`, `gpt-6-luna` | [Model](copilot/harbor_lantern.bbmodel) · [PNG](copilot/harbor_lantern.png) | [Table](copilot/lantern-table-preview.png) · [Rear](copilot/lantern-table-rear-preview.png) | [Blockbench Desktop 5.2.4](copilot/blockbench.png) |

Each client authored and rendered its own files in an isolated workspace. Both final sessions finished with the original request. Copilot's first retest needed an [execution-only follow-up](first-pass/copilot-recovery.txt). For the final run its sandbox could approve the tool-discovery command. The clients received identical runtime skill files within each round. We excluded the benchmark's historical solutions and tests and supplied the original pre-results README to both clients. [First manifest](first-pass/snapshot.sha256) · [Final manifest](snapshot.sha256) · [First Codex model](first-pass/codex/amber-lantern.bbmodel) · [First Copilot model](first-pass/copilot/harbor-lantern.bbmodel)

We copied each model and PNG out of its production directory and reopened the pair in Blockbench Desktop 5.2.4. All four revised models resolved the sibling PNG. Every decoded RGBA pixel matched. The comparison sheets use the saved files and a separate renderer. The oak face and ground lantern come from a verified Java 1.21.1 client JAR. The same camera, light and world scale are used for every 3D panel in the first sheet. The second sheet matches the subjects' on-screen heights. In-game loading of these standalone models was outside the trial.

Run from this directory. The checker uses Python. The comparison script also needs Pillow, NumPy, and a local copy of the Java 1.21.1 client JAR. Add `--first-pass` to render the intermediate revision.

```sh
python ../../../../scripts/check_model.py codex/lantern.bbmodel --target 1
python ../../../../scripts/check_model.py copilot/harbor_lantern.bbmodel --target 1
python -B compare.py path/to/1.21.1-client.jar --out comparison.png --matched equal-height.png
```
