# Modeling decisions and evidence

[日本語](modeling-decisions.ja.md)

Look up examples by the feature you are deciding how to model. Each section starts with what the original sources show, followed by the approach this skill uses.

## Choose a comparison model

In an account of how the horse was developed, Jens Bergensten explains that the horse at the time was more detailed than the animals around it and that he wanted to simplify its shape. The notes for Java Edition snapshot 17w45a record the introduction of a new model. Artist Athina Lau describes placing objects side by side to judge a model’s size. The Cobblemon modeling wiki also suggests referring to an existing model with a similar body shape when setting up bones. [Horse development](https://www.minecraft.net/en-us/article/meet-horse) · [17w45a](https://www.minecraft.net/en-us/article/minecraft-snapshot-17w45a) · [Interview with Lau](https://www.minecraft.net/en-us/article/everyday-genius) · [Cobblemon modeling guide, Step 4](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)

**Approach**. View one finished comparison model before building. Look outside the project when its examples are weak or absent, and select the closest match by role, shape, viewing distance, and style. Before adding detail, place the draft beside the example at the intended scale and compare their size, silhouette, colors, and level of detail. Take identifying features from the original subject's references.

Use galleries to compare the finished appearance in context. To draw conclusions about hierarchy, UVs, animation, or rendering, inspect the relevant model, texture, animation, or renderer at the cited revision. Try the examples at the intended size and in the relevant views or states before adopting a practice in your project. [Where to look by use case](use-cases.md)

## Set the in-game size

The first frog model was too big to fit on a lily pad once it was in the game. The team shrank its body and kept its large eyes. The axolotl developer explains that making the mob larger than the real animal made it easier to give it personality and to interact with it on a touchscreen. [Frog development](https://www.minecraft.net/en-us/article/mob-menagerie--frog) · [Axolotl developer Q&A](https://www.minecraft.net/en-us/article/caves---cliffs--part-i--dev-q-a)

**Approach**. Compare the model with the parts of the scene that establish its scale. Check that its identifying features still read at that size. Keep required dimensions and use other shape or color cues to improve recognition within them.

## Preserve the source design

A 4J Studios artist explains that they modeled the Star Wars aliens to make their broad silhouettes readable and used just a few pixels for Kylo Ren’s mouth. This work was for a collaboration skin pack. [4J Studios artist interview](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack)

**Approach**. If the subject is recognizable by its build, check the silhouette in profile or from an oblique angle. If the face or color scheme is decisive, restore the main colors before checking it. Assessing only a monochrome silhouette can miss subjects you recognize by their faces.

## Evaluate style and fidelity

Before production, 4J Studios established each character’s features and colors along with a style for the whole pack. Individual artists used different workflows, and the team checked the finished work against the references, colors, style, and modeling, among other criteria. In the horse development account, the level of detail next to other animals was also a reason to revisit the model. [4J Studios production process](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack) · [Horse development](https://www.minecraft.net/en-us/article/meet-horse)

**Approach**. When comparing versions of the same subject, use the same references, style example, viewpoint, and display size. Look for missing shape cues and details that compete with identifying features, such as fine highlights that shimmer in motion. For details like seams, choose geometry or paint by what each contributes to the silhouette and surface at the intended size.

For a series or batch, follow the active project's requirements for shared proportions, pixel scale, naming, export, and review. Before repeating a new setup, check a representative asset at its intended scale and verify that the saved model and any requested game output load through their intended paths. Use the result to decide which choices to share across the batch. [4J Studios production process](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack) · [Editing color variants](finish-quality.md#keep-color-variants-editable)

## Choose between solids and planes

In the pinned version of Cobblemon’s Porygon2 model, its bill is a cuboid 4 units wide, 2 high, and 5 deep. The parts for the left and right eyes, pupils, and closed eyes each have zero thickness along one axis and are arranged in parent-child relationships. The vanilla-derived Bedrock Edition Ender Dragon model uses both thick wing bones and zero-thickness wing membranes. [Porygon2 model definition](https://gitlab.com/cable-mc/cobblemon/-/raw/b2167a99028f940acdbfa99be7e12d4faa5d902b/common/src/main/resources/assets/cobblemon/bedrock/pokemon/models/0233_porygon2/porygon2.geo.json) · [Ender Dragon model definition](https://github.com/Mojang/bedrock-samples/blob/15701fa9c13923f12662984c32c124327e40e3d3/resource_pack/models/entity/ender_dragon.geo.json)

**Approach**. Identify where thickness defines the silhouette, where even a thin part needs to change state independently, and where surface color is enough. When choosing how to represent eyes, check whether they need to close or change where they look. These model definitions show the finished part structure. The reasons for those choices would have to come from the creators.

## Check joints and poses

Microsoft’s robot tutorial shows how to decide where each moving part should rotate and place the bone pivot there. The Cobblemon modeling wiki explains parent-child relationships using Sceptile’s arm. [Microsoft robot tutorial](https://learn.microsoft.com/ja-jp/minecraft/creator/documents/entitymodelingandanimation?view=minecraft-bedrock-stable) · [Cobblemon modeling guide, Step 4](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)

**Approach**. Use the same articulated parts across representative free poses so markings move with their surfaces. Reopen the saved model and inspect the representative poses and the motion between them where the path is known. Check for detached parts, intersections, and unpainted surfaces, including areas visible only partway through the movement. When several joints define a pose, save it by name if the format supports this and verify that it can be recalled. For requested playback, verify the full sequence and timing through the intended playback path. Separate static displays can each use geometry shaped for their own pose.

The glider trials illustrate two reasons an underside marking can appear on the wrong side. The texture or face UV can place it on the wrong surface in the open pose. A joint rotation can also expose the correctly marked surface when it is meant to fold against the body. Comparing views of the same part in multiple poses helps locate the problem. [Glider trials](../assets/examples/grassland-creature-two-clients/README.md#what-changed-with-assigned-comparisons)

## Revise a prototype

The Phantom developer says they removed the prototype’s mouth because it looked puppet-like in the game and had no gameplay purpose. They also reduced the number of segments in the body and wings and exposed the skeleton to make the Phantom scarier. [Old and new Phantom models and their development](https://www.minecraft.net/en-us/article/meet-phantom)

**Approach**. If a part looks different than intended in motion, revisit what it was supposed to convey. You can omit details that make a distinctive feature less clear. If the subject becomes harder to recognize or loses its character, restore a color or part and compare the result.

For a local shape edit, compare the whole outline before and after at normal play distance. Preserve the details and attachments that the requested change leaves in place. In the wing-width trial, the open underside view showed how the wider section fit into the outline and whether the bands stayed in place. [Wing-width edit before and after](../assets/examples/grassland-creature-two-clients/README.md#what-survived-a-handoff)

### Adding details to an adaptation or a new design

4J Studios explains that when adapting Star Wars aliens as skins, they could add geometry to make the original silhouettes readable. The Ben 10 team increased the texture resolution to distinguish the lock and chain on Kevin’s necklace. In both cases, you can trace a specific feature of the source to the way it was represented in Minecraft. The Phantom’s scarier skeletal appearance was added when the developer redesigned the new mob itself. [4J Studios on their work](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack) · [Ben 10 development](https://www.minecraft.net/en-us/article/ben-10-dlc--dev-q-a) · [Phantom development](https://www.minecraft.net/en-us/article/meet-phantom)

The team rejected a woollier lamb prototype in part because it looked like players could shear it, a mechanic baby sheep lack. The example shows how an added visual feature can shape what players expect. [Explanation from the lamb’s artist](https://www.minecraft.net/ja-jp/article/first-features-minecraft-cutest-drop-yet-jp)

**Approach**. In an adaptation, use shape and texture to retain features supported by the source. An addition that reads as new anatomy or equipment needs source support or a design brief that calls for it, including when the addition is painted. For a new design, judge added details by the intended character and function.

### When asked to reduce rendering cost

When reducing rendering cost is in scope, preserve the chosen appearance and motion. Faces hidden in every required pose may be candidates for removal. Show visible trade-offs from the same view at normal play size and ask before adopting changes to the chosen appearance. Report a rendering improvement only when measured in-game with the same number of instances, scene, camera, and settings before and after. If measurement is unavailable, report the asset changes you verified.

## Choose texture resolution and dimensions

The pinned Ghast model maps a 16×16 UV region to a 72×72 face. Step 6 of the Cobblemon modeling wiki uses Charmander to explain how to create textures and set the texel density for that project. The Blockbench style guide illustrates mismatched pixel sizes across parts and UV stretching. [Ghast model definition](https://github.com/Mojang/bedrock-samples/blob/15701fa9c13923f12662984c32c124327e40e3d3/resource_pack/models/entity/ghast.geo.json) · [Cobblemon modeling guide, Step 6](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model) · [Blockbench’s illustrated guide](https://www.blockbench.net/wiki/guides/minecraft-style-guide/)

**Approach**. Distinguish overall image resolution, the UVs assigned to each face, and the visible pixel size in the game. Check the visible result at the chosen density before revising the resolution. [Choosing the working pixel scale](finish-quality.md#paint-at-the-working-pixel-scale)

## Choose an editable format

According to Blockbench’s format comparison, Java Block/Item, Bedrock Model, and Generic Model can all save editable projects as `.bbmodel` files. The Generic Model format ID is `free`. In Blockbench 5.2.4, the implementation supports cuboid rotation, bones, and animation. [Official format comparison](https://blockbench.net/wiki/blockbench/formats/) · [Generic Model definition (5.2.4)](https://github.com/JannisX11/blockbench/blob/v5.2.4/js/formats/generic.ts)

**Approach**. Use Generic Model for the editable source of a new model whose target is still undecided. When the target is known, work within its constraints for rotation, articulation, and UVs from the start.

## Check the in-game output

Blockbench saves editable projects as `.bbmodel` files. The Fabric mob example covers the model and renderer classes, the PNG texture, and registration. NeoForge also explains how entity rendering and registration work. In the official Bedrock Edition tutorial, the client-side entity definition refers to the robot’s geometry and PNG texture. [Blockbench save format](https://blockbench.net/wiki/docs/bbmodel/) · [Fabric mob example](https://docs.fabricmc.net/develop/entities/first-entity) · [NeoForge rendering guide](https://docs.neoforged.net/docs/entities/renderer/) · [Bedrock Edition robot example](https://learn.microsoft.com/ja-jp/minecraft/creator/documents/introductiontoaddentity)

**Approach**. Check that the editable model saves correctly. Separately, check the export and verify that the game can load it through the intended integration. For an existing mod, identify the target version and dependencies first and use documentation for the matching versions. If the project uses a custom loader, follow the path already used by a similar model in the project.

## Validate in the development environment

A `.bbmodel` file is JSON. Blockbench’s official documentation records changes between format versions, including how groups are stored and the direction of rotation keys. Inspect and render the file using the format and version it declares. [Blockbench save format and change history](https://blockbench.net/wiki/docs/bbmodel/)

Use repeatable checks on the saved files. Headless tools can read names, texture links and geometry. For appearance and capture, use the intended editor or runtime, or a renderer known to reproduce the materials, transforms and poses used in the delivery. If that equivalence is uncertain, check the visible feature in its intended environment. For example, open a standalone `.bbmodel` in Blockbench to check how transparent and emissive layers overlap. When the user specifies an editor, verify the required behavior there.

- **Data integrity**. Inspect the saved data to check that faces resolve to textures and that the hierarchy references existing parts. For movable parts, check pivots, fit, and clearance in representative poses. When playback is required, also verify the sequence and any timing established by the source, target, or brief. Standard JSON and image libraries can inspect file relationships and stored values.
- **Appearance**. Render the reopened geometry, UVs, textures and parent-child transforms. If you use an intermediate format, check that the required parts, poses and materials survive conversion. If a required visual feature remains unverified, identify it and label any available view as a draft preview.
- **Behavior in the target environment**. Use the target editor for requests that call for playback in an editor and the project’s development client for requests that call for display in an existing mod. Report whether you verified the data, previewed the model, and tested actual loading or playback.

