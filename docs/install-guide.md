# Minecraft Modeling Skill

The installation ZIP includes the modeling instructions, reference guides, all worked examples, a saved-model checker and two motion-review exercises. Keep each project with its PNG. The projects, comparison images and effect player work offline. Games, editors, agent services and build tools are separate.

## Getting started

Keep the extracted `minecraft-modeling-skill` folder together. Register it in the project scope supported by your agent and start a new session. Ask the agent to identify the [Skill instructions](../SKILL.md) it loaded and name a check under “Deliver and Verify”. Check the supported inputs and targets below, and read the [license](../LICENSE), including credit for client work.

Try this with your own sketch or use the [field satchel comparison](../assets/examples/field-satchel/comparison.png) for private practice.

> Make an editable Blockbench model of this field satchel for Minecraft Java Edition. Preserve the opening in the handle, the orange patch and the brass buckle. Supply its PNG and a finished preview.

To check the supplied example, run this from the installed folder with Python 3.11 or later.

```sh
python -B scripts/check_model.py assets/examples/field-satchel/satchel.bbmodel --delivery --include satchel.png
```

Expect `complete`, 21 visible cuboids and 126 measured faces. The [checker guide](model-checks.md) explains the measurements. The checker can read linked textures and write temporary files in delivery mode. Review the model and its paths first. For a new delivery, isolate the incoming files and list each intended PNG with `--include`. The package grants no tool permissions. Review requests for file or tool access in your agent.

## Choose a reference

| Task | Files to compare | What to check |
|---|---|---|
| Small prop or icon | [Satchel, texture and native icon](examples.md#field-satchel-model-and-inventory-icon) | Can you still see the handle opening and tell the two accents apart at the intended size? |
| Block or furniture | [Tabletop lantern](examples.md#placeable-object-example) | Match the camera distance, compare the footprint, then check the handle sweep. |
| Equipment | [Three wearable silhouettes](examples.md#wearable-armor-examples) | Hold body scale and pose constant. Check clearance in the raised-arm view. |
| Creature revision | [Before and after views](../assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff) | Record which requested details are present in the source before editing. |
| Articulated machine | [Service arm](examples.md#floor-mounted-machine-example) and [motion exercises](practice.md) | Watch the whole motion. Distinguish intended contact from penetration. |
| Animated effect | [Local player](../assets/examples/rx78-hammer-shockwave/preview.html) and [settings](examples.md#animated-effect-example) | Compare the initial shape, peak spread and fade against the same background. |

Start with the [example guide](examples.md). Read the example code before you choose to run it. Opening the effect player runs its local JavaScript. Generators in the example folders are optional and can overwrite outputs. Work on a copy. Only contributor tests, historical records outside the examples and external references require a separate lookup. [Scan scope](scan-review.md#installation-zip)
