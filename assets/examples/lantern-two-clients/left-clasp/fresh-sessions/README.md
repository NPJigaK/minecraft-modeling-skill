# Tabletop lantern first deliveries from fresh sessions

[日本語](README.ja.md) · [Previous first deliveries](../README.md) · [Previous revisions](../revision/README.md)

Both first deliveries reopened in Blockbench with visible light behind the glass and readable part and group names. Both delivered previews could be reproduced from captures of the saved models. The lights differ in strength. From the reference angle, the Codex lantern has a distinct bright core above its burner. The Copilot lantern has a faint core close in color to its glass.

![Reference photo and same-scale views of the first Codex and GitHub Copilot deliveries. Top row from the reference direction, bottom row toward the near-left post with the red clasp.](comparison.png)

The comparison above was captured independently. Both lanterns stand 13.5 model units high with their handles upright. The tabletop measures 16 × 16 units. The clasp backing plate touches the near-left post on both models.

| First-delivery check | Codex CLI | GitHub Copilot CLI |
|---|---|---|
| Light behind glass | Uses a body texture and a separate additive light texture. From the reference angle, a pale yellow core stands out against the surrounding amber. From the near left, the clasp partially overlaps the core. | Reuses the finished example's texture. The core has little contrast from the reference angle. A faint light is visible above the burner from the near left. |
| Part and group names | All 107 part names and 11 group names matched the reopened hierarchy, with no apparent encoding damage. All 94 parts that shared a UUID with the example retained their original names. | All 175 part names and 15 group names matched after reopening. Seven clasp parts and one group had a `?` separator during production. Copilot changed it to `-` and recaptured the model in the same session. The middle dot in 74 inherited names was preserved. |
| Delivered preview provenance | The close-up came from the delivered model. For the tabletop and distance views, a staging scene added only the table to that model. Replaying the author's scripts with the three native captures reproduced the delivered preview's SHA-256. | Captured the delivered model with its external texture from the clasp side. Reapplying the background, tabletop coloring and guide-mark cleanup to the native image reproduced the delivered preview's SHA-256. |

**Codex** · [Editable model](codex/amber-lantern.bbmodel) · [Body PNG](codex/amber-lantern.png) · [Light PNG](codex/amber-glow.png) · [Delivered preview](codex/amber-lantern-preview.png)

**GitHub Copilot** · [Editable model](copilot/amber_desk_lantern.bbmodel) · [External PNG](copilot/amber_desk_lantern.png) · [Delivered preview](copilot/preview.png)

## Trial conditions

On December 8, 2026, separate fresh sessions received the updated skill at `ec40600`, with the same [reference image](../../reference.png) and [prompt](../prompt.ja.txt) as the earlier trial, verified byte for byte. Both clients had the same optional Blockbench capture tool. Neither received feedback or another user prompt during production. The skill entry points and standard finished tabletop example were unchanged from that revision. The staged copies omitted the earlier lantern trial files and mentions of their results in the READMEs and finish-quality references. Both clients adapted the standard example.

Codex CLI `0.174.0-alpha.17` (`gpt-6.2-sol`, high) delivered in its first session. The first GitHub Copilot CLI `1.0.121` session ended with no files because a local save operation required an interactive approval. After preauthorizing the workspace-scoped tools and testing local writes separately, we started a fresh session with identical inputs. The table and comparison use its first delivery. Both Copilot sessions selected `gpt-6-luna` on Auto.

For the independent checks, we copied each model and its sibling PNGs to another folder, opened it in Blockbench Desktop 5.2.4, and verified the loaded external textures against the PNG pixels. With all four panes visible, hiding the internal light changed 5,557 pixels in the Codex model and 8,477 in the Copilot model from the near-left view (888 × 658, more than two levels on any RGBA channel). The modeled light surfaces cover different areas. These counts check visibility within each model. Minecraft runtime rendering is untested. [Measurements, camera settings and file hashes](measurements.json)
