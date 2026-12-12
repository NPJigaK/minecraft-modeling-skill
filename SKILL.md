---
name: minecraft-modeling-skill
license: See LICENSE
description: Create, revise, or review Minecraft models and textures from images, 3D files, game assets, or written descriptions. Covers posable mobs, placeable blocks, handheld 3D items, wearable equipment, and machines and vehicles as editable models, resource-pack assets, or mod rendering assets. Primarily for Java Edition, with support for specified Bedrock Edition add-ons.
---

# Make Minecraft Models

## Identify the request

- **Review only.** Leave the model, textures, previews and project untouched. Inspect the saved files and the views or motion the user asks about. Use a temporary copy if opening or playing the model could save changes. For clearance, [check the whole moving assembly](references/finish-quality.md#check-clearance-through-a-motion), including attached fittings. Identify the closest part, its minimum gap or penetration, and the pose where it occurs. If the path is uncertain, say what remains unverified. Give a verdict, the supporting observation with its view or pose, and any limits on that verdict. Stop there. The build, correction and delivery steps below apply only when the user requests changes or a new asset.
- **Revision.** Start from the supplied asset. Record the initial state of each feature the user names before editing.
- **Creation.** Establish the intended use, reference and deliverables before building.

## Choose a Target and a Comparison Model

Identify the intended use, viewing distance, moving parts and delivery target. For new standalone work the default is a Blockbench **Generic Model** (`meta.model_format: free`) with an external PNG. For revisions, keep the existing editable format by default. A specified destination determines the runtime format. Prioritize Java Edition and follow Bedrock conventions for a requested or existing add-on. [Verified inputs and targets](README.md) · [Editable formats](references/modeling-decisions.md#choose-an-editable-format)

Follow explicit requirements first, then the actual project's conventions, then the closest relevant finished example. Choose by role, build, expected viewpoint, and style. Before modeling, view one strong finished example. If project examples are weak or absent, actively look for a closer example in vanilla or other Minecraft work. Compare the draft with that example at the intended scale before detailing. Use other examples for specific questions such as a grip, joint, or material. For internal structure, rely on actual files or the author's documentation. [Choose a comparison model](references/modeling-decisions.md#choose-a-comparison-model)

For a bundled 3D example, use the preview to judge its appearance and inspect the `.bbmodel` with its sibling texture PNG for geometry, hierarchy, pivots and UVs. Choose the example that fits the job. [Small prop](assets/examples/field-satchel/satchel.bbmodel) · [Placeable lantern](docs/examples.md#placeable-object-example) · [Handheld shield](assets/examples/rx78-shield/rx78-shield.bbmodel) · [Compare three handheld drafts](docs/examples.md#choosing-an-ai-model). For a 2D inventory icon, check the [native 16 × 16 icon and its 8× preview](docs/examples.md#field-satchel-model-and-inventory-icon). Judge the openings and color separation at native size.

The [white shockwave example](assets/examples/rx78-hammer-shockwave/README.md) shows how a transparent sprite changes as it spreads and fades. Compare the starting shape, the widest spread and the fade. Use the local player when you need to see how the motion settings affect the painted texture.

For **wearable equipment**, a request such as “use high for this armor” selects the **worn silhouette**. **Low** uses the exact shape and size of the corresponding equipped vanilla piece. **Medium** (default) allows modest projections like the RX-78-2 shoulder caps. **High** allows armor to make the wearer look substantially larger. Keep the wearer's body scale and joint positions. [Wearable silhouette presets](docs/examples.md#wearable-silhouette) · [Compare the three finished RX-78-2 models](docs/examples.md#wearable-armor-examples)

Choose **shape detail** independently, within the selected silhouette. Shape detail defaults to **high** for new models. At high, retain distinctive curves, tapers and recesses visible at play size. At **medium**, use broad planes, visible steps and clusters of painted pixels that describe the material. At **low**, use the simplest volumes that still read as the subject. Preserve identifying shapes, openings and required motion at every level. Apply the treatment within the project's art direction. [Visual preset examples](docs/examples.md#shape-detail)

For a medium-detail vanilla-style placeable object, compare with the tabletop lantern's stepped frame, clustered pixels, and recesses at play distance. [Placeable object example](docs/examples.md#placeable-object-example)

When revising a high-detail draft toward a blockier Minecraft look, use medium as the starting point. Preserve colors, part positions and texel density unless the user asks to change them.

| Use | Decide first | Check at the intended size |
|---|---|---|
| Posable mobs and characters | Representative poses, moving parts and pivots, and identifying features | View the resting and moving model from normal play distance. [Glider model and in-game motion](assets/examples/grassland-creature-two-clients/README.md#in-game-wing-motion) · [Posable mobs](references/use-cases.md#posable-mobs) |
| Placeable blocks | Contact surface, occupied dimensions, facing, and other states used in play | Check contact, scale, and occlusion beside the supporting surface and nearby blocks. [Placeable blocks](references/use-cases.md#placeable-blocks) |
| Handheld 3D items | Grip, tip direction, and features visible to the player | Check the hand in first and third person. For in-game assets, also check recognition in the inventory and any active-use display. [Handheld 3D items](references/use-cases.md#handheld-3d-items) |
| Wearable equipment | Equipment slot, body attachment, and the poses it follows | Check fit and clearance on the wearer at rest and during a representative action. [Wearable equipment](references/use-cases.md#wearable-equipment) |
| Machines and vehicles | Mounts, articulated parts, and operating states | Check the mounts and clearance at rest and during a representative operation or movement. [Service arm model and grip sequence](docs/examples.md#floor-mounted-machine-example) · [Machines and vehicles](references/use-cases.md#machines-and-vehicles) |

Derive overall scale and any part-specific adjustments from the intended use. Use the original dimensions as a guide when they help. Check each requested use if the same asset can be carried, placed, or displayed in several ways. If a missing use or destination changes the necessary output, ask only for the decision needed to proceed. [Use-case workflows](references/use-cases.md) · [Set the in-game size](references/modeling-decisions.md#set-the-in-game-size)

## Build from Reference Material

- **Revision or adaptation.** Inspect the supplied model and texture from several angles. Preserve usable source geometry, UVs, textures, and rig parts and [edit what the request or its dependencies require](references/modeling-decisions.md#revise-a-prototype). For an adaptation, start from the source silhouette, colors, and equipment. Adjust geometry or painted details to retain its identifying features at play distance. Add anatomy or equipment only when supported by the source or requested, including painted details that would read as new parts. If the user asks to reduce rendering cost, follow the [optimization and measurement procedure](references/modeling-decisions.md#when-asked-to-reduce-rendering-cost).
- **Existing subject named without a reference.** Find and view its standard official depiction. Use a different form when the user specifies it. Follow the user's instructions when different references serve different purposes.
- **Original design from text or a sketch.** Produce one coherent first draft when the purpose is clear. Add details that serve that purpose and check that the visible parts imply the intended function. [Adding details to an adaptation or a new design](references/modeling-decisions.md#adding-details-to-an-adaptation-or-a-new-design)
- **Engine or game assets.** Inspect the available mesh, linked materials, textures, and any rig or clips relevant to the request. Check existing exports. Use the mesh to settle proportions and depth. For a cooked asset, verify the reader resolves the intended geometry and material with its companion files. Reproducing observed motion is possible from visual evidence. Transferring a particular rig or clip needs that source data. [UE 4.27 worked example](assets/examples/rx78-beam-rifle-model-comparison/README.md#working-from-the-unreal-asset)

For each requested change or feature to retain, record **feature, revealing view or pose, before, after, result**. Compare the same view of the textured source and reopened edit. Call a feature **preserved** only when visible and consistent in both. If a clear view shows it missing on receipt, record **absent** and ask whether to restore it. If the view cannot establish either state, mark it **unverified** and seek a revealing angle or the source file. Report a lost, restored or deliberately changed feature explicitly. When several revisions exist, identify the exact incoming and outgoing files before comparing. [Glider handoffs with and without the requested wing markings](assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff)

Fill unseen surfaces from adjacent material when the design is clear. If missing or conflicting evidence changes an identifying feature, silhouette or requested motion, ask the smallest question that resolves the choice. A written description of what moves and how is enough when it defines the requested poses. Ask for a specific view, clip or part export when matching the appearance or construction still depends on it. Continue on the supported portions while the choice is open.

When matching an existing mechanism, identify the moving part and its path separately. A visible joint, a change of pose or a description can distinguish plausible paths. If several paths still fit a single pose, ask which motion to use before choosing the rig.

Keep mounting points established by the reference or target project. A moving part can come to rest against a support when no gap is required and it reaches that pose without passing through the surface. If contact is hard to judge by eye, check the saved geometry against the support along the motion. For interference, first adjust a detail the user left open, such as the range of travel, and check the motion again. If the required pose and intended placement still conflict, show where contact occurs and ask which constraint may change.

Model and texture the surfaces visible in normal use, in the requested poses and between them. Include a temporary effect or a concealed mechanism when the requested display state, animation or cutaway shows it. Preserve usable existing parts during revisions. [Operating states](references/use-cases.md#machines-and-vehicles)

Block out the main shapes and colors. Compare the draft with the source from a similar viewpoint at equal subject height. Check proportions, openings, and which side and part each distinguishing feature attaches to. Account for perspective in single images. Use geometry for projections that change the silhouette. For thin parts, try supported planes or transparency and inspect both sides in the required poses.

Paint surface markings and material cues into the texture. Let geometry provide the silhouette unless inked outlines are requested or part of the project's style. In photos, distinguish the subject's color, pattern and emission from incidental lighting, reflections and shadows. Use the target's existing emissive rendering where applicable. [Material and texture examples](references/finish-quality.md)

Use an explicitly requested texel density. Otherwise match comparable assets in the target project, or use the chosen style reference for standalone work. State the working density. For standalone vanilla-style work with standard 16× blocks and no density specified, start with one texel per model unit at 16 units per block. Allocate UVs from each face's dimensions and keep comparable surfaces at the chosen density. Where a density is specified, preserve it on the faces it covers. Elsewhere, consider a local adjustment if the project calls for it or an identifying feature still disappears after shape and color adjustments. Compare the result at display size. Share or mirror UVs only where the two sides are known to show equivalent details. [Texture resolution and dimensions](references/modeling-decisions.md#choose-texture-resolution-and-dimensions) · [Facial expressions and lettering at play size](references/finish-quality.md#paint-at-the-working-pixel-scale)

## Finish a Posable Model

For a new rig, choose a rest pose that makes the moving parts easy to select and pose. When reusing a rig, preserve the rest pose its animations depend on. Pose the saved model for the preview using its joints.

Use the target's required skeleton. For a new flexible part, choose joint positions and count to reproduce the reference silhouettes in representative and intermediate poses at play distance.

Group parts that move together and put the pivots at their joints. Use descriptive editable names while preserving the names or IDs that project files and animations reference. Use source clips, when available, to understand the hierarchy and path of motion. Check representative poses and the path between them when the movement is established, even if the editable deliverable needs no playback clip. Check that mounts stay attached, parts clear one another, and revealed surfaces are textured.

For free posing, prefer moving the same parts through the poses so their markings follow the surface. [Folding a wing with markings on its underside](references/modeling-decisions.md#check-joints-and-poses)

For poses that depend on several coordinated joints, save named poses when the format supports them and recall them after reopening the model. A simple hinge usually needs a clear part name and a correct pivot.

Create or transfer clips when playback or animation transfer is requested. Check the requested path and timing through the editor or the game's actual playback path. For a replacement, preserve the interfaces the existing motions rely on and verify those motions as well.

## Render in an Existing Project

For changes to an item with a dedicated inventory icon, follow the [slot-size comparison and icon guidance](references/use-cases.md#handheld-3d-items).

Identify the version, loader, asset entry points and display states from the actual project. Follow its supported loaders and existing rendering or generation pipeline. For generated assets, revise the source and regenerate. [Check the in-game output](references/modeling-decisions.md#check-the-in-game-output)

Connect the model to existing renderers, attachment points and animation states as needed to show the requested appearance and motion. Follow the documented or observed behavior. Gameplay design belongs to the project's mod development workflow.

Reuse the existing rendering method and dependencies when they support the requested result. Authoring tools can be chosen separately. If integration requires a new mandatory runtime dependency that the user has yet to authorize, describe what it enables and confirm before adding it.

## Deliver and Verify

For standalone work, normally deliver the editable model, its PNG textures and one finished preview. Follow explicit delivery or preview requirements. Include intermediate images, support scripts and detailed reports when requested.

Include a one-line credit in the delivery message or accompanying credits for paid or unpaid client work that the Skill helped create or revise, such as “Made with NPJigaK/minecraft-modeling-skill.” Credit is optional for inspection-only work and for your own project. [License terms](LICENSE)

Before delivering the first draft, reopen the model from the delivery folder with its supplied textures. At the intended display size, check that the defining shapes, markings and materials read as requested in the relevant views and poses. Read the part and group names in the reopened hierarchy and compare them with the intended or inherited names, including punctuation and non-English text. Preserve identifiers used by rigs or animations.

Capture the finished preview from that reopened model in the specified environment, or use a renderer that reproduces the required appearance when none is specified. Match the main pose and viewpoint to the concept when available. Include any other views central to the request in the same preview. After a correction, save, reopen, recheck the affected features and retake the preview. If the target needs an export, regenerate it from the editable source and use the verified export for an in-game preview. [Choosing a renderer](references/modeling-decisions.md#validate-in-the-development-environment)

Inspect the intended mounts and texel density along both UV axes. The [bundled checker](scripts/check_model.py) measures supported Generic Model v5 cuboids with per-face or Box UVs and mesh surfaces. For skipped elements or other formats, use an equivalent check on the saved geometry and UVs and report any remaining gaps. Compare renders at intended scale and distance. Keep camera and scale fixed for pose comparisons. For integration, build the project and verify actual rendering, states and requested motion in a dedicated development environment. [Saved model checks](references/finish-quality.md#check-the-saved-model) · [Validation methods](references/modeling-decisions.md#validate-in-the-development-environment)

With the deliverables, briefly report the comparison example, the checks performed and the file, view or pose supporting each result. Mention consequential assumptions, density adjustments and relevant unverified items. If an external source materially informed a decision, link directly to the primary source and include the revision or timestamp when relevant. [Handoff examples](references/finish-quality.md#report-what-you-verified)

When marking a candidate for revision, identify the requested feature, intended use or aspect of the project's style or conventions that the difference compromises. Accept variations that preserve those requirements at the intended viewing size. If a further adjustment would be a matter of taste, describe it as optional.

When reviewing a saved model, compare its reopened view with a comparable finished example and any submitted preview. For visible fittings that should be attached, locate the mounting face and its support on the candidate. Check contact in the geometry or from an angle that shows any gap. If a measurement skips a part or a tool fails, try another available view or measurement and identify any contact you still cannot verify. Require an extra preview only when the intended use depends on what it would show.

For creation or revision, correct unmet requirements and check the saved result again. If you still cannot meet the requirement, hand over the editable model and its texture as a **draft requiring revision**. In the delivery message, briefly state what you verified and what still differs from the requirement. Identify the part, view, or pose where the next agent can see the issue.

When a replacement still requires revision, deliver it as a separate editable candidate. After testing, a normal game launch should still display the existing model with its texture. If the user explicitly asks to see the work in progress in-game, enable the candidate in the project's development environment and tell them how to view it there.
