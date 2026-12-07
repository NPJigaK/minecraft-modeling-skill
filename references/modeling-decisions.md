# Modeling decisions and evidence

[日本語](modeling-decisions.ja.md)

Look up examples by the feature you are deciding how to model. Each section starts with what the original sources show, followed by the approach this skill uses.

## Choose a comparison model

In an account of how the horse was developed, Jens Bergensten explains that the horse at the time was more detailed than the animals around it and that he wanted to simplify its shape. The notes for Java Edition snapshot 17w45a record the introduction of a new model. Artist Athina Lau describes placing objects side by side to judge a model’s size. The Cobblemon modeling wiki also suggests referring to an existing model with a similar body shape when setting up bones. [Horse development](https://www.minecraft.net/en-us/article/meet-horse) · [17w45a](https://www.minecraft.net/en-us/article/minecraft-snapshot-17w45a) · [Interview with Lau](https://www.minecraft.net/en-us/article/everyday-genius) · [Cobblemon modeling guide, Step 4](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)

**Approach**. View one finished comparison model before building. Look outside the project when its examples are weak or absent, and select the closest match by role, shape, viewing distance, and style. Before adding detail, place the draft beside the example at the intended scale and compare their size, silhouette, colors, and level of detail. Take identifying features from the original subject's references.

Use galleries to compare the finished appearance in context. To draw conclusions about hierarchy, UVs, animation, or rendering, inspect the relevant model, texture, animation, or renderer at the cited revision. Try the examples at the intended size and in the relevant views or states before adopting a practice in your project. [Where to look by use case](use-cases.md)

## Set the in-game size

The first frog model was too big to fit on a lily pad once it was in the game. The team shrank its body and kept its large eyes. The axolotl developer explains that making the mob larger than the real animal made it easier to give it personality and to interact with it on a touchscreen. [Frog development](https://www.minecraft.net/en-us/article/mob-menagerie--frog) · [Axolotl developer Q&A](https://www.minecraft.net/en-us/article/caves---cliffs--part-i--dev-q-a)

**Approach**. When testing size, decide what to compare the model with and how it should look next to it. For a scout drone, place it next to the player’s shoulder to check that it reads as a small aircraft and that the wings are easy to make out. You can adjust both the wingspan and the wing thickness. If the request specifies a wingspan, keep it and use wing thickness or a color difference between the wings and body to make the silhouette readable.

## Preserve the source design

A 4J Studios artist explains that they modeled the Star Wars aliens to make their broad silhouettes readable and used just a few pixels for Kylo Ren’s mouth. This work was for a collaboration skin pack. [4J Studios artist interview](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack)

**Approach**. If the subject is recognizable by its build, check the silhouette in profile or from an oblique angle. If the face or color scheme is decisive, restore the main colors before checking it. Assessing only a monochrome silhouette can miss subjects you recognize by their faces.

## Evaluate style and fidelity

Before production, 4J Studios established each character’s features and colors along with a style for the whole pack. Individual artists used different workflows, and the team checked the finished work against the references, colors, style, and modeling, among other criteria. In the horse development account, the level of detail next to other animals was also a reason to revisit the model. [4J Studios production process](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack) · [Horse development](https://www.minecraft.net/en-us/article/meet-horse)

**Approach**. When comparing versions of the same subject, use the same references, style example, viewpoint, and display size. For a spyglass distinguished by a teal lens, a stepped brass barrel, and a leather grip, check whether their arrangement is clear in hand, the steps in the barrel are visible from the side, and the level of detail fits next to other tools. A thin seam can meet these criteria whether you model it in geometry or paint it into the texture. Revise the relevant detail if the steps disappear and the barrel looks like a stick, or if small, realistic reflections flicker and draw more attention than the lens.

For a series or batch, follow the active project's requirements for shared proportions, pixel scale, naming, export, and review. Before repeating a new setup, check a representative asset at its intended scale and verify that the saved model and any requested game output load through their intended paths. Use the result to decide which choices to share across the batch. [4J Studios production process](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack) · [Editing color variants](finish-quality.md#keep-color-variants-editable)

## Choose between solids and planes

In the pinned version of Cobblemon’s Porygon2 model, its bill is a cuboid 4 units wide, 2 high, and 5 deep. The parts for the left and right eyes, pupils, and closed eyes each have zero thickness along one axis and are arranged in parent-child relationships. The vanilla-derived Bedrock Edition Ender Dragon model uses both thick wing bones and zero-thickness wing membranes. [Porygon2 model definition](https://gitlab.com/cable-mc/cobblemon/-/raw/b2167a99028f940acdbfa99be7e12d4faa5d902b/common/src/main/resources/assets/cobblemon/bedrock/pokemon/models/0233_porygon2/porygon2.geo.json) · [Ender Dragon model definition](https://github.com/Mojang/bedrock-samples/blob/15701fa9c13923f12662984c32c124327e40e3d3/resource_pack/models/entity/ender_dragon.geo.json)

**Approach**. Identify where thickness defines the silhouette, where even a thin part needs to change state independently, and where surface color is enough. When choosing how to represent eyes, check whether they need to close or change where they look. These model definitions show the finished part structure. The reasons for those choices would have to come from the creators.

## Check joints and poses

Microsoft’s robot tutorial shows how to decide where each moving part should rotate and place the bone pivot there. The Cobblemon modeling wiki explains parent-child relationships using Sceptile’s arm. [Microsoft robot tutorial](https://learn.microsoft.com/ja-jp/minecraft/creator/documents/entitymodelingandanimation?view=minecraft-bedrock-stable) · [Cobblemon modeling guide, Step 4](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)

**Approach**. Reproduce representative poses in a single editable file to check how the model moves. When the path is established, check intermediate poses for detached parts, intersections, and unpainted surfaces, including on delivery of a posable file alone. For requested playback, also verify the sequence and speed through the actual playback path.

For a freely posable model, prefer folding and spreading the same wings. In the glider example, the concept places two pale bands on each wing's underside. Check the open wing from above and below, then fold it while watching from the side. A band can show while its surface faces the viewer and should disappear as that surface folds against the body. If a band appears on top of the open wing, inspect the paint and face UVs. If it appears only on the underside when open but faces outward when folded, inspect the shoulder and wrist rotations. Both problems occurred in the [glider trials](../assets/examples/grassland-creature-two-clients/README.md#what-changed-with-assigned-comparisons).

From the same viewpoint as the reference, compare where the folded tips end relative to the rump. If the format supports saved poses, check that the next agent can recall “Wings folded” and “Wings spread” from the editable model. When the request calls for two separate static display pieces, each can use geometry shaped for its own pose.

## Revise a prototype

The Phantom developer says they removed the prototype’s mouth because it looked puppet-like in the game and had no gameplay purpose. They also reduced the number of segments in the body and wings and exposed the skeleton to make the Phantom scarier. [Old and new Phantom models and their development](https://www.minecraft.net/en-us/article/meet-phantom)

**Approach**. If a part looks different than intended in motion, revisit what it was supposed to convey. You can omit details that make a distinctive feature less clear. If the subject becomes harder to recognize or loses its character, restore a color or part and compare the result.

For a local shape edit, judge the whole outline at normal play distance. In the wing-width example, the edit must preserve the shoulder attachment, wingtip and band positions. Keep visible steps if the outline still reads as one tapered wing. If the widened section looks like a separate plate, adjust just the adjoining edges until it reads as part of the wing. Compare the open underside before and after to check the outline and the positions of both bands. [Wing-width edit before and after](../assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff)

### Adding details to an adaptation or a new design

4J Studios explains that when adapting Star Wars aliens as skins, they could add geometry to make the original silhouettes readable. The Ben 10 team increased the texture resolution to distinguish the lock and chain on Kevin’s necklace. In both cases, you can trace a specific feature of the source to the way it was represented in Minecraft. The Phantom’s scarier skeletal appearance was added when the developer redesigned the new mob itself. [4J Studios on their work](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack) · [Ben 10 development](https://www.minecraft.net/en-us/article/ben-10-dlc--dev-q-a) · [Phantom development](https://www.minecraft.net/en-us/article/meet-phantom)

The team rejected a woollier lamb prototype in part because it looked like players could shear it, a mechanic baby sheep lack. The example shows how an added visual feature can shape what players expect. [Explanation from the lamb’s artist](https://www.minecraft.net/ja-jp/article/first-features-minecraft-cutest-drop-yet-jp)

**Approach**. If an antenna visible in the source disappears in the game, try thickening it or adding a cuboid to show it. To add a beak or landing gear to an existing bird-shaped design, look for evidence of that feature or a request to redesign it. Apply the same test to a painted mark if it looks like a new organ or piece of equipment.

### When asked to reduce rendering cost

Start this work only when the user asks to reduce rendering cost. Preserve the chosen appearance and motion while simplifying, for example by removing faces that stay hidden in every required pose. If a further change would be visible at normal play distance, show both versions from the same view at that size and ask before adopting it. Report a rendering improvement only when measured in-game with the same number of instances, scene, camera and settings before and after. If measurement is unavailable, report the asset changes you verified.

## Choose texture resolution and dimensions

The pinned Ghast model maps a 16×16 UV region to a 72×72 face. Step 6 of the Cobblemon modeling wiki uses Charmander to explain how to create textures and set the texel density for that project. The Blockbench style guide illustrates mismatched pixel sizes across parts and UV stretching. [Ghast model definition](https://github.com/Mojang/bedrock-samples/blob/15701fa9c13923f12662984c32c124327e40e3d3/resource_pack/models/entity/ghast.geo.json) · [Cobblemon modeling guide, Step 6](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model) · [Blockbench’s illustrated guide](https://www.blockbench.net/wiki/guides/minecraft-style-guide/)

**Approach**. Distinguish overall image resolution, the UVs assigned to each face, and the visible pixel size in the game. Use the requested texel density or the target project's usual density when none is specified. Follow the project's naming and export conventions. Check the visible result at the chosen density before revising the resolution. [Choosing the working pixel scale](finish-quality.md#paint-at-the-working-pixel-scale)

## Choose an editable format

According to Blockbench’s format comparison, Java Block/Item, Bedrock Model, and Generic Model can all save editable projects as `.bbmodel` files. The Generic Model format ID is `free`. In Blockbench 5.2.4, the implementation supports cuboid rotation, bones, and animation. [Official format comparison](https://blockbench.net/wiki/blockbench/formats/) · [Generic Model definition (5.2.4)](https://github.com/JannisX11/blockbench/blob/v5.2.4/js/formats/generic.ts)

**Approach**. Use Generic Model and its features for the editable source of a new model whose target is still undecided. When the target is known, work within that format’s constraints for rotation, articulation, and UVs from the start. The comparison table describes what each format is for and what it supports. The default follows from the format’s suitability for the intended use.

## Check the in-game output

Blockbench saves editable projects as `.bbmodel` files. The Fabric mob example covers the model and renderer classes, the PNG texture, and registration. NeoForge also explains how entity rendering and registration work. In the official Bedrock Edition tutorial, the client-side entity definition refers to the robot’s geometry and PNG texture. [Blockbench save format](https://blockbench.net/wiki/docs/bbmodel/) · [Fabric mob example](https://docs.fabricmc.net/develop/entities/first-entity) · [NeoForge rendering guide](https://docs.neoforged.net/docs/entities/renderer/) · [Bedrock Edition robot example](https://learn.microsoft.com/ja-jp/minecraft/creator/documents/introductiontoaddentity)

**Approach**. Check that the editable model saves correctly. Separately, check the export and verify that the game can load it through the intended integration. For an existing mod, identify the target version and dependencies first and use documentation for the matching versions. If the project uses a custom loader, follow the path already used by a similar model in the project.

## Validate in the development environment

A `.bbmodel` file is JSON. Blockbench’s official documentation records changes between format versions, including how groups are stored and the direction of rotation keys. Inspect and render the file using the format and version it declares. [Blockbench save format and change history](https://blockbench.net/wiki/docs/bbmodel/)

Use methods that can be rerun on the saved files without Blockbench. For requests that specify an editor, verify the required behavior there as well.

- **Data integrity**. Inspect the saved data to check that the faces in use resolve to textures and that the hierarchy references existing parts. If the model moves, compare the pivots, start and end poses, and playback duration with the source material. Standard JSON and image libraries can perform these checks.
- **Appearance**. Render using the geometry, UVs, textures, and parent-child transforms in the saved files. If you use an intermediate format, check that the parts, poses, and materials you want to compare survive the conversion. If any feature that the renderer cannot handle affects the appearance, state what the renderer covers.
- **Behavior in the target environment**. Use the target editor for requests that call for playback in an editor and the project’s development client for requests that call for display in an existing mod. Report whether you verified the data, previewed the model, and tested actual loading or playback.

