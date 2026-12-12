# Finish a model at play size

## Decide what the player should see

Use a comparison asset for scale and visual density, and the subject reference for identifying features. Before refining small details, compare proportions, openings, and markings in matching views of the reference and the saved model at the intended size.

Cobblemon's Porygon2 provides a concrete example. Its projecting bill is a 4 × 2 × 5 solid. Eyes, pupils and closed-eye parts use planes. In a different project, a fixed marking can be painted directly onto the body. Choose the representation according to what has to project, move or change expression. Cobblemon's Charmander tutorial uses a 16× pixel-density setting when creating a texture. This describes that project's workflow. [Porygon2 model at a fixed revision](https://gitlab.com/cable-mc/cobblemon/-/raw/b2167a99028f940acdbfa99be7e12d4faa5d902b/common/src/main/resources/assets/cobblemon/bedrock/pokemon/models/0233_porygon2/porygon2.geo.json) · [Cobblemon modeling tutorial, steps 4 and 6](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)

## Paint at the working pixel scale

Check the expression from the reference angle at normal play distance. If it reads differently, try changing the placement of the relevant pixels at the working density while preserving facial proportions and distinctive asymmetry.

Check lettering on the textured model at its intended viewing distance. For text that identifies the model or needs to be read, start with the source placement and size, then adjust strokes, spacing, or size at the working density as needed. Color and simplified rows of ink can convey decorative text.

