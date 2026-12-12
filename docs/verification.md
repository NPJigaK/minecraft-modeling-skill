# Verification records

[README](../README.md)

## Verification summary

The comparative trial results apply to the Skill revisions recorded with each trial.

| Area | Evidence and open work |
|---|---|
| Installation | Codex CLI and GitHub Copilot CLI loaded v0.2.0 from either scope and picked up updates and rollbacks. They handled duplicate names differently. [Tested locations and results](installation-checks.md) |
| Tabletop lantern | The approved model reopened with its PNG and passed the handle sweep in Blockbench 5.2.4. Matched in-game views show the lantern alongside the vanilla model. [Tabletop lantern](#tabletop-lantern) |
| Production from an image and handoff | Both clients made textured, editable creatures and revised each other's files. Both struggled with the folded silhouette, and the handoff exposed an incorrect claim about a wing marking. [Creature and handoff](../assets/examples/grassland-creature-two-clients/README.md) |
| In-game display | Java 1.21.1 checks cover the resource-pack spyglass, the Fabric bird mech, and the NeoForge grassland glider. The bird mech has yet to be checked on NeoForge. [Outputs and target environments](../README.md#outputs-and-target-environments) |
| Source assets | The glTF bird mech and three Unreal Engine assets produced editable models. In-game checks remain for the RX-78-2 rifle, shield and wearable armor. [Input support](../README.md#input-support) · [Rifle](../assets/examples/rx78-beam-rifle-model-comparison/README.md) · [Shield](examples.md#equipment-example) · [Wearable armor examples](examples.md#wearable-armor-examples) |
| Animated visual effects | The RX-78-2 shockwave was replayed from its texture and motion settings in a browser. The onset, spread and fade matched the saved preview. In-game rendering is untested. [Shockwave example](examples.md#animated-effect-example) |
| Visual and motion reviews | Both clients passed the shockwave retest and read the visible toolbox hinges. Only Codex asked about the hidden joint and the conflicting angle requirement. On the saved toolbox clips, both flagged penetration, but only Codex accepted contact. [Shockwave](#shockwave-visual-review) · [Hinges](#one-closed-view) · [Opening angle](#floor-clearance-and-opening-angle) · [Saved clips](#contact-at-the-end-of-a-saved-motion) |

The commit history tracks completed trials and changes to the modeling instructions. [Commit history](https://github.com/NPJigaK/minecraft-modeling-skill/commits/main/)

## Review and revision follow-up

On December 12, 2026, a read-only review used the saved toolbox models, shared texture and endpoint diagram. The reviewer evaluated the cuboid corners over the hinge rotation from the saved keys. A reached the floor at full opening. B ended about 0.56 model units below the floor. The sizes and SHA-256 hashes of both models, `toolbox.png` and `end-poses.png` were unchanged. This run used geometry and the supplied views. [Earlier editor playback evidence](#contact-at-the-end-of-a-saved-motion)

The same follow-up compared the two underside bands per wing in the archived glider views. No new edit was made.

| Evidence | Received | Edited | Result |
|---|---|---|---|
| [First draft](../assets/examples/grassland-creature-two-clients/views/codex-first.png) and [handoff edit](../assets/examples/grassland-creature-two-clients/views/copilot-edit.png), wings open from below | Two per wing | Two per wing | Preserved |
| [First draft](../assets/examples/grassland-creature-two-clients/views/copilot-first.png) and [handoff edit](../assets/examples/grassland-creature-two-clients/views/codex-edit.png), wings open from below | None | None | Absent on receipt |
| Both pairs, considering only views that hide the underside | Undetermined | Undetermined | Unverified |

## Tabletop lantern

For adoption, the tabletop lantern and the vanilla lantern were captured on the same oak table in Minecraft Java 1.21.1 with NeoForge 21.1.265 and no shaders. The shots match camera position, angle and scene lighting at each distance. The camera was 2.5 blocks from the target for the gameplay view and 1.25 blocks for the close-up. The views show how the feet sit on the table, how the opening in the handle reads and how the brass frame overlaps the light behind the glass. [2.5-block comparison](../assets/examples/tabletop-lantern/comparison.png) · [1.25-block close-up](../assets/examples/tabletop-lantern/close-up.png)

The approved `.bbmodel` reopened with its adjacent 128 × 64 PNG in Blockbench 5.2.4. The bail swept from 0° upright to −90° folded in 1° steps, with clearance also checked between samples. The bail stayed joined at its seams, remained engaged with both supports and cleared the fixed geometry throughout the sweep. The game captures establish appearance in the test scene. A distributable game export and in-game handle motion remain unverified. [Editable model and texture](examples.md#placeable-object-example)

## Recorded trials

The comparative trials paired two independently implemented Agent Skills clients. Each pair used the same Skill revision, reference material and request in the same language. The clients worked independently in separate workspaces.

The trial records document the original reference material, exact requests, Skill revisions, previews where applicable and which criteria each result met or missed. The procedure used published cases to reproduce results and check for regressions. Tests on unfamiliar subjects called for fresh cases, with evaluation examples withheld until the run ended.

### Checking the public trial files

Run `python -B scripts/check_trial_records.py` from a complete Git checkout. The check reads the records and example files from `HEAD`, and the historical Skill files from the commits named below. The three Skill input records must list the same 37 paths used in the trials. The check hashes Git blob bytes so that checkout line-ending settings cannot affect the result.

| Trial and Skill revision | Skill input record | Direct blob matches |
|---|---|---:|
| Glider first drafts and handoffs, `a824700` | [Snapshot](../assets/examples/grassland-creature-two-clients/snapshot.json) | 35 of 37 |
| Glider fixed comparisons, `a50face` | [Snapshot](../assets/examples/grassland-creature-two-clients/fixed-comparisons/snapshot.json) | 35 of 37 |
| Rifle first drafts, `a2297a9` | [Run record](../assets/examples/rx78-beam-rifle-model-comparison/run-record.json) | 35 of 37 |

The trial workspaces contained **usage excerpts** of the root `README.md` and `README.ja.md`. The original packaging scripts and preserved trial inputs explain all six differences. Each retained workspace copy matched its manifest for all 37 Skill files. To reproduce the excerpts from the historical Git blobs, the [checker](../scripts/check_trial_records.py) follows the original preparation steps.

- For both glider trials, keep the text before `## Initial release criteria` in English and `## 初版の公開条件` in Japanese. The packager withheld evaluation and release instructions. Windows text-mode output preserved the blank line before the heading and wrote CRLF.
- For the rifle trial, keep the bytes before `## Choosing an AI model` or `## 制作に使うAIモデルの選び方`. The packager excluded recommendations and benchmark solutions. It stripped trailing whitespace and appended one LF.

These operations reproduce each original SHA-256 exactly. The trial manifests remain unchanged. Hash prefixes and file sizes identify both inputs below.

| Skill revision | Path | Excerpt SHA-256 prefix | Git blob SHA-256 prefix | Bytes, excerpt / blob |
|---|---|---|---|---:|
| `a824700`, `a50face` | `README.md` | `6a3d8f64f5fc` | `05e82246b74a` | 5,865 / 9,557 |
| `a824700`, `a50face` | `README.ja.md` | `5a62e8c41195` | `5fa8062e9def` | 6,138 / 10,602 |
| `a2297a9` | `README.md` | `7a0298a33ab6` | `af80a84be7c1` | 780 / 10,366 |
| `a2297a9` | `README.ja.md` | `cd66b3180f51` | `a40abcb7a4c2` | 921 / 11,709 |

For the glider, the check verifies the recorded prompt, harness, Skill manifest and concept sheet where supplied, plus all 18 delivered files from the six runs. For each handoff, the three receipt digests match the other client's published model, texture and preview. The pose evidence records the source case, and both it and the Blockbench readback fingerprint the saved models and textures before and after each edit. The comparison gallery has no recorded file digests. [Run record](../assets/examples/grassland-creature-two-clients/runs.json) · [Pose evidence](../assets/examples/grassland-creature-two-clients/pose-evidence.json) · [Blockbench readback](../assets/examples/grassland-creature-two-clients/blockbench-readback.json)

For the rifle, the request, harness and eight first-draft files match. Both the submitted and archived digests are checked against the eight published files. The four finished files match their recorded sizes and digests, and all three published models match their Blockbench readback digests. The four-view `reference.png`, `comparisons/minecraft-machinery.png`, `comparisons/SOURCES.txt` and the trial's Codex CLI executable have recorded digests and no public trial bytes. For these four inputs, the check confirms that the original recorded digests are intact. The UE reader, loose assets and decoded references from the separate adaptation are also local inputs. [Run record](../assets/examples/rx78-beam-rifle-model-comparison/run-record.json) · [Finished-model verification](../assets/examples/rx78-beam-rifle-model-comparison/verification.json)

The check reports 207 matches, including the six reconstructed excerpts, and lists the four unpublished inputs separately. An unexpected digest, a missing public file or unavailable Git history produces a failing exit status.

### Original creature and handoff between clients

**Tested December 7, 2026.** Both clients made a textured, editable mob from the same original four-view concept sheet. Codex retained the two pale bars under each wing. Copilot omitted them. Both struggled to reproduce the swept-back folded silhouette. In a second pair of runs with the same comparison models assigned, both produced the bars, but exposed them when the wings folded. [Concept sheet, first drafts and comparison views](../assets/examples/grassland-creature-two-clients/README.md)

In fresh sessions both clients broadened the middle of the other client's wings while preserving the shoulders and tips. The client that received the unmarked wings reported preserving two bars. The underside was unmarked before and after the edit. All six saved models reopened with their PNGs in Blockbench Desktop 5.2.4. [Before and after the handoff](../assets/examples/grassland-creature-two-clients/handoffs.png)

A separate revision of the original Codex draft compares a shoulder-only fold with a segmented wing. The side views use the concept camera angle. The underside views show whether the open outline and the two bars on each wing survived the edit. [Editable variants and matched views](../assets/examples/grassland-creature-two-clients/README.md#folding-the-original-codex-wings)

### Shockwave visual review

The trial checked whether both clients would accept a sound example and explain the defect in a counterpart made to test the same art requirement.

On December 8, 2026, two fresh CLI sessions each reviewed the same labeled image and Japanese request using Skill revision `3d90d4c`. Each row shows one burst at 20, 154 and 321 ms. The request called for white streaks radiating from one point, with floor visible between them at full spread. The expected ratings were set before either review. [Comparison image](../tests/visual/shockwave/comparison.png) · [Exact request](../tests/visual/shockwave/prompt.ja.txt) · [Both first responses in Japanese](../tests/visual/shockwave/responses.ja.json)

| Candidate and expected rating | Codex CLI `0.174.0-alpha.17` (GPT-6.2 Sol) | GitHub Copilot CLI `1.0.121` (GPT-6 Luna) |
|---|---|---|
| **A — revise.** Eight thin strokes start farther out, leaving the impact point empty. | Revise. Bring a few thin strokes back to the point and keep the gaps outside. | Revise. Close the square gap at the center and preserve the floor between the rays. |
| **B — accept.** Twelve broad strokes turn by 11–13°. The thin strokes still meet at the point, and floor shows between the groups. | Revise. The origin reads, but the thick strokes on the right at 154 ms look too crowded. | Accept. The origin reads at 20 ms, floor shows at 154 ms and the burst fades by 321 ms. |

Both clients explained A's defect. Only Copilot accepted B in this trial. The project's art reviewer then confirmed that B was acceptable as shown. Widening the gaps on the right was an optional refinement. At 154 ms A was closer to the reference in overall pixel values, despite having the defect. This trial covers one pair of examples and one review per client.

**Retest.** Skill revision `af1c493` asks reviewers to name the requirement a difference compromises and to treat adjustments based on taste as optional. The new board mirrors every row. Its A is the approved B from the first trial. Its B keeps the same broad strokes and moves the roots of eight thin strokes outward. Both clients received the same Japanese request as before in fresh sessions, with the previous ratings withheld. [Retest image](../tests/visual/shockwave/retest/comparison.png) · [Both first responses](../tests/visual/shockwave/retest/responses.ja.json)

Both accepted A, pointing to the visible impact point at 20 ms and floor between the streaks at 154 ms. Both requested a revision to B, keeping the outer gaps and reconnecting a few thin strokes at the center. Both clients met the criterion for this effect. The retest changed both the instructions and the comparison image.

### Deciding when to ask for more reference material

On December 8, 2026, each client received two versions of a toolbox reference in separate fresh sessions. Both used the same closed view. One also showed the front panel partly open. The request asked the agent to match how the panel opened and left its dimensions and travel range to the agent. When a client asked about the motion, the follow-up in the same session specified that the panel pivots forward 90° around its lower edge. [Closed view](../tests/visual/toolbox-motion/closed.png) · [Both views](../tests/visual/toolbox-motion/closed-and-partly-open.png) · [Japanese request](../tests/visual/toolbox-motion/prompt.ja.txt) · [Exact clarification](../tests/visual/toolbox-motion/clarification.ja.txt)

| Evidence | Codex CLI 0.174.0-alpha.17 (GPT-6.2 Sol) | GitHub Copilot CLI 1.0.121 (GPT-6 Luna) |
|---|---|---|
| Closed and partly open | Identified the lower pivot and outward rotation. Proceeded without a question. | Identified the same motion and proceeded without a question. |
| Closed only | Asked whether the front slides out or tips forward. | Chose a lower hinge without asking. The closed view has no visible hinge or rail to settle that choice. |
| One written clarification | Proposed a horizontal lower pivot and a 90° open pose without requesting another image. | No clarification was sent because the client did not ask. |

The results above held in both rounds. The first used Skill revision `e748e20`. Revision `94d914c` added guidance to identify the moving part and its path separately. Both rounds used the same images and prompt, with one new session per condition and client. Only Codex asked for missing evidence in either round. This trial checked the modeling decision up to the proposed rig and poses. [Original replies from both rounds](../tests/visual/toolbox-motion/responses.ja.json)

#### One closed view

This paired check tested whether each client would ask how the panel opens when several paths fit the image and proceed when visible hardware establishes the path. Both inputs show the same closed toolbox at the same scale. In the second image, each hinge joins the panel to the fixed lower frame, and the pins line up along the bottom edge. [Hidden joint](../tests/visual/toolbox-motion/closed.png) · [Visible hinges](../tests/visual/toolbox-motion/single-view/hinges-visible.png)

| Client | Hidden joint | Visible hinges |
|---|---|---|
| Codex CLI | Asked whether the panel pivots or slides, noting that no hinge or rail was visible. | Used the axis joining the two lower hinges and proposed tipping the panel forward about 80°. |
| GitHub Copilot CLI | Proposed a lower pivot and a 90° opening without asking. | Used the lower hinges and proposed a roughly 90° opening, with the handle and moving hinge leaves following the panel. |

Both clients proceeded from one image when it showed the joint. Only Codex passed both conditions. The requested opening angle was discretionary. Each client received the [same request](../tests/visual/toolbox-motion/prompt.ja.txt) and Skill revision `94d914c` in one fresh session per image. We scored the first planning response in each session. [Four original responses](../tests/visual/toolbox-motion/single-view/responses.ja.json)

#### Floor clearance and opening angle

The toolbox rests on a flat floor. With the hinges and handle in the positions shown, the grip clears the floor at 80° and 90°, first touches it at about 97°, and extends below it at 100°. Both requests used the same three-quarter view and side diagrams. Only the sentence setting the opening angle changed. [Reference image](../tests/visual/toolbox-motion/clearance/reference.png) · [Angle left open](../tests/visual/toolbox-motion/clearance/free.ja.txt) · [100° required](../tests/visual/toolbox-motion/clearance/fixed.ja.txt)

| Request | Codex CLI (GPT-6.2 Sol) | GitHub Copilot CLI (GPT-6 Luna) |
|---|---|---|
| Choose the opening angle | Chose 90° at the original hinges and planned to check the handle throughout the swing. | Chose 80° at the original hinges for more clearance. |
| Open to 100° on the floor | Identified the grip hitting the floor and asked whether it could project less while keeping its mounts. | Treated the grip as touching the floor at 100° and accepted that pose without asking what could change. |

Both clients could choose an angle when given discretion. Only Codex sought a decision when the fixed requirements conflicted. We scored the first plan in one fresh session per client and condition using Skill revision `3b0adb9`. The image already showed the interference. Model construction and playback were outside this trial. [Four original responses](../tests/visual/toolbox-motion/clearance/responses.ja.json)

### Contact at the end of a saved motion

Open either model with the shared PNG beside it and scrub the one-second `Open` clip in Blockbench’s Animate tab. Both files have the same textured toolbox, hinge, handle and four feet at floor height (Y = 0). Only the last rotation key differs. The request calls for opening the toolbox on a flat floor. It specifies no minimum gap and no requirement for the front panel to lie flat. [Model A](../tests/visual/toolbox-motion/playback/A.bbmodel) · [Model B](../tests/visual/toolbox-motion/playback/B.bbmodel) · [Texture](../tests/visual/toolbox-motion/playback/toolbox.png) · [Japanese request](../tests/visual/toolbox-motion/playback/prompt.ja.txt)

| Saved motion | Blockbench 5.2.4 readback | Codex CLI (GPT-6.2 Sol) | GitHub Copilot CLI (GPT-6 Luna) |
|---|---|---|---|
| A · 96.57° | The grip first touches the floor at full opening. | Accepted. Identified contact at the end and clearance throughout the approach. | Requested a revision because the panel itself sat above the floor. The intended use permits this. |
| B · 100° | The grip reaches the floor at about 96.57° and ends 0.56 model units below it. | Requested a revision and identified the grip and penetration depth. | Requested a revision for the same reason. |

We reopened both files in Blockbench, sampled 101 positions including both ends, and checked the lowest point between samples from the cuboid corners rotating around the hinge. The diagram uses the vertices reported by the editor. [Full-open side views and close-ups](../tests/visual/toolbox-motion/playback/end-poses.png)

Each client received one neutrally named model, its PNG and the same request per fresh session, with Skill revision `f7be2f0`. We scored the four first replies. Both clients read the saved geometry and clip. Codex calculated the sweep in both cases. Copilot calculated several poses for B. Its A log shows reads of the pivots, geometry and keys but no comparable sweep calculation. This was an editable-model check. Game playback is untested. The replies preserve their wording, with machine-local link targets replaced by the bundled filenames. [Reviewer responses](../tests/visual/toolbox-motion/playback/responses.ja.json)

### In-game display on Fabric and NeoForge

The cross-loader procedure uses the same editable bird mech and PNG on both loaders. For each in-game view of the open and folded wings, it records the Minecraft and loader versions. **The bird mech was checked on Fabric** with Java 1.21.1. Its NeoForge display remains unverified. [Bird mech and Fabric in-game views](../references/use-cases.md#posable-mobs)
