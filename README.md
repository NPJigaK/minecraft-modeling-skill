# Minecraft Modeling Skill

[![Release](https://img.shields.io/github/v/release/NPJigaK/minecraft-modeling-skill?label=release)](https://github.com/NPJigaK/minecraft-modeling-skill/releases/latest)
[![License: Custom](https://img.shields.io/badge/license-Custom-blue)](LICENSE)
[![SkillSpector scan](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml/badge.svg?branch=main)](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml?query=branch%3Amain)

[日本語](README.ja.md)

An Agent Skill for turning reference images, 3D files, and written designs into editable Minecraft models and textures. Create items, blocks, posable mobs, and equipment for Java Edition, or adapt models to the renderer of an existing mod.

| Field satchel icon | Grassland glider | RX-78-2 shield |
|---|---|---|
| ![Field satchel and its 16 × 16 inventory icon](assets/examples/field-satchel/inventory-icon-preview.png) | ![A grassland glider with its wings spread](assets/examples/grassland-creature-two-clients/fold-study/final-open.png) | ![RX-78-2 shield shown from four angles](assets/examples/rx78-shield/preview.png) |
| [Example](docs/examples.md#field-satchel-model-and-inventory-icon) · [Editable PNG](assets/examples/field-satchel/inventory-icon.png) | [Example](docs/examples.md#posable-creature-example) · [Blockbench model](assets/examples/grassland-creature-two-clients/fold-study/tucked-wingtip.bbmodel) | [Example](docs/examples.md#equipment-example) · [Blockbench model](assets/examples/rx78-shield/rx78-shield.bbmodel) |

[See more examples](docs/examples.md)

## Quick Start

1. **Install in your workspace.** Paste this into the agent you want to use, with your project open.

   > Install [minecraft-modeling-skill v0.1.0](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.1.0) so I can use it in this workspace.

   **Install globally** if you want to use it across workspaces.

   > Install [minecraft-modeling-skill v0.1.0](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.1.0) as a user-level skill for this agent.

   To install manually, clone the tagged version with `git clone --branch v0.1.0 https://github.com/NPJigaK/minecraft-modeling-skill.git` and register the cloned folder using your agent's skill setup.

2. **Attach the [field satchel reference image](assets/examples/field-satchel/comparison.png)** and send this request.

   > Use minecraft-modeling-skill to make the field satchel in the Finished model panel into a handheld item for Minecraft Java Edition. Keep the handle opening, the orange patch, and the brass buckle. Deliver an editable Blockbench model, its PNG texture, and a finished preview.

   Open the delivered `.bbmodel` and PNG together in Blockbench to inspect or edit the model.

**Updating** works the same way. Choose a version from [GitHub Releases](https://github.com/NPJigaK/minecraft-modeling-skill/releases) and ask the agent to update the existing installation to that link.

## Input support

| Input | What has been checked |
|---|---|
| Images and concept art | Codex and GitHub Copilot produced textured, editable [lanterns](assets/examples/lantern-two-clients/left-clasp/fresh-sessions/README.md) and [posable creatures](assets/examples/grassland-creature-two-clients/README.md). |
| Written descriptions | A written brief and side sketch guided the [workbench service arm](docs/examples.md#floor-mounted-machine-example). |
| Blockbench (`.bbmodel` + PNG) | Both agents revised existing [creature models and textures](assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff). |
| glTF 2.0 (`.gltf`) | A [glTF bird mech](assets/examples/wing-mech/bird.gltf) became an [editable model](assets/examples/wing-mech/bird-mech.bbmodel). |
| Unreal Engine | Cooked UE 4.27 mesh and texture data produced an [editable item](assets/examples/rx78-beam-rifle-model-comparison/README.md#working-from-the-unreal-asset). |
| GLB, FBX and Unity | File readability depends on the project and tools. End-to-end production from these inputs is unverified. |

## Outputs and target environments

| Target | What has been checked |
|---|---|
| Java resource pack | A placeable lantern and a handheld spyglass in [Java 1.21.1](assets/examples/java-1.21.1/lantern-placed.png). |
| Java mod · NeoForge | The [glider's wing motion](assets/examples/grassland-creature-two-clients/README.md#in-game-wing-motion) in Java 1.21.1 with NeoForge 21.1.265. |
| Java mod · Fabric | The [bird mech's folded and open wings](references/use-cases.md#posable-mobs) in Java 1.21.1 on Fabric. |
| Java mod · Forge or another loader | Follows the target project's renderer and asset layout. In-game verification depends on the project. |
| Editable model | Blockbench `.bbmodel`, PNG textures and a preview. See the [saved-model checks](references/finish-quality.md#check-the-saved-model). |
| Bedrock add-on | Follows the specified add-on's conventions. In-game verification is pending. |

[Verification records](docs/verification.md) · [Modeling instructions](SKILL.md) · [Shape and wearable presets](docs/examples.md#shape-detail)

## Feedback

If a model needs a fix or a use case is missing, [open an issue](https://github.com/NPJigaK/minecraft-modeling-skill/issues/new). [Contributing](CONTRIBUTING.md)

## License

The [license](LICENSE) includes the credit to use when publishing, distributing, or delivering work.