Check fine decoration up close and at the intended display size. The RX-78-2 lens comparison illustrates the trade-off between a visible fine line and the legibility of the broad yellow face and dark center. [RX-78-2 lens comparison](../assets/examples/rx78-beam-rifle-model-comparison/README.md#working-from-the-unreal-asset)

Use the requested texel density or, when it is unspecified, match the comparable asset at the same world scale. Test the silhouette and main color shapes at that density and at the expected display size. If the face has no fixed density and an identifying mark or material cue still disappears after adjusting shape and color, compare a version with finer texels on the affected face. Ben 10's lock and chain are an example of a source detail this can help. [Blockbench style guide](https://www.blockbench.net/wiki/guides/minecraft-style-guide/) · [Ben 10 developer Q&A](https://www.minecraft.net/en-us/article/ben-10-dlc--dev-q-a)

Test material cues under the final lighting. A short stepped highlight can describe a metal edge, a darker pixel cluster can show a fold in cloth, and a bright core with a darker surround can make a luminous part legible. Check that accents survive at play size and that highlights or seams line up across adjoining faces. The fox artist describes clustering pixels, and Athina Lau describes using color to draw attention to small features. [Fox artist interview](https://www.minecraft.net/en-us/article/foxes--suspicious-stew--and-more-bedrock0) · [Interview with Lau](https://www.minecraft.net/en-us/article/everyday-genius) · [Blockbench style guide](https://www.blockbench.net/wiki/guides/minecraft-style-guide/)

When a photo is the reference, distinguish material and form cues from the photographed light and surroundings. Recheck painted highlights from multiple angles under the target lighting. For transparent materials, compare the surface cues and the occlusion of any contents from the views that matter. The tabletop lantern shows how the frame overlaps both the glass and the light behind it at two viewing distances. [Tabletop lantern](../docs/examples.md#placeable-object-example)

When the source has an emissive part and the target supports it, use the project's existing layer, material, or mask. Compare the relevant states under the same lighting and check the extent of the visible effect. [Oritech Assembler glow mask](https://github.com/Rearth/Oritech/blob/bc305674d0356791a4002db2449314afb2c11c41/src/main/resources/assets/oritech/textures/models/assembler_glowmask.png) · [Tremorzilla renderer](https://github.com/AlexModGuy/AlexsCaves/blob/4718f4287c65b810aecb211789b45f54d405a94d/src/main/java/com/github/alexmodguy/alexscaves/client/render/entity/TremorzillaRenderer.java)

Use the **Finished model** panel below as a visual reference for the shape and painted materials of a small prop. In this field satchel, a folded flap casts a dark band across the canvas, a short highlight turns the corner of the brass buckle, and the small warm patch identifies the bag at 32 pixels tall. The close-ups use the same pixel scale as the body. Open the [editable satchel](../assets/examples/field-satchel/satchel.bbmodel) with its [painted atlas](../assets/examples/field-satchel/satchel.png) to inspect how the strap ends meet their mounts.

![The same satchel as a blockout and a finished model, with a 32-pixel view and enlarged canvas and buckle details](../assets/examples/field-satchel/comparison.png)

## Keep color variants editable

When variants share a silhouette, keep one editable shape and swap the relevant textures or material slots. Give independently painted regions their own UV space, including an emblem or weathering on only one side. Give geometry its own editable part when the shape or position differs. Compare the variants and both sides in the same lighting and at the intended size. Check that the shared features still read and that an asymmetric detail appears on the intended side. [Handcrafted shared chair model](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/resources/assets/handcrafted/models/block/chair/chair.json) · [Oak and red cushion variant](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/generated/resources/assets/handcrafted/models/block/oak_chair_red.json)

## Check the saved model

For a walkthrough with the bundled satchel, see [Check a saved Blockbench model](../docs/model-checks.md).

Compare the reopened model with the reference at its intended display size. Choose a view that would reveal a missing or misplaced feature, such as a marking covered by a folded wing. If a material or layer is hard to judge, temporarily hide it and compare the same view, then restore the delivery state before capture. A preview may combine captures, labels or a scale reference. Every view of the subject should come from the checked delivery.

Use the paths to the installed skill and saved model. Replace the example value for `--target` with the chosen baseline in texels per model unit. The checker uses Python's standard library.

```sh
python path/to/skill/scripts/check_model.py model.bbmodel --target 1
```

- **Inspect the actual mounts.** Name each important attachment and its support, for example wing root and shoulder, strap end and buckle, or wheel hub and axle. Inspect them after applying pivots and parent transforms. Rotate to a view across the joint. A piece touching a neighboring ornament can belong to one connected assembly while still missing its intended support. A corner touching at a single point can also look unsupported. Check both ends of a strap and the extremes of a moving joint. Preserve designed gaps such as a hovering effect, an opening, or offset paint layers. Correct the attachment by moving its root, reshaping its mount, or placing the pivot at the joint.
- **Measure the footprint on each visible face.** Divide the pixel span sampled from the physical PNG by the corresponding length on the rendered model, separately in U and V. Convert from logical UV units to real image texels and account for quarter-turn UV rotations, object scale, and animation frames when applicable. With a 64-pixel PNG and a 32-unit UV canvas, 4 UV units cover 8 real texels. On an 8-unit-wide face that gives 1 texel/unit. A thin edge borrowing the same rectangle can look much finer or stretched. Resize its UV island, simplify its paint or give it a more readable thickness. A larger atlas can still preserve the same local density.
- **Interpret the report at the intended view.** Run with `--json` for per-face measurements and use `--pair` with two named parts to examine a mount. The default ±20% band flags faces to inspect. Choose a different band with `--relative-tolerance` if the project calls for it. Review both unusually dense or coarse faces and differences between U and V. On a flat single-color face, unused texel capacity can have no visible effect. Recheck exceptions in the textured preview and assess the silhouette, material cues, and pixel placement there. [UVs and mixed pixel sizes](https://www.blockbench.net/wiki/guides/minecraft-style-guide/)

The bundled checker measures Generic Model v5 cuboids with explicit per-face UVs or [Box UV layouts](../docs/model-checks.md#box-uv-and-multiple-textures) and [mesh triangles](../docs/model-checks.md#mesh-geometry-and-uv-density) in the saved pose. Check contact and UV coverage separately in `scope.mesh_coverage`. Inspect the actual triangles at a mount and any collapsed UVs in `density.mesh.triangles`. For animated or in-game models, repeat the visual check in the required poses and display transforms. Use a matching local preview when a feature falls outside the checker's coverage.

In the JSON report, `scope` counts the saved clips left unevaluated, hidden parts, unsupported or unplaced elements, measured faces and unassigned face records. A missing measurement is `null`. A model with empty face mappings can complete with zero measured faces. Check `density.skipped_faces` for zero-area and unmapped records. A completed measurement can still reveal disconnected parts or outlying UV density.

### Check clearance through a motion

1. Identify the fixed surface and the user's actual constraint. A foot or handle may touch the floor. Penetrating it would require the object to move or deform. Require a positive gap only when the intended use calls for one.
2. Follow the animated group through **all descendants**, including hardware that projects beyond the main panel. Read the saved pivots, keys and interpolation. Apply the parent transforms to the corners of every moving cuboid or the vertices of each mesh.
3. Track signed clearance in the same coordinate system throughout the clip. Check both ends and interior extrema. For a simple hinge, calculate the limiting position. For a complex rig, scrub the saved clip, refine near close approaches and state what the sampling might miss. The static checker does not play clips.
4. Report the limiting part, time or angle, and minimum signed gap in model units. Distinguish contact within measurement precision from a clear crossing. If a fitting or interval could not be checked, qualify the verdict.

For example, take a rigid assembly rotating about a fixed X axis with increasing Y upwards. For a corner at offsets `dy, dz` from the hinge at rest, its height above a horizontal floor is `pivotY - floorY + dy × cos(θ) - dz × sin(θ)`. Use the actual rotation direction in the saved file and radians for trigonometric functions. For each angular interval, evaluate both ends and any angle inside it where `dy × sin(θ) + dz × cos(θ) = 0`. Take the minimum across all moving corners. Other joint orientations, animated parents or non-rigid motion require the corresponding world transforms.

### Check a delivery with external textures

List only the PNGs you plan to send. Paths are relative to the folder containing the model. For example, from the field satchel folder, run

```sh
python path/to/skill/scripts/check_model.py satchel.bbmodel --delivery --include satchel.png --json
```

Repeat `--include` for each PNG, preserving subfolders. The checker copies just those files and the model into an empty temporary folder and checks every texture slot. A missing external PNG, incorrect filename case or a broken primary link makes the check incomplete (exit 2), even when an alternate link or embedded image still permits measurement. Inspect `density.textures_by_slot` for the source used. Reopen the actual delivery in the editor as well.

For a project that depends on shared textures, pass `--shared-root DIR` for each permitted directory. Absolute links and links to sibling folders must resolve inside an explicit shared root. These shared files stay external and must be available to the recipient. The default input limits are 32 MiB for the model and 16 MiB per PNG, including decoded base64 input. Adjust them in bytes with `--max-model-bytes` and `--max-texture-bytes`. Only regular files are accepted. The separate 256 MiB limit on expanded PNG scanlines still applies.

The [PNG structure check](../docs/model-checks.md#what-png-validation-covers) verifies dimensions and scanline layout. When [linked and embedded copies differ](../docs/model-checks.md#compare-linked-and-embedded-textures), the checker measures the linked PNG and distinguishes equivalent pixels from changed pixels. Confirm which copy is current before saving a replacement. Decode the full image and inspect it on the model to check painted details, transparency and UV placement.

## Report what you verified

Keep the handoff specific to the request. A saved-file measurement covers the geometry it read. A fresh editor session tests reopening, a preview shows a particular view, and a game session tests the exported asset in its renderer. Check playback through the motion when it matters. Adapt these examples to the evidence you actually have.

**Editable model**

> I reopened `satchel.bbmodel` with `satchel.png` in Blockbench. The saved geometry check found contact at both handle mounts. The front view in `preview.png` shows the handle opening and orange patch. The supplied sketch only shows the front, so the back stitching is my interpretation.

**Game integration**

> I regenerated the glider export from `glider.bbmodel` and built the mod. In the development client, the underside view in `glide.png` shows both wing bands. During playback the wingtips cleared the body through takeoff and landing. I haven't checked the requested folded pose on a seated rider yet.
