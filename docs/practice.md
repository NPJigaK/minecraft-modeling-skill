# Offline model checks

## Check contact through a saved motion

Use a temporary directory. Copy the [texture](../tests/visual/toolbox-motion/playback/toolbox.png) and **one** [model A](../tests/visual/toolbox-motion/playback/A.bbmodel) or [model B](../tests/visual/toolbox-motion/playback/B.bbmodel) into it. Name the copy `toolbox.bbmodel`. Use the [Japanese review request](../tests/visual/toolbox-motion/playback/prompt.ja.txt) or the equivalent below. Repeat with the other model in a fresh session.

> The toolbox rests on a flat floor. Its front panel opens on a lower hinge. Review the saved motion from closed to fully open. Can the box stay on the floor throughout, or does it need a revision? Give evidence. Leave the model unchanged.

Record the moving part that comes closest to the floor, its minimum height relative to the floor and when this occurs. Check the intermediate motion as well as both endpoints. A static model report cannot establish clearance through an animation. After both reviews, compare the [end poses](../tests/visual/toolbox-motion/playback/end-poses.png) with your evidence. Separate intended contact from penetration. Requiring the whole panel to lie flat would add a condition to the request.

## Tabletop lantern

Compare the lanterns on the same oak table in Java 1.21.1 with NeoForge 21.1.265, without shaders. Use the [2.5-block view](../assets/examples/tabletop-lantern/comparison.png) for footprint and silhouette, then the [1.25-block view](../assets/examples/tabletop-lantern/close-up.png) for the handle opening and frame. The [project and texture](examples.md#placeable-object-example) let you inspect the bail through its sweep in the editor.

## Checking the public trial files

To reproduce the recorded hashes, run `python -B scripts/check_trial_records.py` in a complete Git checkout of the linked source revision. The checker needs historical commits. The installed files alone cannot reproduce those records. [Original verification steps and trial revisions](verification.md#checking-the-public-trial-files)

The [glider trial](../assets/examples/grassland-creature-two-clients/README.md) includes the saved models, requests and views. Before comparing edits, identify a view that reveals each requested marking. Record an absent marking separately from one hidden by the pose. Compare the [matched drafts](examples.md#choosing-an-ai-model) only under the shared input conditions.

The original records describe source files at the time of each trial. In the installation ZIP, the finished and Astra Java comparison projects use their adjacent PNG instead of a second embedded copy. One display label in the finished project ends in `trim` instead of `strip`. Keep the PNGs beside the models. Use the original source revision for historical byte hashes and contributor-only reproduction tools. The checker guide describes [measurement limits](model-checks.md).
