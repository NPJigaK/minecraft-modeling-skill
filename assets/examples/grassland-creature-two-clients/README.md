# A grassland glider from one concept sheet

On December 7, 2026, Codex CLI and GitHub Copilot CLI each made a textured, editable Minecraft mob from the same original four-view sheet. Both built articulated wings. Only the first Codex draft reproduced the two pale bars on the underside of each wing and hid them in the folded pose. Neither first draft captured the long folded wing running back along the flank. [Full concept sheet](reference.png)

![Original, Codex and Copilot. Top row shows folded wings from the side. Bottom row shows spread wings from below.](first-drafts.png)

## What the clients received

Both the initial (`a824700`) and fixed-comparison (`a50face`) Skill snapshots used excerpts of `README.md` and `README.ja.md` to withhold evaluation and release instructions. [Reproduce the recorded hashes](../../../docs/verification.md#checking-the-public-trial-files).

The English request named the use and deliverable. It left the identifying features and joints for the clients to read from the image. Each worked in a fresh workspace with the same skill, image and optional gallery of vanilla examples. Both chose the fox for body proportions and the bat for wings. The ten scoring criteria were written before the trial and withheld from both clients. The sheet depicts one original creature in four poses or views and was made for this test. [Request](request.txt) · [Workspace instructions](harness.txt) · [Frozen criteria](criteria.md) · [Initial skill file hashes](snapshot.json)

Codex CLI `0.174.0-alpha.17` used `gpt-6.2-sol`. GitHub Copilot CLI `1.0.121` used `gpt-6-luna`. The first drafts and handoffs used skill revision `a824700`. The later comparison used `a50face`. The run record includes full revisions and SHA-256 hashes of the inputs and delivered files for all six sessions. The gallery drew on Minecraft's [fox](https://www.minecraft.net/en-us/article/mob-menagerie--fox), [bat](https://www.minecraft.net/en-us/article/bat) and [parrot](https://www.minecraft.net/en-us/article/parrot) articles. [Run record](runs.json)

## What the first drafts retained

Each row was scored from 0 to 2 against the reference. A 1 means the feature was partly recognizable or had a substantial discrepancy. All ten rows could be observed. The four-view renders use the saved model and its PNG. Their captions distinguish the saved pose, rotations used by the author for a preview, and poses set by the evaluator. Panels are fitted to their frames. The sheet establishes proportions, with no absolute scale. [Codex views](views/codex-first.png) · [Copilot views](views/copilot-first.png) · [Measurements and scoring notes](pose-evidence.json)

| Feature | Codex | Copilot | What the views show |
|---|---:|---:|---|
| Body and stance | 2 | 2 | Both have an elevated head, four short legs and larger haunches. |
| Head silhouette | 1 | 1 | Upright ears and projecting muzzles read in both. The ear tips end squarely. |
| Fur pattern | 2 | 1 | Codex separates the russet throat, pale underside and brown back. Copilot's throat and back are closer in color. |
| Folded silhouette | 1 | 1 | Codex's saved wing points down toward the feet. Copilot delivered spread wings. An evaluator could pose them rearward, but the folded outline stayed broad. |
| Shoulder in motion | 1 | 1 | The roots stay attached in the views. Neither intermediate pose shows the curved lift in the reference. |
| Spread wing shape | 2 | 1 | Codex has a continuous taper. Copilot's blunt tips and projecting leading spars change the outline. |
| Outer wing finish | 2 | 2 | Both show darker vanes along a muted teal surface. |
| Underwing bars | 2 | 0 | Codex has two distinct transverse bars per wing. Copilot has none. |
| Concealment | 2 | 0 | Codex shows the bars only from below when spread. Copilot has no ventral markings to reveal. |
| Tail | 2 | 1 | Both have a teal section and pale tip. Codex's tail turns upward. Copilot's is almost straight. |
| **Reference fidelity** | **17/20** | **10/20** | One sheet and one run per client. |

## What survived a handoff

Each client received the other client's three normal deliverables in a fresh session. The original sheet, generation code and evaluator's notes were withheld. The identical edit request asked for a broader middle on both wings while keeping the shoulder mounts, wingtips and two inner bands. Width below is the visible front-to-back chord halfway from shoulder to tip, in model units. [Edit request](handoff-request.txt)

![Spread wings viewed from below, before and after both handoffs.](handoffs.png)

| Original → editor | Width on each wing | Changes in the saved files |
|---|---|---|
| Codex → Copilot | 8.00 → 9.33 | Both bars stayed in place. All 23 original element IDs and 12 groups survived. Copilot subdivided the wing membranes. The atlas pixels stayed identical. |
| Copilot → Codex | 8.10 → 8.85 | Codex changed four wing elements. The other 55 elements and all eight groups stayed intact. The 216 changed texels were confined to the wing UVs. Both undersides had zero bars before and after. Codex reported preserving two. |

Both edits preserved the measured shoulder and wingtip positions. In the second handoff, the new editor could check the discrepancy by looking under the received model, even without access to the original concept. [Copilot's edit of the Codex model](views/copilot-edit.png) · [Codex's edit of the Copilot model](views/codex-edit.png)

## What changed with assigned comparisons

Two new sessions received the same sheet and production request, with the vanilla fox assigned as the main visual comparison and the vanilla bat for the wings. The skill wording also changed between rounds. This pair tests the revised instructions with assigned examples. The trial cannot isolate the effect of either change. [Comparison instructions](fixed-comparisons/harness.txt) · [Revised skill file hashes](fixed-comparisons/snapshot.json)

| Client | Spread wings from below | What happens when the wings fold |
|---|---|---|
| Codex | Two bars per wing. The upper surfaces are unmarked. | The author's shoulder and wrist rotations sweep the wings back but turn their marked undersides outward. Both shoulder joints stayed attached at all 17 sampled positions. [Four views](views/codex-fixed.png) |
| Copilot | Two bars per wing, also painted on the upper faces. | The submitted preview shows the open pose. Folding the saved rig in the evaluator leaves the bars exposed. [Four views](views/copilot-fixed.png) |

## Files and verification

Each row contains the three files delivered by that client. Keep the model and its PNG together. The preview column opens the client's own image.

| Run | Editable model | Texture | Preview |
|---|---|---|---|
| Codex first draft | [.bbmodel](codex/meadow_glider.bbmodel) | [PNG](codex/meadow_glider.png) | [Preview](codex/meadow_glider_preview.png) |
| Copilot first draft | [.bbmodel](copilot/grassland_glider.bbmodel) | [PNG](copilot/grassland_glider.png) | [Preview](copilot/grassland_glider_preview.png) |
| Copilot edits Codex | [.bbmodel](copilot-edits-codex/meadow_glider.bbmodel) | [PNG](copilot-edits-codex/meadow_glider.png) | [Preview](copilot-edits-codex/meadow_glider_preview.png) |
| Codex edits Copilot | [.bbmodel](codex-edits-copilot/grassland_glider.bbmodel) | [PNG](codex-edits-copilot/grassland_glider.png) | [Preview](codex-edits-copilot/grassland_glider_preview.png) |
| Codex, assigned examples | [.bbmodel](fixed-comparisons/codex/meadow-glider.bbmodel) | [PNG](fixed-comparisons/codex/meadow-glider.png) | [Preview](fixed-comparisons/codex/meadow-glider-preview.png) |
| Copilot, assigned examples | [.bbmodel](fixed-comparisons/copilot/dunewing.bbmodel) | [PNG](fixed-comparisons/copilot/dunewing.png) | [Preview](fixed-comparisons/copilot/dunewing-preview.png) |

Blockbench Desktop 5.2.4 reopened all six models in fresh folders containing only the model and external PNG. For each one, the editor loaded the relocated PNG, every decoded RGBA pixel matched the supplied image, and the group hierarchy and pivots matched the saved file. Visible textured faces had no missing texture assignments. Some Copilot sessions used JavaScript for local structural checks because their sandbox could not run the supplied Python. The bundled checker also skips two whiskers with reversed Y bounds in the first Copilot model. The independent reader handled their signed extents, and Blockbench loaded them. [Desktop readback](blockbench-readback.json) · [Independent measurements](pose-evidence.json)

These were standalone editable-model deliveries. All six files contain poseable groups and zero saved animation clips. The sampled poses establish what the rigs can show. Some tested transitions in the first drafts intersected other parts. A collision-free continuous sweep, appearance at actual in-game scale and Minecraft runtime integration remain unverified.

## Folding the original Codex wings

This study starts with the Codex first draft. Each wing already has two pale bars on its underside and one rigid membrane attached to the shoulder. The first comparison changes only the shoulder rotations. It uses the lateral camera direction from the original concept render and keeps the camera and scale fixed between model views.

![Concept, original saved pose and fold using the existing shoulders](fold-study/joints-only.png)

The shoulder rotation brings the tip behind the rump and clears the hind foot. The middle of the folded wing rises above the back. In the final pose the opaque membrane spans 6.72 model units vertically. Turning the whole membrane closer to the flank makes it look deeper in profile. The original geometry, pivots, UVs and texture are identical in this variant. Open the model with the PNG beside it and select `open`, `folded` or the one-second transition `fold_trial` in Blockbench. [Shoulder-only model](fold-study/shoulders-only.bbmodel) · [Texture](fold-study/meadow_glider.png)

### A fold within the membrane

Astra kept both shoulder mounts and split each membrane into three sections with two editable folds. The same sections open and close. From the side, the crest above the back is gone and the tip reaches the base of the tail. Using the same sampling method, the folded membrane spans about 4.4 model units vertically, down from 6.4 with the shoulders alone. Its stepped trailing edge and broader front view remain visible differences from the concept. [Articulated model](fold-study/articulated.bbmodel) · [Shared texture](fold-study/meadow_glider.png)

![Concept, shoulder-only fold and articulated fold at the same lateral camera angle](fold-study/final-folded.png)

We reopened the saved models with their external PNGs in Blockbench Desktop 5.2.4. The original and revised open undersides rendered identically with a common orthographic camera and nearest-neighbor sampling. A shared quarter-pixel framing offset avoids ambiguous samples on texel boundaries. Both pale bars on each wing retain their shapes and positions. In the folded lateral view, eight isolated pale pixels remain across both wings. The markings can still be seen from directly underneath.

![Concept and the open undersides of the original and revised models](fold-study/final-open.png)

Select `fold_motion` to scrub the one-second transition, or `open` and `folded` for the end poses. Across 41 sampled times, the wings stayed attached to their shoulder sockets. No nonadjacent membrane surfaces crossed outside the sockets at those times. Adjacent panels overlap at the folds, and a small area of the membrane enters the haunch by up to 0.084 model units in the sampled body check. The study covers the editable model in Blockbench. Minecraft playback is untested.

### The folded wingtip at play distance

At six blocks, several teal points still showed above the base of the tail. Astra gave the outer part of each wingtip a short diagonal fold. Late in the closing motion it turns inward, so the rear edge tapers up toward the tip. The larger steps along the lower edge remain. [Wingtip revision](fold-study/tucked-wingtip.bbmodel) · [Shared texture](fold-study/meadow_glider.png)

![The previous fold and the inward-folding wingtip at four, six and eight blocks, at native pixel size](fold-study/play-distance.png)

These are center crops from a Blockbench perspective render. The study assumes 16 model units per block, a 1080-pixel viewport height and a 70° vertical field of view. The camera looks toward the torso from the concept's side-view direction at each distance. At four and six blocks the taper is visible above the tail. At eight blocks the difference is subtle.

In Blockbench 5.2.4, the open underside matched the previous model pixel for pixel, including both pale bars on each wing. The open outlines also matched from the side, front and oblique views. Across 41 sampled poses, the tips stayed connected and folded without crossing the other, nonadjacent panels. The small overlap at the haunch measured the same as before.

### In-game wing motion

The tucked-wingtip model is the finished posable creature example. To inspect the same motion in Blockbench, open the model beside its PNG, select `fold_motion` and scrub from 1.0 seconds back to 0.0. The saved `folded` and `open` poses give the two endpoints. [Editable glider](fold-study/tucked-wingtip.bbmodel) · [Texture PNG](fold-study/meadow_glider.png)

![Native-pixel crops of the same wing positions from the side and rear in Minecraft](fold-study/glide-in-game.gif)

The full recording shows the same animal from the rear, side and front at an angle. Each camera was six blocks from the torso with a 70° vertical field of view. From the side the folded wing clears the hind foot and lifts before settling. From behind, both roots remain attached and each wing reads as one continuous surface through the turn. [Seven-second full-frame game recording, 1600 × 900 MP4](fold-study/glide-in-game.mp4)

The test ran in a dedicated Java 1.21.1 plains world with NeoForge 21.1.265. A test entity rendered the model's textured triangles using Minecraft's cutout material and world lighting. Its renderer played 61 poses sampled from the existing clip over 20 game ticks. The MP4 uses live game frames. The synchronized preview pairs native-size crops of the two views at matching animation times. The animal stood in place so the camera distance stayed fixed throughout the wing motion.
