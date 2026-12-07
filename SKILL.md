---
name: minecraft-modeling-skill
description: Create or revise Minecraft models and textures from images, 3D files, game assets, or written descriptions. Covers posable mobs, placeable blocks, handheld 3D items, wearable equipment, and machines and vehicles as editable models, resource-pack assets, or mod rendering assets. Primarily for Java Edition, with support for specified Bedrock Edition add-ons.
---

# Make Minecraft Models

[日本語](SKILL.ja.md)

## Choose a Target and a Comparison Model

Identify the model's in-game role, viewing distance, moving parts, and delivery target. An explicit destination determines the output format and integration work. “Minecraft-like” on its own specifies an appearance. For a new standalone model with no other format specified, use a Blockbench **Generic Model** (`meta.model_format: free`) and an external PNG. For a revision, keep the existing editable format by default. Follow the target's actual format when the destination is known. Java Edition is the primary target. Follow Bedrock conventions when specified or when working in an existing Bedrock add-on. [Verified inputs and targets](README.md) · [Choosing an editable format](references/modeling-decisions.md#choose-an-editable-format)

Follow explicit requirements first, then the actual project's conventions, then the closest relevant finished example. Choose by role, build, expected viewpoint, and style. Before modeling, view one strong finished example. If project examples are weak or absent, actively look for a closer example in vanilla or other Minecraft work. Compare the draft with that example at the intended scale before detailing. Use other examples for specific questions such as a grip, joint, or material. For internal structure, rely on actual files or the author's documentation. [Choose a comparison model](references/modeling-decisions.md#choose-a-comparison-model)

| Use | Decide first | Check at the intended size |
|---|---|---|
| Posable mobs and characters | Representative poses, moving parts and pivots, and identifying features | View the resting and moving model from normal play distance. [Posable mobs](references/use-cases.md#posable-mobs) |
| Placeable blocks | Contact surface, occupied dimensions, facing, and other states used in play | Check contact, scale, and occlusion beside the supporting surface and nearby blocks. [Placeable blocks](references/use-cases.md#placeable-blocks) |
| Handheld 3D items | Grip, tip direction, and features visible to the player | Check the hand in first and third person. For in-game assets, also check recognition in the inventory and any active-use display. [Handheld 3D items](references/use-cases.md#handheld-3d-items) |
| Wearable equipment | Equipment slot, body attachment, and the poses it follows | Check fit and clearance on the wearer at rest and during a representative action. [Wearable equipment](references/use-cases.md#wearable-equipment) |
| Machines and vehicles | Mounts, articulated parts, and operating states | Check the mounts and clearance at rest and during a representative operation or movement. [Machines and vehicles](references/use-cases.md#machines-and-vehicles) |

Derive overall scale and any part-specific adjustments from the intended use. Use the original dimensions as a guide when they help. Check each requested use if the same asset can be carried, placed, or displayed in several ways. If a missing use or destination changes the necessary output, ask only for the decision needed to proceed. [Use-case workflows](references/use-cases.md) · [Set the in-game size](references/modeling-decisions.md#set-the-in-game-size)

## Build from Reference Material

- **Revision or adaptation.** Inspect the supplied model and texture from several angles. Preserve usable source geometry, UVs, textures, and rig parts and edit what the request or its dependencies require. For an adaptation, start from the source silhouette, colors, and equipment. Adjust geometry or painted details to retain its identifying features at play distance. Add anatomy or equipment only when supported by the source or requested, including painted details that would read as new parts.
- **Existing subject named without a reference.** Find and view its standard official depiction. Use a different form when the user specifies it. Follow the user's instructions when different references serve different purposes.
- **Original design from text or a sketch.** Produce one coherent first draft when the purpose is clear. Add details that serve that purpose and check that the visible parts imply the intended function. [Adding details to an adaptation or a new design](references/modeling-decisions.md#adding-details-to-an-adaptation-or-a-new-design)
- **Source in a game or engine project.** Inspect the available meshes, linked materials and textures, and relevant motion data. Check the project's existing exports and available export options when they could supply needed data. For cooked Unreal assets, identify the version, keep the companion files together, and check that the reader resolves the intended LOD and material. Use the mesh to settle proportions or depth that images leave unclear. Recreate the appearance when the available views establish it. Transferring an actual rig or animation clip requires its source data or an export that contains it. [UE 4.27 worked example](assets/examples/rx78-beam-rifle-model-comparison/README.md#working-from-the-unreal-asset)

When asked to keep a feature, inspect the received model with its texture in the pose that reveals it. If the preview omits that face, turn the model over, render the missing view, or inspect the pixels its face UVs actually use. When “inner” could mean the underside or the area near the root, distinguish the markings on each face from raised parts. Ask which feature the user means if several still fit. If the feature is missing, describe what you found and confirm whether to keep the received appearance or restore it. Request a specific view or source file only if restoration needs more evidence. Proceed with independent edits. Before reporting preservation, compare the original and saved revision from the same view and pose.

Extend a nearby color or pattern over an unseen surface when that choice leaves the design intact. If a missing view or a conflict changes a distinguishing feature, silhouette, or required motion, request the smallest thing that resolves it, such as one angle, a short clip, or an export of the affected part. Continue on the confirmed parts. Leave the affected decision open until there is evidence or the user authorizes an approximation.

Block out the main shapes and colors. Compare the source and draft from the same side at equal subject height to check proportions, openings, and the side and attachment point of identifying features. Use geometry where a protrusion changes the silhouette. For thin parts, try planes or transparency if the target supports them, and check both sides and required poses. Paint surface markings and material cues into the texture. For a photo, distinguish material colors, markings, and intentional emission from incidental scene light, reflections, and cast shadows. For a source that emits light, use the target's existing emissive rendering when supported. [Worked examples of proportions, attachments, and materials](references/finish-quality.md)

Choose and state a working texel density from the project or comparison asset at the intended scale. For a standalone vanilla-style model beside standard 16× blocks, start with one texel per model unit at 16 units per block. Allocate UVs from each face's dimensions and keep comparable surfaces at the chosen density. Adjust it locally when the project calls for it or when an established feature still disappears after shape and color adjustments. Compare the result at display size. Share or mirror UVs only where the two sides are known to show equivalent details. [Texture resolution and dimensions](references/modeling-decisions.md#choose-texture-resolution-and-dimensions)

## Finish a Posable Model

Group parts that move together and put the pivots at their joints. Use descriptive editable names while preserving the names or IDs that project files and animations reference. Use source clips, when available, to understand the hierarchy and path of motion. Check representative poses and the path between them when the movement is established, even if the editable deliverable needs no playback clip. Check that mounts stay attached, parts clear one another, and revealed surfaces are textured.

When a characteristic silhouette depends on several joints working together, save the representative poses by name in the editable model if its format supports it. Reopen the delivered model and recall each pose by name to check it against the reference. For a simple hinge, a clearly identified moving part and a correctly placed pivot are usually sufficient.

Create or transfer clips when playback or animation transfer is requested. Check the requested path and timing through the editor or the game's actual playback path. For a replacement, preserve the interfaces the existing motions rely on and verify those motions as well. [Joint and pose examples](references/modeling-decisions.md#check-joints-and-poses)

## Render in an Existing Project

Identify the target version and loader from the build configuration, mod metadata, dependencies, and similar implementations. Trace the matching assets, model and texture loading, client registration, and display contexts or state through the actual project. Follow the supported loader routes and include optional variants where the project's convention calls for them. If the project generates assets, edit its original generation inputs and regenerate through its existing process. [Check the in-game output](references/modeling-decisions.md#check-the-in-game-output)

Reuse the existing rendering method and dependencies when they support the requested result. Authoring tools can be chosen separately. If integration requires a new mandatory runtime dependency that the user has yet to authorize, describe what it enables and confirm before adding it. Keep integration within the requested appearance and motion. When a new entity or gameplay feature is explicitly requested, use the project's procedures for that work.

## Deliver and Verify

For standalone work, normally deliver the editable model, PNG texture, and one finished preview. Combine angles, states, or poses in a montage when needed. Include ancillary scripts or detailed quality reports when requested. For a known target, keep the editable source usable and re-export the game assets when both are needed. Use rerunnable checks to read and render the saved files without requiring Blockbench. Verify texture links, the imported or exported shape, and required poses or motion from those files. Check a specified editor when editor compatibility or playback is required.

For saved **Generic Model v5 cuboids with per-face UVs**, run the bundled [model checker](scripts/check_model.py) at the chosen baseline density to inspect attachments and U/V density. For other formats, inspect transformed geometry and UVs. Render the saved result and compare with the chosen finished example at the same world scale and typical viewpoints. Review the texture at normal display size and confirm that identifying features and materials read. Keep camera and scale fixed when comparing poses. For integration, build the target project and verify actual rendering, relevant states, and requested motion in a dedicated development environment. [Saved model checks](references/finish-quality.md#check-the-saved-model) · [Validation methods](references/modeling-decisions.md#validate-in-the-development-environment)

With the deliverables, briefly report the comparison example and what you verified. Note consequential assumptions, density adjustments, and any unresolved gaps in the source evidence or verification. If an external source materially informed a decision, link directly to the primary source and include the revision or timestamp when relevant.

If a check reveals an unmet requirement, revise the model and check the saved result again. If you still cannot meet the requirement, hand over the editable model and its texture as a **draft requiring revision**. In the delivery message, briefly state what you verified and what still differs from the requirement. Identify the part, view, or pose where the next agent can see the issue.

When a replacement still requires revision, deliver it as a separate editable candidate. After testing, a normal game launch should still display the existing model with its texture. If the user explicitly asks to see the work in progress in-game, enable the candidate in the project's development environment and tell them how to view it there.
