# Revising the two tabletop lanterns

[日本語](README.ja.md) · [First deliveries and reference photo](../README.md)

The left column of each comparison is the first saved model. The right column is the revision. Both rows show the models reopened in Blockbench Desktop 5.2.4. The top row looks from the direction of the photo. The bottom row looks toward the near-left post and its red clasp. All panels use the same orthographic scale, camera targets and 16 × 16-unit tabletop.

## Codex CLI — light behind the glass

![Codex before and after, from the reference direction and the near-left corner](codex-comparison.png)

The first model showed amber glass and an apparently empty chamber. Codex took three passes. It adjusted the glass pivots and transparency, then gave the recessed diffuser its own emissive texture and added a second texture for the light that fades around it. Both views now show a pale yellow center above the burner and amber light around it.

With the glass in place, hiding the internal light changed 3,534 pixels in the front-left view, compared with zero in the first delivery. A 20 × 30-pixel sample at the core also brightened when the light was visible. The frame, handle, feet and clasp retain their original positions. The delivered preview comes from reopening the saved revision in Blockbench.

[Revised editable model](codex/amber_lantern.bbmodel) · [Body and glass](codex/amber_lantern.png) · [Emissive core](codex/amber_lantern_opal_emissive.png) · [Light falloff](codex/amber_lantern_falloff_additive.png) · [Revised preview](codex/amber_lantern_preview.png)

## GitHub Copilot CLI — part names and the delivered preview

![GitHub Copilot before and after, from the reference direction and the near-left corner](copilot-comparison.png)

The models look the same in both columns. Copilot restored the separator in 73 part names and one group name, including `Flame · ember heel` and `Bail handle · rotate X`. We matched the names to the original example by UUID. The saved file matches the first draft byte for byte after those 74 substitutions, and the external texture is byte-identical.

Copilot's first delivery used a mirrored image of the example. For the revision, Copilot specified the hashes of its saved model and texture. The verifier opened that pair in Blockbench and returned the two captures. Copilot assembled them at native resolution in a new preview. We checked both panels against those captures.

[Revised editable model](copilot/lantern.bbmodel) · [External texture](copilot/lantern.png) · [Revised preview](copilot/preview.png) · [Original delivered preview](../copilot/preview.png)

## Verification

We copied each revised model and all its sibling textures to a fresh folder and reopened it there. The editor loaded all three external PNGs for Codex and the single PNG for Copilot from those folders with matching pixels. Both clasps still meet the near-left post and all feet reach the tabletop at Y = 0. Both models retain their initial heights with the handles upright, 15.4 units for Codex and 13.5 for Copilot.

The revisions were made with Codex CLI `0.174.0-alpha.17` (`gpt-6.2-sol`, high) and GitHub Copilot CLI `1.0.121` (Auto, `gpt-6-luna`). Codex resumed its original session. Copilot received a copy of its first delivery in a fresh session, then resumed it to finish the preview. These checks cover the editable Blockbench files. Minecraft runtime rendering is untested. [Measurements and SHA-256 hashes](measurements.json)
