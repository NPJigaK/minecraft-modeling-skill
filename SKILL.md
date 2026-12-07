---
name: minecraft-modeling-skill
description: Create or revise Minecraft models and textures from images, 3D files, or written descriptions. Covers posable mobs, placeable blocks, and handheld 3D items for delivery as editable models, use in Java Edition resource packs, or rendering in mods using loaders such as NeoForge and Fabric. Also covers Bedrock Edition add-ons when the target is clear.
---

# Make Minecraft Models

[日本語](SKILL.ja.md)

## Choose a Target and a Comparison Model

Identify what the model will represent in the game, where players will see it from, and which parts will move. The same light could be a handheld tool or a mob that stands on the ground, changing both the model format and the surfaces players see. See the [support table in the README](README.md) for verified inputs and targets.

| Use | Decide first | Check the result |
|---|---|---|
| Posable mobs, characters, and vehicles | Representative poses, moving parts and their pivots, and features that remain recognizable at rest and in motion | Compare the model at rest and in motion from normal play distance. [Posable mob examples](references/use-cases.md#posable-mobs) |
| Placeable blocks | Placement surface, occupied dimensions, and states used in play, such as orientation and connections | Check contact with the ground, scale, and occlusion from an angle that shows the base and nearby blocks. [Placeable block examples](references/use-cases.md#placeable-blocks) |
| Handheld 3D items | Grip, direction the tip points, and features visible to the player | Compare how it sits in the player's hand in first and third person. For in-game integration, check that it is recognizable at inventory size. Also check any alternate display used while the item is active. [Choosing an icon and handheld item examples](references/use-cases.md#handheld-3d-items) |

When a request spans several uses, such as an item that can be carried and placed as decoration, check how it looks in each use.

- **In an existing project**, identify the target version and loader from the build configuration, mod metadata, dependencies, and similar implementations. For visual comparison, choose one model from the same mod with a similar role, build, and viewing distance. Choose a vanilla model if the mod has no suitable example. If integration is part of the request, see [Render in an Existing Project](#render-in-an-existing-project).
- **For standalone work**, choose a vanilla model of a similar type and purpose for comparison. For a new model with no target yet, default to a Blockbench **Generic Model** (`meta.model_format: free`) saved as a `.bbmodel` and a painted PNG texture. If in-game integration is requested and the intended use affects the format, ask only what you need to make that decision, such as whether it is a handheld tool or a mob that moves through the world.
- Java Edition is the primary target. Follow the Bedrock Edition setup when it is specified or when working on an existing Bedrock add-on. Some Java Edition mods use `.geo.json` internally, so check the project to determine the edition and rendering method.
- **Follow the user's explicit format requirements.** If no format is specified, keep the editable format of an existing model and use the target's rendering method for new work with a known destination. A supplied 3D file may be reference material, so determine the input and delivery formats independently. If editing and in-game integration are both requested, provide the necessary editable files and game assets. [Choose an editable format](references/modeling-decisions.md#choose-an-editable-format)
- Follow the user's explicit requirements for style, original proportions, colors, parts to retain, and other specified details. Use the comparison model to guide the remaining choices. If the target cannot support a requested effect, explain which parts of it will change.

For **in-game size**, follow explicit instructions such as “one block across with the wings open” or “small enough to fit in the palm of a hand.” For unspecified dimensions and proportions, use the original's real size and models with a similar purpose as guides. Adjust overall scale or the size of individual parts as needed. Check that recognizable features read from typical viewpoints and that the model fits its intended uses, such as being held, sitting on a stand, or appearing alongside its companions. [Choose a comparison model](references/modeling-decisions.md#choose-a-comparison-model) · [Examples of resizing a model](references/modeling-decisions.md#set-the-in-game-size)

## Build from Reference Material

When revising an existing model, inspect the model and textures specified for the change. Start from the current shape, colors, and moving parts, and revise the requested areas and any parts that need to change with them.

When asked to adapt a finished image or 3D model to Minecraft, base the first draft's silhouette, colors, and equipment on the provided references and the request. Use your judgment to add cuboids, thicken thin parts, or redraw patterns so the original features read at normal play distance. Treat new equipment or anatomy inspired solely by the subject's name or the comparison model as a proposed change to the original design. Apply the same judgment to texture-only additions if they look like new eyes, sensors, or other features.

If the user asks you to adapt something into a reconnaissance aircraft, finish a design from a sketch, or create a model from a written description, you can add features to the first draft within the purpose they gave you. Check the functions players will infer from visible parts against the request or the game's specifications. For example, a character that carries books could have a rack with visible books. Add an arm that picks up books automatically if that behavior is intended. [Examples of deciding what to add or omit](references/modeling-decisions.md#adding-details-to-an-adaptation-or-a-new-design)

For images, distinguish visible shapes and colors from parts hidden in the view. If a 3D file is available, inspect it from several angles and check its geometry, materials, textures, and moving parts as far as the import allows. Proceed when another view or an included texture resolves a question.

**When references disagree**, follow the user's directions about which source to use for each purpose, such as matching the colors to a specific image. If no source takes priority, ask only when the choice changes a feature that distinguishes the subject. For example, if a red emblem on the left wing identifies the aircraft in the image and the same area is blank in the 3D model, ask “Should I keep the red emblem on the left wing?” Keep working on the shared fuselage and wings in the meantime. For a difference like the number of scratches, simplify the scratches for normal play distance and include them in the first draft. If a scratch identifies the individual subject, handle it like the emblem.

For parts you cannot verify from the references, consider how the choice will affect the finished model.

- **For surface details**, continue the adjacent colors or patterns naturally into the first draft. For example, if you cannot see a seam on the underside of an arm, carry the visible outer color around the arm. Add new emblems or equipment only when the design calls for them.
- **If the choice changes a distinguishing feature, silhouette, or required motion**, ask once for a view from an angle that helps resolve that part or for a description. For example, a protrusion above the shoulder could be a wing, which needs an attachment point and range of motion, or stationary cargo, which needs a position on the back. While waiting, keep working on the body and colors common to both interpretations. If the user asks you to fill in the gaps, make choices within that scope and note any assumptions that affect the result alongside the preview.

Start by identifying the features that distinguish the original from similar subjects, such as equipment on one side, the position of the mouth, or a distinctive color arrangement. Use the comparison model to gauge how to convey build, detail density, and in-game scale. Preserve the original's distinguishing features while blocking out the main shapes and colors, then revisit those features at the intended size on screen.

| Feature | What to try first | When to revise |
|---|---|---|
| Nose, beak, or equipment that protrudes in profile | Use cuboids to define the silhouette. Angle parts as the target format allows. | Adjust the protrusion or position if the profile looks like a different subject or loses what sets it apart. |
| Wing membranes, thin decorations, and parts used to change expressions | Separate them from supports and joints, then try planes, transparency, or swappable textures as the target format allows. | Test the required views and states if a part disappears from behind, looks too thick when folded, or breaks up when it closes. |
| Color boundaries, bolts, and scratches | Paint them as distinct areas of color in the texture. | Try geometry for a protrusion that affects the silhouette. Adjust color contrast or width if an important mark gets lost at normal play distance. |
| Parts that move independently | Group the parts that move together and place each pivot at the actual joint. | Change the pose and fix any gaps at the attachment point, intersecting parts, or exposed unpainted surfaces. |

Before detailing, frame the blockout and the reference at equal subject height from the same side. Measure where the dominant mass starts and ends and how much of the silhouette an important opening occupies, as fractions of the subject's own height or width. If a large area loses space to its support, correct that proportion or explain the readability trade-off. Describe the side **and its mounting point** for a one-sided feature. Use a non-mirrored editor view to check that the mount and the other identifying landmarks can be seen together as in the reference.

Choose a working pixel scale from a comparable project asset. For standalone vanilla-style work beside standard 16× blocks, start with one texture pixel per model unit at 16 units per block. Allocate UV space by each face’s actual width and height before packing the atlas. Paint neighboring pixels into deliberate shapes. Give each material a readable value pattern and reserve the strongest contrast for identifying features. Inspect the actual texture at normal display size and revise flat fills, repeated noise, or highlights that obscure the form. [Worked examples of art direction, mounting, and pixel scale](references/finish-quality.md)

## Finish a Posable Model

For a new standalone posable model, the default is an editable model whose joints can reproduce the original's representative poses. Include animation clips only when the user also requests playback or animation transfer. Use any clips in the source file to understand the joint hierarchy, pivots, and extremes of the motion. For example, compare folded and open wings by temporarily rotating the joints of the same saved model. In both poses, check that the wing roots stay attached to the body and that wing orientation and silhouette match the original poses.

When the user requests movement over time, such as “play the wings opening” or “keep the original idle and walk animations,” make or transfer the requested motions and verify the paths and timing between poses. If playback is requested in the editor, check the editable file. If playback is requested in the game, also check registration and the connection to game state. When replacing an existing model, keep the parts and pivots referenced by the existing animations and check the poses through the existing playback path. [Joint and pose examples](references/modeling-decisions.md#check-joints-and-poses)

## Render in an Existing Project

Choose one similar model from the project and trace model and texture loading, client-side registration, and the state supplied during rendering through the actual code and assets. Integrate the requested appearance using the rendering method you found. [Check the in-game output](references/modeling-decisions.md#check-the-in-game-output)

**Authoring tools and runtime dependencies.** Use the existing rendering method or installed libraries when they meet the request. Choose tools for authoring tasks such as model conversion and previews as needed. If the finished mod needs a new required library to launch or render, proceed when the request already specifies that dependency. Otherwise, explain what appearance and motion the existing setup can reproduce, what the dependency would enable, and what players would need in their installations, then confirm once before adding it.

For a placeable block, trace which model the actual block state selects. For a handheld item, trace model selection for the target version and the item's display contexts. Use the existing resource references when they are sufficient for a visual replacement. If the new appearance calls for changes to collision or item behavior, check the request and the existing specifications.

- **When replacing an existing model**, the work is complete when the target shows the new geometry and texture and both the requested and retained motions work. Adjust the renderer or the mapping from state to pose as needed. For example, closing a crab's claws in response to an existing attack state is part of rendering. The choice of attack target and the amount of damage are gameplay rules.
- **When the user also requests a new mob**, use this skill for modeling and rendering. Follow the project's procedures for the rest of the implementation, including new entity registration. Match the scope of natural spawning, behavior, and drops to the request or to the existing specifications. After building, check the appearance and required motion in the development client, for example by summoning the new mob.

## Deliver and Verify

For standalone work, prefer checks the agent can rerun in its local development environment. Read the saved deliverable and included textures back from disk. Check texture references, part hierarchy, pivots, and any required poses or keyframes as applicable to the format. Make these checks runnable without Blockbench installed.

On saved **Generic Model v5 cuboids with per-face UVs**, run the bundled [quality checker](scripts/check_model.py) with the chosen pixel scale. Inspect which pieces form separate assemblies, whether each intended mount touches its support, and the reported U and V density on visible faces. Repair unintended gaps, stretched pixels, and unexplained changes of scale, then rerun the check and render the saved result. For other formats, use their transformed geometry and UVs to inspect the same properties. Review intentional gaps and effects in the final view. [How to measure and interpret the results](references/finish-quality.md#check-the-saved-model)

Render the deliverable itself with a local tool that supports the features used in the target format. Give the user previews from angles that show important features and from angles where those features are easy to miss. When comparing poses, keep the viewpoint and scale fixed while moving the posable parts. If opening the model or playing animations in a specific editor was requested, also check in that environment. [Validation methods and what they can verify](references/modeling-decisions.md#validate-in-the-development-environment)

**Style and fidelity criteria.** At the expected viewpoints, display sizes, and poses, check that the silhouette and colors that distinguish the subject are recognizable and that the model can reproduce the requested motion. Compare it side by side with the chosen model to check whether pixel size and detail density fit. If seeing the item up close in the player's hand is part of its use, include that size in the review. Once these checks pass and the work follows the user's requirements and the project's conventions, choose how to divide the cuboids and paint the seams to suit the model. [Examples and how to make modeling decisions](references/modeling-decisions.md#evaluate-style-and-fidelity)

Inspect the textured render alongside the source at equal subject height for proportions and material cues. Then place it beside the comparison asset at the same world scale for play-size readability. If a highlight resembles a new emblem, a frame hides the subject's dominant surface, or a side feature disappears in the reference view, revise and render that view again. In the handoff, report any remaining density outliers, where they fall, and whether the pixels actually drawn there affect the result.

Standalone work is complete when the model and textures are delivered in the requested format and you can verify the appearance and required poses from the saved files. For integration, build the target project and check the actual rendering in a dedicated development environment. For requested movements, compare the model at rest and in motion. With the deliverables, briefly state which model you used for comparison, how you represented the important features, and what you verified. If you could not preview the model or launch the game, report the checks you could perform and what remains unverified.
