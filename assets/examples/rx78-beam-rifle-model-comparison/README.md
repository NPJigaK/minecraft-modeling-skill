# RX-78-2 beam rifle

[Input support](../../../README.md#input-support)

This handheld Minecraft Java prop is based on the RX-78-2 beam rifle in *Gundam Evolution*. Its long silhouette, raised yellow sight and recessed silver detail make it recognizable. The finished candidate and the two original submissions are available as separate editable models.

Open the [finished Blockbench model](finished/beam_rifle.bbmodel) with its [PNG texture](finished/beam_rifle.png) in the same folder. The [Java 1.21.1 resource pack](finished/RX-78-2_Java_1.21.1.zip) contains the corresponding item JSON and texture. The pack assigns this prop to a stick with custom model data `7802`. Validation covered the saved model, texture, item mapping and export. In-game hand placement is still to be checked.

![Finished Minecraft prop with a side view and a close view of the framed silver insert](finished/beam_rifle_preview.png)

## Working from the Unreal asset

We opened the loose, cooked UE 4.27 packages for the `SKM_WP0019_v01` skeletal mesh, its material instance and its base-color texture with the project’s CUE4Parse reader. The three packages supplied seven files in total (`.uasset`, `.uexp` and texture `.ubulk`). We decoded 8,276 LOD0 vertices, 9,922 triangles, UV0, normals, and a 1,024 × 1,024 base-color mip. The Minecraft texture was painted separately. The original game files and the four-view sheet were local production references.

This example covers a static adaptation from one loose UE 4.27 asset. Full-project import, reading game archives, other engine versions, and animation transfer are outside this test.

GPT-6.2 Astra refined its image-based first draft after we compared both submissions with the original. Cross-sections through the UE mesh showed that the front grip, rear grip and silver insert were all too thick. The new model narrows them, tapers the leading tip around its dark slit and gives the recessed insert a quieter gray within its dark frame. The yellow lens keeps its dark center. An earlier project model provided a comparison for each revision.

The finished model has 454 cuboids in seven named groups and a 512 × 512 atlas. Blockbench Desktop 5.2.4 reopened all 2,724 textured faces with their saved UVs and matched all seven display settings. This larger model has not been profiled in-game. [Input fingerprints, editor checks and outline measurements](verification.json)

With the original UE silhouette as the reference, the earlier project model overlapped it by **93.4% from the side and 92.5% from the front three-quarter view**. The new model reached **97.4% and 93.9%**. These figures measure the common area divided by the combined area of the aligned silhouettes. The separate visual check was whether the yellow lens, dark front slit and framed silver insert could be distinguished once textured.

At 128 pixels wide, both lower grips and the light insert still read as separate parts. The small ribs and slit become hard to distinguish. In a close view the new model has more visible steps along the barrel, and the earlier model preserves the fine line across the yellow lens more closely.

## Two first drafts from the same image

The trial workspace used excerpts of `README.md` and `README.ja.md` from `a2297a9` to withhold recommendations and benchmark solutions. [Reproduce the recorded hashes](../../../docs/verification.md#checking-the-public-trial-files).

Both agents received four views of the original game model, the same Minecraft machinery references, and the same English request. They worked separately in Codex CLI `0.174.0-alpha.17`, at high reasoning effort, with the same tools and Skill revision `a2297a9`. Each model had one run. The agents saw neither the earlier Minecraft adaptation nor the other agent’s output. Both selected Immersive Aircraft as a style reference. [Exact request](request.txt) · [Session instructions](harness.txt) · [Versions and file hashes](run-record.json)

The shared machinery sheet included Immersive Aircraft’s rotary cannon and warship, and the Ad Astra rover. The reference files came from these revisions. [Immersive Aircraft](https://github.com/Luke100000/ImmersiveAircraft/tree/7690eb782e8ca3d652a628c8ef74018722f64b0e) · [Ad Astra](https://github.com/terrarium-earth/Ad-Astra/tree/45abf0ec05ea837c3df457f42ae440b6675e9cf0)

![Side and front three-quarter views of the two first drafts at equal side length](first-drafts.png)

| First draft | What it captured | What the views revealed |
|---|---|---|
| [GPT-6.2 Astra](astra/beam_rifle.bbmodel) · [256 × 256 texture](astra/beam_rifle.png) | 135 cuboids. The recessed silver insert has visible framing and ribs. The front three-quarter view shows depth around the yellow lens. | The central collar looks heavy, the silver is bright and the lower projection ends in a broad, flat tip. |
| [GPT-6.2 Sol](sol/rx78_beam_rifle.bbmodel) · [64 × 64 texture](sol/assets/gundam_prop/textures/item/rx78_beam_rifle.png) | 39 cuboids. The long front section, yellow sight and two distinct lower projections read with relatively few large planes. | The sight surround and front tip look square. The bright silver block gives less sense of a part set behind an outer frame. |

Both placed the sight and lower parts in much the same locations. Astra captured more of this subject’s outline and recesses in this run. Neither the atlas dimensions nor the number of cuboids measures visual quality on its own.

Blockbench Desktop 5.2.4 reopened both submissions in relocated folders with their external PNGs. The comparison uses the reopened geometry and UVs, a common orthographic camera, neutral lighting, and a side length of 1,184 pixels before page layout. Each model keeps that scale when turned for the second view. The authors’ own previews remain in their submission folders.
