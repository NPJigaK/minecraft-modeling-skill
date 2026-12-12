# Minecraft Modeling Skill

[![Release](https://img.shields.io/github/v/release/NPJigaK/minecraft-modeling-skill?label=release)](https://github.com/NPJigaK/minecraft-modeling-skill/releases/latest)
[![License](https://img.shields.io/badge/license-terms-blue)](LICENSE)
[![SkillSpector scan](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml/badge.svg?branch=main)](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml?query=branch%3Amain)

An Agent Skill for turning reference images, 3D files, and written designs into editable Minecraft models and textures. Create items, blocks, posable mobs, and equipment for Java Edition, or adapt models to the renderer of an existing mod.

[Quick Start](#quick-start) · [日本語クイックスタート](docs/quick-start-ja.md) · [Examples](#examples) · [Supported inputs and targets](#input-support)

## Quick Start

The [SkillSpector badge](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml?query=branch%3Amain) tracks the scan and [reviewed findings on main](docs/scan-review.md#reviewing-changes-on-main). A passing check can include known High findings. The [v0.2.0 scan](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/48195314923) reported 7 High, 11 Medium and 0 Critical findings with partial coverage (98.0%). Its overall recommendation was `DO_NOT_INSTALL`. Read the [open triage](https://github.com/NPJigaK/minecraft-modeling-skill/issues/1) before installing.

1. **Install in your workspace.** Paste this into the agent you want to use, with your project open.

   > Install [minecraft-modeling-skill v0.2.0](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.2.0) so I can use it in this workspace.

   **Install globally** if you want to use it across workspaces.

   > Install [minecraft-modeling-skill v0.2.0](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.2.0) as a user-level skill for this agent.

   To install manually, clone the tagged version with `git clone --branch v0.2.0 https://github.com/NPJigaK/minecraft-modeling-skill.git` and register the cloned folder using your agent's skill setup.

2. **Check which copy is active.** Start a fresh session in your project and send this prompt.

   > Which installed minecraft-modeling-skill did you select? Show the location of its SKILL.md and tell me one check from “Deliver and Verify”. If you can't find it, stop before creating files.

   Confirm the folder matches your workspace or user-level installation. Inside the manual clone above, `git describe --tags --exact-match HEAD` should print `v0.2.0`. For a managed copy, check the recorded release in the installer. If the Skill is missing or a different copy loads, register the folder containing `SKILL.md` and repeat the check in a fresh session.

   If you have two copies, [check which one Codex CLI or GitHub Copilot CLI loads](docs/installation-checks.md). Keeping a single copy visible avoids ambiguity.

3. **Choose a brief.** For local practice, attach the [field satchel reference image](assets/examples/field-satchel/comparison.png) and send the request below. Publishing or delivering a copy or adaptation of a bundled example generally requires separate permission. See the [terms for bundled examples](LICENSE#L38).

   > Use minecraft-modeling-skill to make the field satchel in the Finished model panel into a handheld item for Minecraft Java Edition. Keep the handle opening, the orange patch, and the brass buckle. Deliver an editable Blockbench model, its PNG texture, and a finished preview.

   For an original design, attach your own sketch or describe your idea.

   > Use minecraft-modeling-skill to turn my sketch into an original handheld item for Minecraft Java Edition. Keep the silhouette and colors in my sketch. Deliver an editable Blockbench model, its PNG texture, and a finished preview.

   You can write your request in your usual language.

4. **Reopen the delivery.** Expect an editable `.bbmodel`, its PNG texture and a finished preview. Keep the PNG beside the model and open the saved `.bbmodel` in Blockbench. Compare the front with the preview. Look for a clear opening under the satchel’s handle, an orange patch on the left and a brass buckle on the right. If the model opens without its paint, [check the texture link](docs/model-checks.md#troubleshoot). You can also [run the checker on the bundled satchel](docs/model-checks.md).

For client work, [check whether to include a delivery credit](#license).

**Updating an installation?** [Check the version, preserve private edits and try a rollback](docs/updating.md) before replacing your current copy.

Keep the complete folder containing `SKILL.md`, including the examples, scripts and license. To **verify the download**, compare the extracted source archive with the [v0.2.0 file sizes and SHA-256 checksums](docs/releases/v0.2.0.inventory.json) using the [verification steps](docs/release.md#verify-the-files).

## Examples

### Field satchel

The 16 × 16 inventory icon keeps the handle opening, orange patch, and brass buckle readable at slot size.

![Field satchel with the inventory icon at native and enlarged scales](assets/examples/field-satchel/inventory-icon-preview.png)

Open the [editable Blockbench model](assets/examples/field-satchel/satchel.bbmodel) with its [model texture PNG](assets/examples/field-satchel/satchel.png) in the same folder. The [16 × 16 inventory icon](assets/examples/field-satchel/inventory-icon.png) is a separate image. [See the example](docs/examples.md#field-satchel-model-and-inventory-icon).

### Grassland glider

The same wings fold against the body and unfold for gliding. The dark bands on the underside become visible as the wings open.

![Grassland glider unfolding its wings and gliding in Minecraft](assets/examples/grassland-creature-two-clients/fold-study/glide-in-game.gif)

[Example](docs/examples.md#posable-creature-example) · [Blockbench model](assets/examples/grassland-creature-two-clients/fold-study/tucked-wingtip.bbmodel) · [Texture PNG](assets/examples/grassland-creature-two-clients/fold-study/meadow_glider.png)

### RX-78-2 shield

The shield keeps its tapered outline, viewing slot, and yellow cross. In the raised pose, the slot lines up with the player's eye.

![RX-78-2 shield shown from four angles](assets/examples/rx78-shield/preview.png)

[Example](docs/examples.md#equipment-example) · [Blockbench model](assets/examples/rx78-shield/rx78-shield.bbmodel) · [Texture PNG](assets/examples/rx78-shield/rx78-shield.png)

### Tabletop lantern

A medium-detail example for vanilla-style placeable objects. The stepped metal frame gives the lantern a blocky silhouette, and an amber light sits behind the glass.

![Tabletop lantern and vanilla lantern on the same oak tabletop](assets/examples/tabletop-lantern/comparison.png)

![Close-up of the amber light behind the tabletop lantern's glass](assets/examples/tabletop-lantern/close-up.png)

Captured in Java Edition 1.21.1 with shaders off, at 2.5 blocks for the comparison and 1.25 blocks for the close-up.

[Example](docs/examples.md#placeable-object-example) · [Blockbench model](assets/examples/tabletop-lantern/lantern.bbmodel) · [Texture PNG](assets/examples/tabletop-lantern/tabletop_lantern.png)

[See more examples](docs/examples.md)

## Input support

| Input | What has been checked |
|---|---|
| Images and concept art | An illustrated reference became the [tabletop lantern](docs/examples.md#placeable-object-example). Codex and GitHub Copilot both produced textured, editable [posable creatures](assets/examples/grassland-creature-two-clients/README.md). |
| Written descriptions | A written brief and side sketch guided the [workbench service arm](docs/examples.md#floor-mounted-machine-example). |
| Blockbench (`.bbmodel` + PNG) | Both agents revised existing [creature models and textures](assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff). |
| glTF 2.0 (`.gltf`) | A [glTF bird mech](assets/examples/wing-mech/bird.gltf) became an [editable model](assets/examples/wing-mech/bird-mech.bbmodel). |
| Unreal Engine | Cooked UE 4.27 mesh and texture data produced an [editable item](assets/examples/rx78-beam-rifle-model-comparison/README.md#working-from-the-unreal-asset). |
| GLB, FBX and Unity | File readability depends on the project and tools. End-to-end production from these inputs is unverified. |

## Outputs and target environments

| Target | What has been checked |
|---|---|
| Java resource pack | A [handheld spyglass](assets/examples/java-1.21.1/spyglass-first-person.png) in Java 1.21.1. |
| Java mod · NeoForge | The [glider's wing motion](assets/examples/grassland-creature-two-clients/README.md#in-game-wing-motion) and [tabletop lantern's appearance in a test scene](docs/examples.md#placeable-object-example) in Java 1.21.1 with NeoForge 21.1.265. |
| Java mod · Fabric | The [bird mech's folded and open wings](references/use-cases.md#posable-mobs) in Java 1.21.1 on Fabric. |
| Java mod · Forge or another loader | Follows the target project's renderer and asset layout. In-game verification depends on the project. |
| Editable model | Blockbench `.bbmodel`, PNG textures and a preview. See the [saved-model checks](references/finish-quality.md#check-the-saved-model). |
| Bedrock add-on | Follows the specified add-on's conventions. In-game verification is pending. |

[Verification records](docs/verification.md) · [Modeling instructions](SKILL.md) · [Shape and wearable presets](docs/examples.md#shape-detail)

## Feedback

[Report a problem](https://github.com/NPJigaK/minecraft-modeling-skill/issues/new?template=problem-report.yml) or [suggest an idea](https://github.com/NPJigaK/minecraft-modeling-skill/issues/new). Issues are public. [Remove private details](CONTRIBUTING.md#report-a-problem) before posting and share the fix in the same issue when you find it.

Pull requests to improve the Skill are welcome. [Contributing](CONTRIBUTING.md)

## License

If you use the Skill to **create or revise work for a client**, include one readable credit line in the delivery message or accompanying credits. This applies to paid and unpaid work. Credit is optional for your own projects, even when published, and for checks or previews alone.

Either example works. You can also use your own wording under the [credit terms](LICENSE#L20-L28).

> I used NPJigaK/minecraft-modeling-skill for this work.

> この作品の制作に NPJigaK/minecraft-modeling-skill を使用しました。

See the [license](LICENSE) for the terms on sharing the Skill and its bundled examples.
