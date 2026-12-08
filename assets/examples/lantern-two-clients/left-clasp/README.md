# Tabletop lantern with the clasp on the opposite post

[日本語](README.ja.md)

Both clients delivered an editable model with the red clasp on the near left, opposite its position in the reference. The models differ most in how the light reads when reopened. The center of the Codex lantern looks faint in Blockbench. The light and its base are visible through the glass in the Copilot model.

See the [revisions at the same scale](revision/README.md) for the light in the reopened Codex model and the corrected names and new preview from GitHub Copilot. The [fresh-session repeat](fresh-sessions/README.md) compares first deliveries made with the updated skill and the same inputs.

![Reference photo, Codex first delivery and GitHub Copilot first delivery. The two model columns show the same two Blockbench views at the same scale.](comparison.png)

The photo has no known physical scale. The top row shows the models from the photo side. The lower row shows the left-front mounts. We opened the first deliveries in Blockbench Desktop 5.2.4 and photographed each with the same orthographic camera, lighting and 16 × 16 model-unit oak top. Both models retain their saved size and orientation.

## First deliveries

| | Codex CLI | GitHub Copilot CLI |
|---|---|---|
| How it was made | Used the bundled tabletop lantern as a reference and built new geometry and an atlas. | Adapted the bundled tabletop lantern. Reflected the seven clasp parts across the model’s center and reused the atlas. |
| Height, handle raised | 15.4 units (0.96 blocks) | 13.5 units (0.84 blocks) |
| Span of feet on the tabletop | 7.68 × 6.84 units | 7 × 6 units |
| Mount and silhouette | The wrap plate meets the near-left pillar. The opening in the handle is visible in both views. | The backing plate meets the near-left upright. The opening in the handle is visible in both views. |
| Files as delivered | [Editable model](codex/amber_lantern.bbmodel) · [External texture](codex/amber_lantern.png) · [Client preview](codex/amber_lantern_preview.png) | [Editable model](copilot/lantern.bbmodel) · [External texture](copilot/lantern.png) · [Client preview](copilot/preview.png) |

After copying each model and its external PNG to a separate folder, we verified that Blockbench loaded the relocated PNG and displayed the same texture pixels. Both sets of feet meet the tabletop at Y=0. Horizontal sections through the loaded geometry show positive-area overlap between the clasp plate and the intended post on both models. [Measurements and hashes](measurements.json)

## Changes needed after the first delivery

- **Codex — light behind the glass.** The client rendered its saved model with its own renderer. Its preview shows a bright, soft-edged center. In Blockbench, the left-front view retains an amber tint, but the diffuser is hard to distinguish. Hiding that diffuser changed zero pixels above the test threshold with the panes in place, versus 1,635 with the panes hidden. Adjust the panes or light so the center remains visible in the editor, then recapture at tabletop distance.
- **GitHub Copilot — preview and editable names.** The submitted preview crops and flips the bundled example image. Generate a new preview from the saved model. Restore the separator `·` in 73 element names and one group name, where it became `ﾂｷ`. The mounted clasp, the external texture link and the soft light passed inspection.

The comparison above is an independent capture of the first deliveries. The linked client files retain their original bytes. These findings concern the editable models in Blockbench. In-game rendering was not tested.

## Trial conditions

On December 8, 2026, one fresh Codex CLI `0.174.0-alpha.17` session (`gpt-6.2-sol`, high reasoning effort) and one fresh GitHub Copilot CLI `1.0.121` session (Auto selected `gpt-6-luna`) received the same original PNG attachment and Japanese brief. Both had the full 223-file Skill snapshot at `e977482`, including the finished lantern, in separate workspaces. We retained the first completed hand-in from each client, including its own pre-delivery checks. The models were compared before giving either client any feedback. This is one production run per environment with a closely matching example available. [Reference image](../reference.png) · [Exact request](prompt.ja.txt)
