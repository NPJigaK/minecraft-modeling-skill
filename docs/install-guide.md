# Minecraft Modeling Skill installation package

The installation ZIP contains the modeling instructions, three reference guides, example notes, the saved-model checker and the field satchel. It works offline with local project files. The complete repository also contains contributor tools, tests, the full gallery and development projects. Those files have a [separate scan and open review](scan-review.md). The v0.2.0 release predates this package.

## Getting started

Keep the extracted `minecraft-modeling-skill` folder together. Register it in the project scope supported by your agent and start a new session. Ask the agent to identify the [Skill instructions](../SKILL.md) it loaded and name a check under “Deliver and Verify”. Check the [supported inputs](../README.md#input-support) and the [license](../LICENSE), including credit for client work.

Try this with your own sketch or use the [field satchel comparison](../assets/examples/field-satchel/comparison.png) for private practice.

> Make an editable Blockbench model of this field satchel for Minecraft Java Edition. Preserve the opening in the handle, the orange patch and the brass buckle. Supply its PNG and a finished preview.

To check the supplied example, run this from the installed folder with Python 3.11 or later.

```sh
python -B scripts/check_model.py assets/examples/field-satchel/satchel.bbmodel --delivery --include satchel.png
```

Expect `complete`, 21 visible cuboids and 126 measured faces. The [checker guide](model-checks.md) explains the measurements. The checker can read linked textures and write temporary files in delivery mode. Review the model and its paths first. For a new delivery, isolate the incoming files and list each intended PNG with `--include`. The package grants no tool permissions. Review requests for file or tool access in your agent.

## Optional examples

The [example guide](examples.md) describes the other designs offline. Use your own examples when working offline. Links to additional assets and full-project instructions open the source revision on GitHub. Fetching the gallery, running a player or generating example code is optional. Those files fall outside the installation scan.

- **Handoff.** Compare each requested feature in the original and edited poses with the same camera. Record whether it was present before editing. [Handoff observations](../assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff)
- **Source comparison.** Measure the overall dimensions before adding detail. Check the same views at the expected display size. [Example project](../assets/examples/rx78-beam-rifle-model-comparison/README.md#working-from-the-unreal-asset) · [Editable example](../assets/examples/rx78-beam-rifle-model-comparison/finished/beam_rifle.bbmodel)
- **Animation.** Check the starting pose, the largest spread and the fade against a consistent background. The optional player and its settings belong to the [full project](../assets/examples/rx78-hammer-shockwave/README.md).
