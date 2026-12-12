# Check a saved Blockbench model

Use the bundled checker to measure how parts meet and how many texture pixels they use per model unit in the saved pose. The checker uses Python 3.11 or later and its standard library. Keep the [field satchel model and its texture](examples.md#field-satchel-model-and-inventory-icon) together for this walkthrough.

## Run the checker

Run this command from the Skill folder containing `SKILL.md`.

```sh
python scripts/check_model.py assets/examples/field-satchel/satchel.bbmodel --target 1 --pair "Left handle foot" "Left handle upright"
```

Expect `[complete]`, 21 visible cuboids in one connected component, `surface contact` for the requested pair, and 126 measured faces at 1 texel per model unit on both U and V. Parts can share a component through a third part. Use `--pair` for each joint you need to verify, with exact names, outliner paths, or UUIDs. Inspect gaps and edge or point contacts in the textured model to decide whether they match the design.

Set `--target` to your model's intended texels per model unit. The default band is ±20% on each UV axis. Change it with `--relative-tolerance`, expressed as a fraction, when the project uses a different band.

For cuboids, each listed outlier shows the U and V values, their classifications and their signed differences from the target in texels per model unit. A positive delta is denser than the target. Each axis has its own rounding allowance based on its UV endpoints, even at zero tolerance.

Without a target, the cuboid list highlights collapsed UVs and unequal densities. It ignores U/V differences within the estimated UV rounding error or one part in a trillion of the larger value. The mesh list highlights collapsed UV triangles. All measurements remain in JSON.

- **Exit `0` and `complete`** mean the checker finished without reporting an issue. Disconnected parts, density outliers, or even zero measured UV faces can still appear in a completed report.
- **Exit `2` and `incomplete`** mean the report contains issues. Read `issues` even if some measurements are available. Invalid command arguments also exit `2` and print a usage error.

Geometry checks cover visible Generic Model v5 cuboids and [mesh surfaces](#mesh-geometry-and-uv-density) with supported transforms. The checker reads explicit per-face UVs and expands [Box UV layouts](#box-uv-and-multiple-textures). Box UV and mesh measurements were added after v0.2.0. Use the editor or target runtime to inspect skipped geometry, finished appearance, display transforms, and motion.

### Supported project files

The checker reads Generic Model projects (`meta.model_format` equal to `free`) with a file version of `5.<minor>` or `5.<minor>.<patch>`. Each placeholder is one or more ASCII digits, for example `5.0`, `5.10` or `5.2.4`. This is the checker's input syntax. The file version and the installed Blockbench version are separate.

| Reported issue | Next step |
| --- | --- |
| Malformed `meta.format_version`, such as `5`, `5.foo` or a JSON number | Reopen the original project in Blockbench and save a fresh copy. |
| Unsupported file version, such as `4.10` or `6.0` | Use a checker for that version or save a compatible 5.x copy if the editor supports it. |
| Unsupported `meta.model_format`, such as `java_block` | Inspect it in the native format. If you need Generic measurements, convert a copy and verify its transforms and UVs. |

Both fields are checked before measurement. Editing a version or format label by hand does not convert the project.

## Read the JSON report

```sh
python scripts/check_model.py assets/examples/field-satchel/satchel.bbmodel --target 1 --pair "Left handle foot" "Left handle upright" --json
```

- `geometry.requested_pairs[0].relation` is `surface_contact` and `axis_gap_model_units` is `0.0`. For a separated pair the axis gap gives a lower bound on separation. Check `geometry.components` and `geometry.edge_or_point_contacts` for other contacts to inspect.
- In `density.faces`, find `element.path` equal to `Handle/Left handle foot` and `side` equal to `north`. Its `texels_per_model_unit_uv` is `[1.0, 1.0]` and `target_comparison_uv` is `["in_range", "in_range"]`. Start with `density.concentrations` to locate parts with the most unexpected outliers.
- If present, `scope` lists hidden parts, unsupported elements, unassigned and measured faces, and clips left unevaluated. `density.skipped_faces` counts zero-area and unmapped face records when present. A `null` measurement indicates unavailable data. Inspect `density.textures_by_slot` for the PNG used and any `unavailable_links`.

### Check which elements were measured

The current checker resolves each `--pair` selector against saved names, outliner paths and UUIDs, including excluded parts. A typo produces an unknown-element message. A hidden part, an unsupported element, a failed parent transform and an element missing from the outliner each have distinct explanations. Both selectors are checked. Only successfully measured pairs appear in `geometry.requested_pairs`. Use a unique UUID when names overlap. If a saved name also collides with a UUID, use a unique path or rename the conflicting part in a working copy.

After a successful outliner traversal, `scope.element_counts.total` equals the sum of `measured`, `hidden`, `unsupported_element`, `group_transform` and `unresolved_placement`. The older `scope.unsupported_elements` combines the last three. Groups themselves do not count as elements. A hidden descendant counts only as hidden. Each visible descendant blocked by a parent transform counts once against the first failed ancestor in `scope.failed_groups`, which gives the group's UUID, path, error and skipped count. An element without an outliner placement has no saved path.

### Cuboids with reversed coordinates

A saved axis can run from a larger coordinate to a smaller one. The checker keeps each saved face name, UV rectangle and rotation. Use the saved `side` for density exceptions. The additional `local_side` locates the face before cube and parent rotations. For example, on a cuboid with reversed Y bounds the saved `up` face is physically on the lower side (`down`).

The midpoint uses the signed span. Each local length is `abs((to - from + 2 * inflate) * stretch)` before any rotation rescale. Increasing `inflate` can shrink a reversed span. Nonpositive stretch and inflation that crosses through zero to reverse an axis remain unsupported. A zero span stays zero for measurement, even if the editor adds a small preview thickness.

Both [grassland glider projects](../assets/examples/grassland-creature-two-clients/README.md) named `grassland_glider.bbmodel` measure 59 cuboids and 354 faces each. We opened the published files in Blockbench Desktop 5.2.4, compared mesh dimensions and world centers, and matched the two right whiskers' UVs to their mesh faces. The whiskers each measure 1.9 × 0.12 × 0.14 units. Their saved `up` faces lie at Y = 8 and 8.55, and their `down` faces at Y = 8.12 and 8.67. The [inventory tests](../tests/test_model_inventory.py) check their face mapping, gap and density.

### Box UV and multiple textures

The project sets the default `box_uv` mode. A cuboid can override it. For Box UV the checker expands the six rectangles from `uv_offset` and the signed edit dimensions, using Blockbench's rounding before applying any physical inflate or stretch. Mirroring reverses U and exchanges the east and west rectangles. The face keeps its own texture and quarter-turn rotation. Each texture has its own logical UV canvas and physical PNG size.

When the cube omits face records, the default texture is the first slot, or the last visible slot for layered rendering. When it supplies face records, all six are required. A face with a missing, false or null texture stays unassigned.

To reproduce the [four reference projects](../tests/test_box_uv.py), run this from a full source checkout with a new output directory.

```sh
python -B -c "import sys; sys.path.insert(0, 'tests'); from test_box_uv import write_box_uv_references; write_box_uv_references(sys.argv[1])" box-uv-examples
python -B scripts/check_model.py box-uv-examples/boxes.bbmodel --json
```

We reopened all four in Blockbench Desktop 5.2.4. Across nine cuboids, all 44 assigned rectangles, rotations and texture slots matched, and 10 faces were unassigned. The north face of `Net` measures about 1.333 and 3 texels per model unit on U and V. For comparison with renderer UVs, undo the preview's 1/64-unit edge inset before measuring the authored span.

### Mesh geometry and UV density

From the installed folder or the repository root, try a mixed model with a joint between two mesh parts.

```sh
python scripts/check_model.py assets/examples/grassland-creature-two-clients/fold-study/tucked-wingtip.bbmodel --pair "Wing membrane.L" "First pleat.L" --json
```

Expect `edge_contact` at this joint. The 21 cuboids and 8 meshes belong to one component through other contacts. The checker measures all 36 mesh faces as 56 triangles. Of these, 24 have collapsed UVs along seams. Review those seams in the textured preview even though the report is `complete`.

- **Coverage.** In `scope.mesh_coverage`, compare `elements`, `hidden` and `geometry_valid`. For valid visible meshes, `faces` counts saved polygons and `triangles` counts the triangles after splitting quads. Compare `contact_triangles` and `density_triangles` independently. Check `density_faces` and `unassigned_faces` for the corresponding face counts. A bad mapping can leave a usable contact measurement.
- **Contact.** The checker rotates local vertices around the mesh origin and applies the parent transforms. Each mesh is a surface with zero thickness. It does not infer a solid interior or test self-intersection. Positive-area overlap with another surface or a cuboid connects parts. A cut through the interiors of two mesh faces also connects them (`crossing`). Edge and point contacts alone leave parts in separate components. For a separated mesh pair, `primitive_separating_axis` refers to the triangle and opposing triangle or cuboid that supplied the gap bound. Other triangles may separate on different axes.
- **Density.** Each record in `density.mesh.triangles` identifies a face, three vertex keys, their UVs and the texture slot. The two values in `texels_per_model_unit_uv` measure the steepest rate of change of U and V across that triangle, in physical texels per model unit. `area_density` is the square root of `texel_area / model_area`. A UV triangle can collapse to a diagonal line even when both rates are positive. Look for `collapsed_uv` as well as target outliers.
- **Counting.** The existing `scope.measured_faces`, `scope.unassigned_faces`, `density.faces`, density summaries and face outlier counts still describe cuboids. Mesh summaries and triangle outliers are under `density.mesh`. For an intentional difference, use `--target 1 --allow-density "Wing membrane.L/trailing_seam"` to mark both triangles of this saved face. Choose the target for your own project.

Each face needs three or four distinct vertex keys. A textured face also needs a UV pair for each key. Invalid geometry, degenerate triangles, unsupported folds and scaled meshes or parent groups produce issues. Check the affected part in Blockbench before relying on the remaining measurements.

We compared the four bundled mesh projects with Blockbench Desktop 5.2.4. The vertex keys and diagonals matched across 3,308 triangles, with world coordinates within 0.0000005 model units. The checker reads saved UVs. The preview can slightly widen collapsed seams. The [inventory tests](../tests/test_model_inventory.py) include both the mixed models and the [all-mesh shield](../assets/examples/rx78-shield/rx78-shield.bbmodel).

### Report version 1

The current checker includes the integer `report_version` in every report, including failed delivery checks. The v0.2.0 release predates this field. Treat a missing version as unversioned. Check the version before reading a report and allow additional fields within version 1. The separate `format_version` and `model_format` come from the input model.

From Python, use `from scripts.check_model import inspect_model` in the repository root. For example, `inspect_model(path, target=1, tolerance=0.2, pairs=[("Left handle foot", "Left handle upright")])` returns a dictionary for the satchel. Pass a path string or `Path`, pairs of selectors and an optional `exceptions` sequence of density selectors. The target must be finite and positive and is required for exceptions. Tolerance must be in the range `0 <= tolerance < 1`. Invalid density options raise `ValueError` before opening the file. The CLI exits `2` with usage text on stderr and no report in that case.

The following excerpts show the JSON encoding. Python tuples become arrays and texture slot keys become strings. The satchel command above returns `complete` (exit `0`). The gap is in model units and density is in texels per model unit, in U then V order.

```json
{
  "report_version": 1,
  "format_version": "5.0",
  "status": "complete",
  "geometry": {"requested_pairs": [{"relation": "surface_contact", "axis_gap_model_units": 0.0}]},
  "density": {"faces": [{"texels_per_model_unit_uv": [1.0, 1.0]}]},
  "issues": []
}
```

A project missing its outliner returns `incomplete` (exit `2`). Here `null` means no measurement was possible. Other incomplete reports may still contain usable measurements.

```json
{
  "report_version": 1,
  "status": "incomplete",
  "geometry": null,
  "density": null,
  "issues": [{"area": "model", "location": "project", "message": "Missing or invalid outliner"}]
}
```

### Annotate a density exception

After reviewing an intentional density difference in the textured preview, use `--allow-density` with a cuboid selector or a selector followed by `/north` or another face name. The face stays in the report with `target_exception: true`. Any outlier it would contribute moves from `faces_outside_target` to `exceptions_outside_target`.

To see the counters change, use a demonstration target of 2 with a single annotated face.

```sh
python scripts/check_model.py assets/examples/field-satchel/satchel.bbmodel --target 2 --allow-density "Left handle foot/north" --json
```

Expect 125 unexpected outliers and one declared outlier, with exit `0`. The released v0.2.0 checker supports the three commands above. The `scope` object and delivery mode were added after v0.2.0. Near-contact and UV-boundary results can also vary by version.

The current checker rejects ambiguous selectors. For example, `Bracket/north` might mean a part literally named `Bracket/north` or the north face of `Bracket`. If both match, neither gets an exception. Look up the intended element's UUID in `geometry.components[].members`. Use one of the following forms with `--target` to bypass name and path matching.

| Intent | CLI | Python entry in `exceptions` |
|---|---|---|
| All measured faces of one part | `--allow-density-part UUID` | `(uuid, None)` |
| One face of that part | `--allow-density-face UUID north` | `(uuid, "north")` |

Use `north`, `south`, `east`, `west`, `up` or `down`. For each resolved selector, `density.exceptions` records the UUID, requested side (`null` for the entire part) and `matched_faces`. An empty match list means no face was measured for that selector and the report is incomplete. Overlapping exceptions count an outlier only once.

## What PNG validation covers

The checker uses the PNG's physical dimensions for UV density. `png_size` checks the signature, chunk boundaries and CRCs, header dimensions and encoding, presence and size of an indexed palette, recognized critical chunks and a final empty `IEND`. It rejects APNG animation. It inflates the image data to at most 256 MiB of scanlines and checks the zlib stream, expected row lengths and filter codes 0–4, including each nonempty Adam7 pass.

These checks establish the row layout needed for measurement. They do not apply the row filters, validate every palette index or interpret every ancillary chunk. To check actual pixels, load the whole image in a decoder. Reopen the delivered model in the target editor or game to judge UV placement, transparency, color and animation at the intended display size.

The [optional decoder tests](../tests/test_png_structure.py) compare the structural result with a full Pillow decode. The following outcomes were verified with Pillow 13.0.0.

| Fixture | Structure check | Pillow |
| --- | --- | --- |
| RGBA, packed palette with transparency, seven-pass Adam7 | Expected dimensions | Expected RGBA pixels, including the transparent color |
| Filter code 5 | Rejects | Rejects |
| Unknown critical chunk or indexed image missing its palette | Rejects | Loads an image |
| One-byte `pHYs` metadata with a valid CRC | Returns dimensions | Rejects the short payload |

### Compare linked and embedded textures

In `density.textures_by_slot`, `measurement_source` gives the PNG used for UV density. The first readable saved link wins (`linked`). If no link resolves, the checker can measure the saved data URL (`embedded`). It records failed links in `unavailable_links`. A normal run checks textures used by measured faces. Use `--delivery` to check every slot, including unused textures.

When a slot has both a readable link and an embedded data URL, the [PNG reader](../scripts/check_model.py) compares byte lengths and SHA-256 first. Look for `source_comparison.status`.

| Status | Meaning | Action |
| --- | --- | --- |
| `identical` | Both byte counts and hashes match. Comparison stops here. | Continue with the usual visual checks. |
| `same_pixels` | File bytes differ. Dimensions and decoded RGBA samples match. | Check metadata or color profiles if the images look different. This result alone permits exit 0. |
| `different_pixels` | Dimensions or at least one sample differ. | Choose the intended paint, relink or refresh the saved copy, and rerun. The report is incomplete (exit 2). |
| `unverified` | The checker could not compare the copies. | Read the error, check both images independently and correct the input or delivery limit. The report is incomplete (exit 2). |

Different dimensions establish a mismatch after structural validation. For differing files with matching dimensions, the checker reconstructs static pixels, including palette transparency and Adam7 passes, and hashes 16-bit RGBA samples in row order. It preserves colors under zero alpha and ignores color management metadata. Pixel reconstruction is limited to 16,777,216 pixels per image. A valid linked PNG still supplies measurements if the embedded copy is damaged. The structural check runs on the measured PNG in every case.

## Troubleshoot

Keep detailed evidence in your local notes. For public reports, [remove private details and use a shareable example](../CONTRIBUTING.md#report-a-problem).

| Symptom | First check | Recovery | Evidence to report |
|---|---|---|---|
| Missing PNG | Check the texture slot's saved path, exact file name and case, and any fallback in `density.textures_by_slot`. | Restore or relink the correct PNG, reopen the saved model, and check the outgoing files together. [Check a delivery with external textures](../references/finish-quality.md#check-a-delivery-with-external-textures) | Slot, expected path, PNG used, and whether the delivery reopened. |
| Unsupported or unmeasured geometry or UVs | Read `issues`, `scope`, and `density.skipped_faces`. Check the format, affected parts and face mappings. | Use the matching editor to inspect transformed mounts and face UVs. Measure the affected surfaces directly if needed. [Check the saved model](../references/finish-quality.md#check-the-saved-model) | Part or face, reason it was skipped, alternate measurement, and any gap left. |
| Display differs from the preview | Reopen the supplied model and PNG. Match the view, pose, scale and lighting. If the mismatch only appears in-game, check the export and display transform used by the renderer. | Regenerate or reload the intended export with its textures. Compare it in the requested view in the target editor or game. [Check the in-game output](../references/modeling-decisions.md#check-the-in-game-output) | Expected and actual views, saved file or export, editor or game version, and screenshots. |
| Motion playback is unavailable | Check for the named clip in the saved model or a playable state in the target project. | Use the intended playback path when available. Check reachable poses and clearance, and mark playback unverified until you can watch the sequence. [Check joints and poses](../references/modeling-decisions.md#check-joints-and-poses) | Clip or state, checked poses or time range, and the playback dependency still missing. |

### Check the outgoing files

The current repository checker supports `--delivery`. Run this example from that checkout. If you have v0.2.0, reopen a copy of the model with just the supplied PNG in an empty folder instead.

```sh
python scripts/check_model.py assets/examples/field-satchel/satchel.bbmodel --delivery --include satchel.png --json
```

The satchel delivery returns exit `0`. Omit `--include satchel.png` to see an incomplete report and exit `2`. Include the Skill version when reporting a checker result. [Report what you verified](../references/finish-quality.md#report-what-you-verified).
