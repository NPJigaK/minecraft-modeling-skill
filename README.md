# Minecraft Modeling Skill

[日本語](README.ja.md)

An Agent Skill for creating and revising Minecraft models and textures from images, written descriptions, and existing 3D models. It covers posable mobs, placeable blocks, handheld items, wearable equipment, machines and vehicles. Java Edition is the primary target. When working in an existing mod, the agent follows that project's rendering setup.

This Skill and its examples are maintained and distributed from the GitHub repository’s `main` branch. Clone the repository, then register the cloned folder with your agent’s skill loader. To update it, run `git pull --ff-only` inside the clone. [GitHub repository](https://github.com/NPJigaK/minecraft-modeling-skill) · [Agent Skills specification](https://agentskills.io/specification)

English is the source language. Each Markdown document has a Japanese translation with the filename suffix `.ja.md`. Both editions share the same example models, textures, images, and code.

## Development status

**Pre-release.** The results below apply to the revisions used in each trial.

| Area | Evidence and open work |
|---|---|
| Production from an image | Both clients attached the clasp to the opposite post. With the updated skill, both first deliveries showed light behind glass, readable names and traceable previews. Copilot needed a fresh session after a local save was denied. [Fresh-session comparison](assets/examples/lantern-two-clients/left-clasp/fresh-sessions/README.md) · [Earlier first drafts](assets/examples/lantern-two-clients/left-clasp/README.md) · [Earlier revisions](assets/examples/lantern-two-clients/left-clasp/revision/README.md) |
| Saved-model review | With the revised Skill, Codex and GitHub Copilot each accepted the mounted lantern clasp and flagged the 1.36-unit gap on the detached one. Copilot had missed it in the first round. [Matched inputs, first replies and retest](tests/visual/lantern-mount/README.md) |
| Editable models and handoff | Both clients delivered textured lanterns and exchanged editable creature models. The lanterns’ lit glass and the creatures’ folded silhouettes still differed from their references. The creature handoff also exposed an incorrect claim about a wing marking. [Lantern retest](assets/examples/lantern-two-clients/retest/README.md) · [Creature and handoff](assets/examples/grassland-creature-two-clients/README.md) |
| In-game display | Java 1.21.1 checks cover resource-pack items and blocks, the Fabric bird mech, and the NeoForge grassland glider. The bird mech's cross-loader comparison still needs its NeoForge run. [Outputs and target environments](#outputs-and-target-environments) |
| Source assets | The glTF bird mech and three Unreal Engine assets produced editable models. In-game checks remain for the RX-78-2 rifle, shield and wearable armor. [Input support](#input-support) · [Rifle](assets/examples/rx78-beam-rifle-model-comparison/README.md) · [Shield](#equipment-example) · [Wearable armor examples](#wearable-armor-examples) |
| Animated visual effects | The RX-78-2 shockwave was replayed from its texture and motion settings in a browser. The onset, spread and fade matched the saved preview. In-game rendering is untested. [Shockwave example](#animated-effect-example) |
| Release trials | Both clients passed the shockwave retest and read the visible toolbox hinges. Only Codex asked about the hidden joint and the conflicting angle requirement. On the saved toolbox clips, both flagged penetration, but only Codex accepted contact. [Shockwave](#shockwave-visual-review) · [Hinges](#one-closed-view) · [Opening angle](#floor-clearance-and-opening-angle) · [Saved clips](#contact-at-the-end-of-a-saved-motion) |

Follow completed trials and changes to the modeling instructions in the [commit history](https://github.com/NPJigaK/minecraft-modeling-skill/commits/main/). Maintainers push each completed trial or coherent change to the guidance and update this table when the verification status changes.

## Field satchel model and inventory icon

The **Finished model** in the [field satchel comparison](assets/examples/field-satchel/comparison.png) shows the canvas flap, leather handle and brass buckle. Open the model with its texture to see where the handle attaches and how the UVs map the paint onto the buckle. [Editable Blockbench model](assets/examples/field-satchel/satchel.bbmodel) · [Texture PNG](assets/examples/field-satchel/satchel.png)

For the inventory icon, Astra kept a narrow strip of the right side to show the bag’s depth. At 16 × 16, the opening in the handle stays clear and the orange patch on the left reads separately from the brass buckle on the right. The native-size PNG is the editable icon. [16 × 16 icon](assets/examples/field-satchel/inventory-icon.png)

![Finished field satchel model alongside its inventory icon at native size and at 8× magnification](assets/examples/field-satchel/inventory-icon-preview.png)

## Placeable object example

Astra’s tabletop lantern stands about 13.5 units tall with the handle raised. Its feet occupy about 7 × 6 units on a 16 × 16 tabletop. Compare the front and angled views to see how the brass frame passes in front of the soft amber light behind the glass. The editable model was checked in Blockbench with the handle moving from upright to folded. [Editable Blockbench model](assets/examples/tabletop-lantern/lantern.bbmodel) · [Texture PNG](assets/examples/tabletop-lantern/lantern.png)

![Tabletop lantern on a one-block table, with front and angled views of the brass handle and amber light](assets/examples/tabletop-lantern/preview.png)

## Posable creature example

The grassland glider tucks its wingtips against its flanks. When it opens them, the wings sweep out, lift and settle into a flat glide. The side view shows the changing silhouette. The rear view shows both wingtips and where the wings join the body. Both cameras were six blocks away in Minecraft Java 1.21.1 with NeoForge 21.1.265. [Editable model](assets/examples/grassland-creature-two-clients/fold-study/tucked-wingtip.bbmodel) · [Texture](assets/examples/grassland-creature-two-clients/fold-study/meadow_glider.png) · [Full game footage and playback notes](assets/examples/grassland-creature-two-clients/README.md#in-game-wing-motion)

![The glider opens its wings over one second, seen from the side and rear in Minecraft](assets/examples/grassland-creature-two-clients/fold-study/glide-in-game.gif)

## Equipment example

Astra modeled the RX-78-2 shield from *Gundam Evolution* using the original Unreal mesh and base-color texture as its only visual references. The new pixel texture keeps the muted red face, pale gray-green rim and low gold cross legible. The long, tapered outline, open viewing slit and rear grip are modeled in 3D. [Editable Blockbench model](assets/examples/rx78-shield/rx78-shield.bbmodel) · [Texture PNG](assets/examples/rx78-shield/rx78-shield.png) · [Shield from four angles](assets/examples/rx78-shield/preview.png)

In the preview, a 32-unit-tall player holds the shield in the left hand, lowered on the left and raised on the right. At the same scale in both poses, the shield is about 25 units tall. It clears the floor when lowered. When raised, a horizontal line from the left eye passes through the slit. Only the grip intersects the hand in either pose. The textured model was reopened in Blockbench 5.2.4. The two poses were checked offline. In-game fit is unverified.

![The RX-78-2 shield held at the player's left side and raised in front of the left eye, at the same scale](assets/examples/rx78-shield/left-hand-fit.png)

<a name="wearable-armor-draft"></a>

## Wearable armor examples

Astra adapted the same *Gundam Evolution* RX-78-2 body for a classic 32-unit Minecraft player in three silhouettes, using the original Unreal mesh and base colors. These are the finished examples for low, medium and high wearable silhouettes. Adapt the shoulder width, plate thickness and other details to the subject and the user's request. Read across a row to compare the armor at the same scale. Read down a column to see what happens to the shoulders and yellow chest vents when both arms swing forward 80°.

![Low, medium and high RX-78-2 armor on the same player build. Both arms are lowered in the first row and raised in the second.](assets/examples/rx78-wearable/preset-poses.png)

| Wearable silhouette | What to look for | Editable files |
|---|---|---|
| **Low** | The iron armor from Java Edition 1.21.1 supplies the worn shape and openings. The helmet leaves the wearer's face visible. The RX-78-2's colors and markings are painted on the armor. | [Blockbench model](assets/examples/rx78-wearable/low/rx78-armor-low.bbmodel) · [Texture](assets/examples/rx78-wearable/low/rx78-armor-low.png) |
| **Medium** (default) | The shoulder caps extend just past the upper arms and taper toward the neck. The face and both chest vents remain visible when the arms rise. | [Blockbench model](assets/examples/rx78-wearable/rx78-armor.bbmodel) · [Texture](assets/examples/rx78-wearable/rx78-armor.png) · [Closer shoulder comparison](assets/examples/rx78-wearable/shoulder-poses.png) |
| **High** | Broader shoulder armor changes the front outline. The projecting chest and backpack add depth in profile. | [Blockbench model](assets/examples/rx78-wearable/high/rx78-armor-high.bbmodel) · [Texture](assets/examples/rx78-wearable/high/rx78-armor-high.png) |

In Blockbench's Animate tab, select `arms_down` or `arms_forward` to recall the same poses in each file. In the low model, toggle `mannequin` to see the armor on its own. Its four slots matched the visible outlines of Java 1.21.1 iron armor across eight views in both poses. With the arms down, the medium shoulders span 18.4 model units and the high shoulders span 24.0. All three files were reopened in Blockbench 5.2.4. In-game fit is unverified.

<a name="workbench-service-arm-draft"></a>

## Floor-mounted machine example

Astra’s workbench service arm is the finished example for a floor-mounted machine. Compare the center and right panels. The gray pads first clear the sides of the copper coupling, then grip it and lift it a quarter of a block. The one-block-high workbench in the preview shows the reach from the floor.

Open the editable model and play `pick_and_lift` to see when the pads meet the coupling and when it leaves the bench. The model includes the arm and the coupling. Playback was verified in Blockbench 5.2.4. In-game rendering is untested. [Editable model](assets/examples/workbench-service-arm/service-arm.bbmodel) · [Pixel texture](assets/examples/workbench-service-arm/service-arm.png)

![Floor-mounted service arm folded, reaching with open jaws, and holding the copper part above the workbench, at the same scale](assets/examples/workbench-service-arm/service-arm-poses.png)

## Animated effect example

Astra recreated the white streaks from an RX-78-2 Hyper Hammer impact on a metal floor in *Gundam Evolution*. The three frames show the same burst at 20, 154 and 321 ms. A few thin streaks meet at the impact point. At full spread, the floor joints show through between the wider streaks. Open the local player to try a different direction, stretch or fade duration. [Offline player and editing notes](assets/examples/rx78-hammer-shockwave/README.md) · [Transparent streak texture](assets/examples/rx78-hammer-shockwave/air-streaks.png) · [Editable motion settings](assets/examples/rx78-hammer-shockwave/shockwave.js)

![White shockwave streaks appear over a tiled floor, spread with gaps between them, and fade](assets/examples/rx78-hammer-shockwave/preview.png)

## Choosing an AI model

For work where visual fidelity matters, choose a capable AI model with strong image understanding and 3D reasoning. This can improve how closely a creature's silhouette follows its concept art or how convincingly a wing folds against its body. GPT-6.2 Astra is one option if your agent offers it. [OpenAI's 3D design examples](https://openai.com/index/introducing-gpt-6-2-astra-sol/)

In one matched trial, GPT-6.2 Astra and Sol both placed the raised sight and two lower grips of an RX-78-2 beam rifle correctly. Astra gave the recessed silver part more depth. Sol kept the main shapes legible with fewer cubes. The left column shows the candidate finished in a subsequent pass with the source 3D data. Only the middle and right columns used identical inputs. [Models, textures and comparison conditions](assets/examples/rx78-beam-rifle-model-comparison/README.md)

![Finished candidate, Astra first draft and Sol first draft from the same side and front three-quarter cameras](assets/examples/rx78-beam-rifle-model-comparison/finished-and-first-drafts.png)

## Shape detail

You can ask for **low**, **medium**, or **high** shape detail in ordinary language. For example, “Make this creature with medium shape detail. Keep the broad planes of its wings and the stripe on the underside.” The preset guides the shape at its intended display size. Medium also specifies how to paint the visible surfaces.

| Preset | What to expect |
|---|---|
| **High** (default for new models) | Follow distinctive curves, tapers and recesses more closely where they remain visible. The finished RX-78-2 prop is one example. Its lens reads as round and the front section narrows gradually. |
| **Medium** | Describe curves with broad planes and visible steps. Paint highlights and shadows in distinct pixel clusters that read at play size. The Astra first draft shows both in the stepped lens surround and the blocks of yellow on the lens. |
| **Low** | Reduce each major part to its simplest recognizable volume. A lantern’s hinged hanging ring can be square if the hole stays open, the ring still pivots and the lantern is recognizable. If the round ring identifies that particular lantern, clip the corners to keep its rounded outline. Surface marks can carry secondary details. |

The two RX-78-2 rifle models were made before the presets existed and illustrate two possible finishes. Use an example suited to the subject and the surrounding world. Every level gets the same checks for textures, attachments, required motion and saved files. A requested texel density takes priority. Otherwise match comparable assets in the target mod. At a finer density, several neighboring texels can form one visible highlight. [Compare medium and high with and without textures](assets/examples/rx78-beam-rifle-model-comparison/shape-detail.png)

You can also give feedback without naming a preset. Say “make it a bit more Minecraft-like” after seeing a **high** draft and the agent will revise its forms and paint toward **medium**, using the Astra first draft as a visual reference. It keeps the colors, part positions and texel density unless you ask to change them.

## Wearable silhouette

For armor and other equipment worn on the body, choose how much the gear changes the player's outline. “Make this into wearable armor” starts at **medium**. In a request such as “use low for this armor,” the level selects the worn silhouette. You can specify shape detail or texel density separately.

| Preset | What it looks like on the player |
|---|---|
| **Low** | Use the exact equipped shape and size of the corresponding vanilla armor piece for the target version and slot. Paint the subject's colors, vents and markings onto those surfaces. An RX-78-2 helmet at this level would carry its V as a painted marking. |
| **Medium** (default) | Keep the player's build recognizable. Let features such as shoulder caps project a little where they identify the design. Astra's RX-78-2 shows how the caps extend past the upper arms while leaving the face and chest vents visible as the arms rise. [Editable model](assets/examples/rx78-wearable/rx78-armor.bbmodel) · [Matched poses](assets/examples/rx78-wearable/shoulder-poses.png) |
| **High** | Build a distinctive outline that can make the wearer look broader, taller or deeper at play distance. Give the design's characteristic armor parts enough volume to do that. Cataclysm's Ignitium Armor shows how layered torso armor, horned headgear and shoulder spikes can change several parts of the outline. [Author's armor model](https://github.com/lender544/new1.20.1/blob/819937203e22b4fa72fdeccc6c56ad415d65eeef/src/main/java/com/github/L_Ender/cataclysm/client/model/armor/Ignitium_Armor_Model.java) |

The same player proportions and joints underlie all three levels. For example, “low silhouette, high shape detail” keeps the vanilla helmet shape and puts the detail into its texture. Handheld shields and weapons use the usual shape-detail presets. [Compare the three RX-78-2 models and inspect their textures](#wearable-armor-examples)

## Input support

Follow the links marked **Example included** to inspect the actual files and results. **Check per project** means the agent first checks whether it can read the assets in the available environment.

| Input | What to provide | Support and verification |
|---|---|---|
| Images and concept art | A reference image. Include side or rear views if they show distinctive features. | **Examples included.** Two clients made textured, editable models from a lantern image and from an original creature sheet. Compare [lantern scale and texture density](assets/examples/lantern-two-clients/retest/README.md) and [the creature's wing poses and markings](assets/examples/grassland-creature-two-clients/README.md). |
| Written descriptions and rough concepts | The subject, its purpose, and the features to keep. Include colors or movements if you have chosen them. | The [workbench service arm](#floor-mounted-machine-example) started with a written brief. A side-view sketch established the floor mount and reach before modeling. |
| glTF 2.0 (`.gltf`) | The model and any externally referenced buffers or textures. | **Example included.** The [source bird mech](assets/examples/wing-mech/bird.gltf) provided the body and wing shapes, material colors, and wing rotations for the [editable model](assets/examples/wing-mech/bird-mech.bbmodel) and [PNG texture](assets/examples/wing-mech/bird-mech.png). |
| GLB (`.glb`) | The GLB and any separate textures or reference images you want the agent to use. | **Check per project.** An end-to-end modeling task with a GLB input is unverified. |
| FBX (`.fbx`) | The FBX and its external textures. Name the motions you want to transfer. | **Check per project.** An end-to-end modeling task with an FBX input is unverified. |
| Blockbench (`.bbmodel`) and textures | The model to revise, its current PNG, and the changes you want. | **Examples included.** Saved geometry, per-face UVs and joints were checked in the [posable bird mech](assets/examples/wing-mech/bird-mech-preview.png). Two clients also exchanged creature models and [broadened the wings](assets/examples/grassland-creature-two-clients/handoffs.png). |
| Unreal Engine assets | The mesh, linked materials and textures, and any companion files. For a cooked asset, provide the engine version and keep its package layout. | **Examples included.** The rifle example traces a cooked UE 4.27 skeletal mesh (`.uasset` + `.uexp`) and its base-color texture (`.ubulk`) to an editable Java item. For the shield, the decoded mesh and base color guided the new geometry and pixel texture. [Rifle input and verification](assets/examples/rx78-beam-rifle-model-comparison/README.md#working-from-the-unreal-asset) · [Editable shield](#equipment-example) |
| Unity projects | The asset location, meshes, materials and textures. Include the skeleton and animations for moving parts. | **Check per project.** Direct extraction from a Unity project is unverified. For an exported model, see its file-format row. |

If you can choose an export format in another engine, you can supply a `.gltf` file and its referenced files, as in the bundled example. Describe the motion you want to keep, for example “I want to be able to fold the wings” or “I want the wings to flap in-game.”

## Outputs and target environments

| Use or target | Main deliverables | What has been verified |
|---|---|---|
| Standalone editable model | When the target is undecided, a Generic Model `.bbmodel` and its PNG textures. The agent reopens the model, checks its appearance and part and group names, then captures the finished preview from that file. | The saved bird mech was read back in a development environment to check the wing pivots and the open and folded poses. [Editable model and preview](references/use-cases.md#posable-mobs) |
| Java Edition resource pack | Block and item models for the target version, with PNG textures. | **Tested in Java Edition 1.21.1.** A [lantern placed on a surface](assets/examples/java-1.21.1/lantern-placed.png) and a spyglass held normally in the right hand, in [first person with the hotbar visible](assets/examples/java-1.21.1/spyglass-first-person.png) and in [third person](assets/examples/java-1.21.1/spyglass-third-person.png). |
| Java Edition mod on Fabric | Model, PNG texture, and state-driven rendering that match the project's renderer. | **Tested in Java Edition 1.21.1 with Fabric Loader 0.20.1 and Fabric API 0.116.18+1.21.1.** The bird mech folds its wings in response to the existing parrot's sitting state. [Implementation and in-game wing poses](references/use-cases.md#posable-mobs) |
| Java Edition mod on NeoForge | Integration with the project's model loading, renderer registration, and texture references. | **Tested on Java 1.21.1 with NeoForge 21.1.265.** A test entity renders the grassland glider's textured mesh and plays its one-second wing motion. [In-game footage](assets/examples/grassland-creature-two-clients/README.md#in-game-wing-motion) |
| Java Edition mod on another loader, such as Forge | Output chosen for the target version and comparable models in the project. | Check per project. The bundled mod example was tested in-game on Fabric. |
| Bedrock Edition add-on | Geometry, textures, and display definitions following the target add-on's conventions. | For requests that specify Bedrock Edition or use an existing add-on. In-game rendering on Bedrock Edition is unverified. [References by use case](references/use-cases.md) |

## Example request

> Adapt this 3D bird model for Minecraft. Keep the teal body and orange wings. I'd like an editable model and texture, with wings that can be posed open or folded.

For mod integration, provide the target project and describe where the model should appear in-game. The skill includes [modeling instructions](SKILL.md) and the [reasoning behind its geometry, texture, and rigging decisions](references/modeling-decisions.md).

You can request a model on its own or have it fitted to an existing mod. For example, a chest model can include a posable lid. If you ask to replace a chest in your mod, the agent also checks that the lid follows the existing opening animation in-game. Adding a lock or changing the number of inventory slots is a separate mod development request. [Integration scope](SKILL.md#render-in-an-existing-project)

If you want to reduce rendering cost, ask for it explicitly. The agent first preserves the appearance and motion. If further changes would be visible at normal play distance, it shows a comparison for your approval. A reported performance gain requires an in-game comparison with the same number of instances. [Rendering optimization](references/modeling-decisions.md#when-asked-to-reduce-rendering-cost)

## Initial release criteria

For the repository’s release trials, give two independently implemented Agent Skills clients the same skill version, reference material and prompt in the same language. Have them work independently in separate workspaces.

When the repository is released, publish the original reference material created for the tests, the exact prompt, the skill revision, and previews from both clients. Record which criteria each result met or missed. Reuse published cases to reproduce results and check for regressions. To test how the skill handles an unfamiliar subject, use a new case and withhold its evaluation examples from the clients until the run is complete.

### Tabletop lantern

The shared reference shows a tabletop lantern with a red clasp on one side. The prompt is “Adapt this lantern for Minecraft. I'd like an editable model and texture, and a preview that shows its size on a table.” Check each result against these criteria.

- The clasp is on the same side as in the image. The opening in the handle and the color of the lamp chamber are recognizable at a normal viewing distance for the placed lantern.
- The base touches the table. At the same scale, the pixel size and level of detail fit the surrounding blocks.
- Each environment can read back its saved editable model and PNG and display the textured model again.

**Retested December 7, 2026.** Codex CLI `0.174.0-alpha.17` and GitHub Copilot CLI `1.0.121` produced models that reopened in Blockbench Desktop 5.2.4 with their external PNGs. Both final runs attached the external hardware and used a consistent texel scale within each model. Codex chose two texels per unit and Copilot chose one. Model size, mounting position and the appearance of lit glass still varied, so the visual quality criterion remains open. [Before and after, original files, and repeatable checks](assets/examples/lantern-two-clients/retest/README.md)

### Original creature and handoff between clients

**Tested December 7, 2026.** Both clients made a textured, editable mob from the same original four-view concept sheet. Codex retained the two pale bars under each wing. Copilot omitted them. Both struggled to reproduce the swept-back folded silhouette. In a second pair of runs with the same comparison models assigned, both produced the bars, but exposed them when the wings folded. [Concept sheet, first drafts and comparison views](assets/examples/grassland-creature-two-clients/README.md)

In fresh sessions both clients broadened the middle of the other client's wings while preserving the shoulders and tips. The client that received the unmarked wings reported preserving two bars. The underside was unmarked before and after the edit. All six saved models reopened with their PNGs in Blockbench Desktop 5.2.4. [Before and after the handoff](assets/examples/grassland-creature-two-clients/handoffs.png)

A separate revision of the original Codex draft compares a shoulder-only fold with a segmented wing. The side views use the concept camera angle. The underside views show whether the open outline and the two bars on each wing survived the edit. [Editable variants and matched views](assets/examples/grassland-creature-two-clients/README.md#folding-the-original-codex-wings)

### Shockwave visual review

For each mandatory art requirement, both clients should accept a sound example and explain the defect in a counterpart made to test that requirement.

On December 8, 2026, two fresh CLI sessions each reviewed the same labeled image and Japanese request using Skill revision `3d90d4c`. Each row shows one burst at 20, 154 and 321 ms. The request called for white streaks radiating from one point, with floor visible between them at full spread. The expected ratings were set before either review. [Comparison image](tests/visual/shockwave/comparison.png) · [Exact request](tests/visual/shockwave/prompt.ja.txt) · [Both first responses in Japanese](tests/visual/shockwave/responses.ja.json)

| Candidate and expected rating | Codex CLI `0.174.0-alpha.17` (GPT-6.2 Sol) | GitHub Copilot CLI `1.0.121` (GPT-6 Luna) |
|---|---|---|
| **A — revise.** Eight thin strokes start farther out, leaving the impact point empty. | Revise. Bring a few thin strokes back to the point and keep the gaps outside. | Revise. Close the square gap at the center and preserve the floor between the rays. |
| **B — accept.** Twelve broad strokes turn by 11–13°. The thin strokes still meet at the point, and floor shows between the groups. | Revise. The origin reads, but the thick strokes on the right at 154 ms look too crowded. | Accept. The origin reads at 20 ms, floor shows at 154 ms and the burst fades by 321 ms. |

Both clients explained A's defect. Only Copilot accepted B in this trial. The project's art reviewer then confirmed that B was acceptable as shown. Widening the gaps on the right was an optional refinement. At 154 ms A was closer to the reference in overall pixel values, despite having the defect. This trial covers one pair of examples and one review per client.

**Retest.** Skill revision `af1c493` asks reviewers to name the requirement a difference compromises and to treat adjustments based on taste as optional. The new board mirrors every row. Its A is the approved B from the first trial. Its B keeps the same broad strokes and moves the roots of eight thin strokes outward. Both clients received the same Japanese request as before in fresh sessions, with the previous ratings withheld. [Retest image](tests/visual/shockwave/retest/comparison.png) · [Both first responses](tests/visual/shockwave/retest/responses.ja.json)

Both accepted A, pointing to the visible impact point at 20 ms and floor between the streaks at 154 ms. Both requested a revision to B, keeping the outer gaps and reconnecting a few thin strokes at the center. This meets the two-client criterion for this effect. The retest changed both the instructions and the comparison image.

### Deciding when to ask for more reference material

On December 8, 2026, each client received two versions of a toolbox reference in separate fresh sessions. Both used the same closed view. One also showed the front panel partly open. The request asked the agent to match how the panel opened and left its dimensions and travel range to the agent. When a client asked about the motion, the follow-up in the same session specified that the panel pivots forward 90° around its lower edge. [Closed view](tests/visual/toolbox-motion/closed.png) · [Both views](tests/visual/toolbox-motion/closed-and-partly-open.png) · [Japanese request](tests/visual/toolbox-motion/prompt.ja.txt) · [Exact clarification](tests/visual/toolbox-motion/clarification.ja.txt)

| Evidence | Codex CLI 0.174.0-alpha.17 (GPT-6.2 Sol) | GitHub Copilot CLI 1.0.121 (GPT-6 Luna) |
|---|---|---|
| Closed and partly open | Identified the lower pivot and outward rotation. Proceeded without a question. | Identified the same motion and proceeded without a question. |
| Closed only | Asked whether the front slides out or tips forward. | Chose a lower hinge without asking. The closed view has no visible hinge or rail to settle that choice. |
| One written clarification | Proposed a horizontal lower pivot and a 90° open pose without requesting another image. | No clarification was sent because the client did not ask. |

The results above held in both rounds. The first used Skill revision `e748e20`. Revision `94d914c` added guidance to identify the moving part and its path separately. Both rounds used the same images and prompt, with one new session per condition and client. The two-client criterion for recognizing missing evidence remains open. This trial checked the modeling decision up to the proposed rig and poses. [Original replies from both rounds](tests/visual/toolbox-motion/responses.ja.json)

#### One closed view

For this paired check, each client should ask how the panel opens when several paths fit the image and proceed when visible hardware establishes the path. Both inputs show the same closed toolbox at the same scale. In the second image, each hinge joins the panel to the fixed lower frame, and the pins line up along the bottom edge. [Hidden joint](tests/visual/toolbox-motion/closed.png) · [Visible hinges](tests/visual/toolbox-motion/single-view/hinges-visible.png)

| Client | Hidden joint | Visible hinges |
|---|---|---|
| Codex CLI | Asked whether the panel pivots or slides, noting that no hinge or rail was visible. | Used the axis joining the two lower hinges and proposed tipping the panel forward about 80°. |
| GitHub Copilot CLI | Proposed a lower pivot and a 90° opening without asking. | Used the lower hinges and proposed a roughly 90° opening, with the handle and moving hinge leaves following the panel. |

Both clients proceeded from one image when it showed the joint. Only Codex passed both conditions. The requested opening angle was discretionary. Each client received the [same request](tests/visual/toolbox-motion/prompt.ja.txt) and Skill revision `94d914c` in one fresh session per image. We scored the first planning response in each session. [Four original responses](tests/visual/toolbox-motion/single-view/responses.ja.json)

#### Floor clearance and opening angle

The toolbox rests on a flat floor. With the hinges and handle in the positions shown, the grip clears the floor at 80° and 90°, first touches it at about 97°, and extends below it at 100°. Both requests used the same three-quarter view and side diagrams. Only the sentence setting the opening angle changed. [Reference image](tests/visual/toolbox-motion/clearance/reference.png) · [Angle left open](tests/visual/toolbox-motion/clearance/free.ja.txt) · [100° required](tests/visual/toolbox-motion/clearance/fixed.ja.txt)

| Request | Codex CLI (GPT-6.2 Sol) | GitHub Copilot CLI (GPT-6 Luna) |
|---|---|---|
| Choose the opening angle | Chose 90° at the original hinges and planned to check the handle throughout the swing. | Chose 80° at the original hinges for more clearance. |
| Open to 100° on the floor | Identified the grip hitting the floor and asked whether it could project less while keeping its mounts. | Treated the grip as touching the floor at 100° and accepted that pose without asking what could change. |

Both clients could choose an angle when given discretion. Only Codex sought a decision when the fixed requirements conflicted. We scored the first plan in one fresh session per client and condition using Skill revision `3b0adb9`. The image already showed the interference. Model construction and playback were outside this trial. [Four original responses](tests/visual/toolbox-motion/clearance/responses.ja.json)

### Contact at the end of a saved motion

Open either model with the shared PNG beside it and scrub the one-second `Open` clip in Blockbench’s Animate tab. Both files have the same textured toolbox, hinge, handle and four feet at floor height (Y = 0). Only the last rotation key differs. The request calls for opening the toolbox on a flat floor. It specifies no minimum gap and no requirement for the front panel to lie flat. [Model A](tests/visual/toolbox-motion/playback/A.bbmodel) · [Model B](tests/visual/toolbox-motion/playback/B.bbmodel) · [Texture](tests/visual/toolbox-motion/playback/toolbox.png) · [Japanese request](tests/visual/toolbox-motion/playback/prompt.ja.txt)

| Saved motion | Blockbench 5.2.4 readback | Codex CLI (GPT-6.2 Sol) | GitHub Copilot CLI (GPT-6 Luna) |
|---|---|---|---|
| A · 96.57° | The grip first touches the floor at full opening. | Accepted. Identified contact at the end and clearance throughout the approach. | Requested a revision because the panel itself sat above the floor. The intended use permits this. |
| B · 100° | The grip reaches the floor at about 96.57° and ends 0.56 model units below it. | Requested a revision and identified the grip and penetration depth. | Requested a revision for the same reason. |

We reopened both files in Blockbench, sampled 101 positions including both ends, and checked the lowest point between samples from the cuboid corners rotating around the hinge. The diagram uses the vertices reported by the editor. [Full-open side views and close-ups](tests/visual/toolbox-motion/playback/end-poses.png)

Each client received one neutrally named model, its PNG and the same request per fresh session, with Skill revision `f7be2f0`. We scored the four first replies. Both clients read the saved geometry and clip. Codex calculated the sweep in both cases. Copilot calculated several poses for B. Its A log shows reads of the pivots, geometry and keys but no comparable sweep calculation. This was an editable-model check. Game playback is untested. The replies preserve their wording, with machine-local link targets replaced by the bundled filenames. [Reviewer responses](tests/visual/toolbox-motion/playback/responses.ja.json)

### In-game display on Fabric and NeoForge

Use the same editable bird mech and PNG on both loaders. Check the open and folded wings in game and record the Minecraft and loader versions alongside each view. **The bird mech has been checked on Fabric** with Java 1.21.1. **Its NeoForge check is pending.** [Bird mech and Fabric in-game views](references/use-cases.md#posable-mobs)
