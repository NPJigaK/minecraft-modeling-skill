# One lantern reference, two agent clients

[日本語](README.ja.md)

On December 7, 2026, both clients made an editable Blockbench Generic Model, an external PNG texture, and a tabletop preview. Both models reopened with the correct paint. The fixed-scale comparison exposed differences in the size of the lantern, the scale of the painted pixels, and how the hardware attaches.

The subsequent [skill retest](retest/README.md) compares these original files with two revised skill versions.

In a later production trial both clients received a request to move the clasp to the opposite post. [First deliveries at the same scale](left-clasp/README.md)

![The two saved lanterns on equal one-block tabletops](comparison-table.png)

## Inputs and conditions

Each client received the same newly generated [reference image](reference.png) and this [English request](request.txt).

> Adapt this lantern for Minecraft. I'd like an editable model and texture, and a preview that shows its size on a table.

The clients worked in separate Windows workspaces with a native image attachment and the same [skill revision](https://github.com/NPJigaK/minecraft-modeling-skill/tree/432bbeb6259d939acbe51a1f30f2cd332a6b7186). The shared [run instructions](harness.txt) asked each to reload and render its saved files. Each had access to the bundled examples and the README describing the red-clasp criterion. Neither received the other client's work. The reference PNG's SHA-256 is `fbd5015b02a06acefaf981154d22ad70a8b9eb9e8f445377feb0c7ae928e9157`.

| Client and model | Editable files | Client previews | Blockbench Desktop |
|---|---|---|---|
| Codex CLI `0.174.0-alpha.17`, `gpt-6.2-sol` | [Model](codex/lantern.bbmodel) · [128 × 128 PNG](codex/lantern.png) | [Tabletop](codex/tabletop-preview.png) · [Rear](codex/rear-preview.png) | [Reopened model](codex/blockbench.png) |
| GitHub Copilot CLI `1.0.121`, `gpt-6-luna` | [Model](copilot/tabletop_lantern.bbmodel) · [64 × 64 PNG](copilot/tabletop_lantern.png) | [Tabletop](copilot/tabletop_preview.png) · [Detail](copilot/lantern_closeup.png) | [Reopened model](copilot/blockbench.png) |

Codex completed the task in one run. Copilot wrote its builder in the first turn. After a shell permission rule blocked a compound command, the same session received an [execution-only follow-up](recovery.txt) and ran its own builder and read-back. Both models are the original client outputs.

## What the saved files show

| Check | Codex | Copilot |
|---|---|---|
| Red clasp, open handle, amber chamber | All three read at tabletop distance. The clasp appears on the right flank, closer to its far corner than in the reference. | All three read at tabletop distance. The clasp sits midway along the right flank. The modeled vents face away in this view. |
| Scale and contact | 10.16 × 16 × 9.50 units. Four feet touch the table at Y=0. The handle pivot aligns with the hinges. | 13.90 × 24 × 13.20 units. A solid base rests at Y=0. The handle and latch assemblies stop 0.20 and 0.55 units short of the body, respectively. |
| Painted detail at the same scale | The chamber maps 24 texture pixels across 7.28 units, about 3.3 pixels per unit. | The chamber maps 16 texture pixels across 9.2 units, about 1.7 pixels per unit. A 1-unit-wide handle leg uses 16 pixels across. |
| Editable geometry and texture | 54 cuboids, 6 groups, 324 of 324 faces textured. The embedded PNG also matches the external file. | 32 cuboids, 1 group, 192 of 192 faces textured. The model references the external PNG. |

One block is 16 model units. For comparison, a 16-pixel-wide texture spanning one full block has one pixel per unit. The request left the size open. Both clients showed the scale they chose, but the fine hardware detail still needs judgment against the intended surrounding blocks. The single run per client establishes the modeling and read-back path for this fixture. Minecraft runtime rendering was outside this trial.

## Repeat the checks

Keep each model beside its PNG. After copying the pairs to a different directory, we opened both in Blockbench Desktop 5.2.4. The atlas decoded by the editor matched every RGBA pixel of each external PNG. In Blockbench Web 5.2.4, opening the Codex model alone restored its embedded texture. The Copilot model displayed a placeholder until its sibling PNG was assigned to the texture slot.

The independent [read-back script](readback.py) uses Python, NumPy, and Pillow. Run the following from this directory to render these static models on equal 16 × 16 unit tabletops. It preserves their saved heights and uses a single orthographic camera, scale, and light for the pair. The [additional views](comparison-fixed-views.png) show the other faces.

```sh
python readback.py --output verification --yaw Codex=180 --yaw Copilot=180 Codex=codex/lantern.bbmodel Copilot=copilot/tabletop_lantern.bbmodel
```
