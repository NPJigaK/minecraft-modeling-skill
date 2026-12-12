# Modeling examples

[README](../README.md)

## Field satchel model and inventory icon

The **Finished model** in the [field satchel comparison](../assets/examples/field-satchel/comparison.png) shows the canvas flap, leather handle and brass buckle. Open the model with its texture to see where the handle attaches and how the UVs map the paint onto the buckle. [Editable Blockbench model](../assets/examples/field-satchel/satchel.bbmodel) · [Texture PNG](../assets/examples/field-satchel/satchel.png)

For the inventory icon, Astra kept a narrow strip of the right side to show the bag’s depth. At 16 × 16, the opening in the handle stays clear and the orange patch on the left reads separately from the brass buckle on the right. The native-size PNG is the editable icon. [16 × 16 icon](../assets/examples/field-satchel/inventory-icon.png)

![Finished field satchel model alongside its inventory icon at native size and at 8× magnification](../assets/examples/field-satchel/inventory-icon-preview.png)

## Placeable object example

Astra’s tabletop lantern is the **medium** shape-detail reference for vanilla-like placeable props. Its footprint is about 7 × 6 model units, and it stands about 13.5 units tall with the bail raised. One block measures 16 units. The original design uses a few steps on the roof and broad, shaded faces on the metalwork, with Create Deco’s Cage Lamp as a reference for that treatment. For work in an existing mod, follow that mod’s established style first. [Create Deco Cage Lamp model](https://github.com/talrey/CreateDeco/blob/98dd9713d73abfb030ad0fd6e16e21b3e1c8fc80/src/main/resources/assets/createdeco/models/block/cage_lamp.json)

The comparison uses the same camera position 2.5 blocks away for both lanterns, with matching lighting and an oak tabletop. The 1.25-block close-up shows the latch, the glass over the amber light and the feet meeting the tabletop. All three views were captured in Minecraft Java Edition 1.21.1 with shaders off. [In-game close-up](../assets/examples/tabletop-lantern/close-up.png)

![Tabletop lantern and vanilla lantern on the same oak tabletop, seen from the same angle and 2.5 blocks away](../assets/examples/tabletop-lantern/comparison.png)

In the editable model, rotate `Bail | fold X` about the X axis to fold the handle. The model was reopened with its sibling PNG in Blockbench 5.2.4. Through the sweep from 0° to −90°, the bail remained attached to both hinge pins and cleared the surrounding parts. [Editable Blockbench model](../assets/examples/tabletop-lantern/lantern.bbmodel) · [Texture PNG](../assets/examples/tabletop-lantern/tabletop_lantern.png)

## Posable creature example

The grassland glider tucks its wingtips against its flanks. When it opens them, the wings sweep out, lift and settle into a flat glide. The side view shows the changing silhouette. The rear view shows both wingtips and where the wings join the body. Both cameras were six blocks away in Minecraft Java 1.21.1 with NeoForge 21.1.265. [Editable model](../assets/examples/grassland-creature-two-clients/fold-study/tucked-wingtip.bbmodel) · [Texture](../assets/examples/grassland-creature-two-clients/fold-study/meadow_glider.png) · [Full game footage and playback notes](../assets/examples/grassland-creature-two-clients/README.md#in-game-wing-motion)

![The glider opens its wings over one second, seen from the side and rear in Minecraft](../assets/examples/grassland-creature-two-clients/fold-study/glide-in-game.gif)

For a revision, use the [matched underside views](../assets/examples/grassland-creature-two-clients/handoffs.png) to compare the **same** model before and after a width change. In [one handoff](../assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff) the width went from 8.00 to 9.33 units and the two bars survived. In the other it went from 8.10 to 8.85 with zero bars in either file. An accurate report for the second edit would say “The supplied wings had no underside bars. I widened the wings. Should I add the two bars from the brief?”

## Equipment example

Astra modeled the RX-78-2 shield from *Gundam Evolution* using the original Unreal mesh and base-color texture as its only visual references. The new pixel texture keeps the muted red face, pale gray-green rim and low gold cross legible. The long, tapered outline, open viewing slit and rear grip are modeled in 3D. [Editable Blockbench model](../assets/examples/rx78-shield/rx78-shield.bbmodel) · [Texture PNG](../assets/examples/rx78-shield/rx78-shield.png) · [Shield from four angles](../assets/examples/rx78-shield/preview.png)

In the preview, a 32-unit-tall player holds the shield in the left hand, lowered on the left and raised on the right. At the same scale in both poses, the shield is about 25 units tall. It clears the floor when lowered. When raised, a horizontal line from the left eye passes through the slit. Only the grip intersects the hand in either pose. The textured model was reopened in Blockbench 5.2.4. The two poses were checked offline. In-game fit is unverified.

![The RX-78-2 shield held at the player's left side and raised in front of the left eye, at the same scale](../assets/examples/rx78-shield/left-hand-fit.png)

<a name="wearable-armor-draft"></a>

## Wearable armor examples

Astra adapted the same *Gundam Evolution* RX-78-2 body for a classic 32-unit Minecraft player in three silhouettes, using the original Unreal mesh and base colors. These are the finished examples for low, medium and high wearable silhouettes. Adapt the shoulder width, plate thickness and other details to the subject and the user's request. Read across a row to compare the armor at the same scale. Read down a column to see what happens to the shoulders and yellow chest vents when both arms swing forward 80°.

![Low, medium and high RX-78-2 armor on the same player build. Both arms are lowered in the first row and raised in the second.](../assets/examples/rx78-wearable/preset-poses.png)

| Wearable silhouette | What to look for | Editable files |
|---|---|---|
| **Low** | The iron armor from Java Edition 1.21.1 supplies the worn shape and openings. The helmet leaves the wearer's face visible. The RX-78-2's colors and markings are painted on the armor. | [Blockbench model](../assets/examples/rx78-wearable/low/rx78-armor-low.bbmodel) · [Texture](../assets/examples/rx78-wearable/low/rx78-armor-low.png) |
| **Medium** (default) | The shoulder caps extend just past the upper arms and taper toward the neck. The face and both chest vents remain visible when the arms rise. | [Blockbench model](../assets/examples/rx78-wearable/rx78-armor.bbmodel) · [Texture](../assets/examples/rx78-wearable/rx78-armor.png) · [Closer shoulder comparison](../assets/examples/rx78-wearable/shoulder-poses.png) |
| **High** | Broader shoulder armor changes the front outline. The projecting chest and backpack add depth in profile. | [Blockbench model](../assets/examples/rx78-wearable/high/rx78-armor-high.bbmodel) · [Texture](../assets/examples/rx78-wearable/high/rx78-armor-high.png) |

In Blockbench's Animate tab, select `arms_down` or `arms_forward` to recall the same poses in each file. In the low model, toggle `mannequin` to see the armor on its own. Its four slots matched the visible outlines of Java 1.21.1 iron armor across eight views in both poses. With the arms down, the medium shoulders span 18.4 model units and the high shoulders span 24.0. All three files were reopened in Blockbench 5.2.4. In-game fit is unverified.

<a name="workbench-service-arm-draft"></a>

## Floor-mounted machine example

Astra’s workbench service arm is the finished example for a floor-mounted machine. Compare the center and right panels. The gray pads first clear the sides of the copper coupling, then grip it and lift it a quarter of a block. The one-block-high workbench in the preview shows the reach from the floor.

Open the editable model and play `pick_and_lift` to see when the pads meet the coupling and when it leaves the bench. The model includes the arm and the coupling. Playback was verified in Blockbench 5.2.4. In-game rendering is untested. [Editable model](../assets/examples/workbench-service-arm/service-arm.bbmodel) · [Pixel texture](../assets/examples/workbench-service-arm/service-arm.png)

![Floor-mounted service arm folded, reaching with open jaws, and holding the copper part above the workbench, at the same scale](../assets/examples/workbench-service-arm/service-arm-poses.png)

## Animated effect example

Astra recreated the white streaks from an RX-78-2 Hyper Hammer impact on a metal floor in *Gundam Evolution*. The three frames show the same burst at 20, 154 and 321 ms. A few thin streaks meet at the impact point. At full spread, the floor joints show through between the wider streaks. Open the [local player](../assets/examples/rx78-hammer-shockwave/preview.html) to try a different direction, stretch or fade duration. [Offline player and editing notes](../assets/examples/rx78-hammer-shockwave/README.md) · [Transparent streak texture](../assets/examples/rx78-hammer-shockwave/air-streaks.png) · [Editable motion settings](../assets/examples/rx78-hammer-shockwave/shockwave.js)

![White shockwave streaks appear over a tiled floor, spread with gaps between them, and fade](../assets/examples/rx78-hammer-shockwave/preview.png)

## Choosing an AI model

For work where visual fidelity matters, choose a capable AI model with strong image understanding and 3D reasoning. This can improve how closely a creature's silhouette follows its concept art or how convincingly a wing folds against its body. GPT-6.2 Astra is one option if your agent offers it. [OpenAI's 3D design examples](https://openai.com/index/introducing-gpt-6-2-astra-sol/)

In one matched trial, GPT-6.2 Astra and Sol both placed the raised sight and two lower grips of an RX-78-2 beam rifle correctly. Astra gave the recessed silver part more depth. Sol kept the main shapes legible with fewer cubes. The left column shows the candidate finished in a subsequent pass with the source 3D data. Only the middle and right columns used identical inputs. [Models, textures and comparison conditions](../assets/examples/rx78-beam-rifle-model-comparison/README.md)

![Finished candidate, Astra first draft and Sol first draft from the same side and front three-quarter cameras](../assets/examples/rx78-beam-rifle-model-comparison/finished-and-first-drafts.png)

Open the [finished project](../assets/examples/rx78-beam-rifle-model-comparison/finished/beam_rifle.bbmodel) together with its [texture](../assets/examples/rx78-beam-rifle-model-comparison/finished/beam_rifle.png). Compare the same views of each draft at play size before judging details at high magnification.

## Shape detail

You can ask for **low**, **medium**, or **high** shape detail in ordinary language. For example, “Make this creature with medium shape detail. Keep the broad planes of its wings and the stripe on the underside.” The preset guides the shape at its intended display size. Medium also specifies how to paint the visible surfaces.

| Preset | What to expect |
|---|---|
| **High** (default for new models) | Follow distinctive curves, tapers and recesses more closely where they remain visible. The finished RX-78-2 prop is one example. Its lens reads as round and the front section narrows gradually. |
| **Medium** | Describe curves with broad planes and a few visible steps. Paint highlights and shadows in distinct pixel clusters that read at play size. [Tabletop lantern beside a vanilla lantern](#placeable-object-example) |
| **Low** | Reduce each major part to its simplest recognizable volume. A lantern’s hinged hanging ring can be square if the hole stays open, the ring still pivots and the lantern is recognizable. If the round ring identifies that particular lantern, clip the corners to keep its rounded outline. Surface marks can carry secondary details. |

The two RX-78-2 rifle models were made before the presets existed and illustrate two possible finishes. Use an example suited to the subject and the surrounding world. Every level gets the same checks for textures, attachments, required motion and saved files. A requested texel density takes priority. Otherwise match comparable assets in the target mod. At a finer density, several neighboring texels can form one visible highlight. [Compare medium and high with and without textures](../assets/examples/rx78-beam-rifle-model-comparison/shape-detail.png)

You can also give feedback without naming a preset. Say “make it a bit more Minecraft-like” after seeing a **high** draft and the agent will revise its forms and paint toward **medium**, using a finished example that fits the subject and the project’s style. It keeps the colors, part positions and texel density unless you ask to change them.

## Wearable silhouette

For armor and other equipment worn on the body, choose how much the gear changes the player's outline. “Make this into wearable armor” starts at **medium**. In a request such as “use low for this armor,” the level selects the worn silhouette. You can specify shape detail or texel density separately.

| Preset | What it looks like on the player |
|---|---|
| **Low** | Use the exact equipped shape and size of the corresponding vanilla armor piece for the target version and slot. Paint the subject's colors, vents and markings onto those surfaces. An RX-78-2 helmet at this level would carry its V as a painted marking. |
| **Medium** (default) | Keep the player's build recognizable. Let features such as shoulder caps project a little where they identify the design. Astra's RX-78-2 shows how the caps extend past the upper arms while leaving the face and chest vents visible as the arms rise. [Editable model](../assets/examples/rx78-wearable/rx78-armor.bbmodel) · [Matched poses](../assets/examples/rx78-wearable/shoulder-poses.png) |
| **High** | Build a distinctive outline that can make the wearer look broader, taller or deeper at play distance. Give the design's characteristic armor parts enough volume to do that. Cataclysm's Ignitium Armor shows how layered torso armor, horned headgear and shoulder spikes can change several parts of the outline. [Author's armor model](https://github.com/lender544/new1.20.1/blob/819937203e22b4fa72fdeccc6c56ad415d65eeef/src/main/java/com/github/L_Ender/cataclysm/client/model/armor/Ignitium_Armor_Model.java) |

The same player proportions and joints underlie all three levels. For example, “low silhouette, high shape detail” keeps the vanilla helmet shape and puts the detail into its texture. Handheld shields and weapons use the usual shape-detail presets. [Compare the three RX-78-2 models and inspect their textures](#wearable-armor-examples)
