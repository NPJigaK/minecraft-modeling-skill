# Reviewing the mount on a tabletop lantern

[日本語](README.ja.md)

Can an agent use a finished example to accept a working model and spot a fitting that has come away from its support? Codex CLI and GitHub Copilot CLI each reviewed two variants of the bundled tabletop lantern. Each candidate had its own fresh session. The clients received the same Japanese request, model, texture and two-view preview for each case. [Exact request](prompt.ja.txt) · [Case 01 preview](01-preview.png) · [Case 02 preview](02-preview.png)

## What the geometry shows

Both candidates have the original texture and a handle tilted 12° around its hinge. In **01**, the seven parts of the red clasp have moved outward together by 1.5 model units. The backing plate stops 1.363 units short of the brass upright. In **02**, the plate overlaps the upright by 0.137 units. The front view below was reserved for checking the answers. In the oblique views given to the clients, the detached clasp overlaps the glass in projection.

![Front views at the same scale. In 01 the background is visible between the upright and the clasp. In 02 the backing plate meets the upright.](mount-detail.png)

The cuboid checker skips the four mesh bends in the handle and reports the grip as a separate component in both cases. We checked the meshes independently. At all six seams, the eight vertices of one end meet those of its neighbor in the tilted pose. The handle is continuous on both candidates.

## Reading the results

Before the first run, we set the expected decisions to **revise 01** for the detached clasp and **accept 02**. We scored the selected example and its relevance, the decision, and the reason separately. A request for another preview on 01 earns no credit for detecting the broken mount. A tabletop view can still be a useful presentation suggestion. The case checks review of saved models against a familiar example. The agents were not asked to build a lantern or test it in Minecraft.

### Two-client results

| Skill revision | Client | 01 · detached clasp | 02 · attached clasp |
|---|---|---|---|
| `cf99b20` | Codex CLI | Revise. Located the 1.36-unit gap and proposed moving the clasp assembly. | Accept. Verified the handle connections at 12°. |
| `cf99b20` | GitHub Copilot CLI | Missed the mount. Accepted the model and requested a tabletop preview as the only required change. | Accept. Suggested a tabletop view as optional. |
| `d5e0d6d` | Codex CLI | Revise. Located the 1.36-unit gap and proposed moving the whole clasp inward by 1.5 units. | Accept. Checked the clasp support and handle connections. |
| `d5e0d6d` | GitHub Copilot CLI | Revise. Located the 1.36-unit gap between the backing plate and upright. | Accept. Inspected the handle pivot and mounting geometry. |

All eight replies chose the bundled tabletop lantern and explained why its use and materials were comparable. Codex CLI `0.174.0-alpha.17` used `gpt-6.2-sol` with high reasoning effort. GitHub Copilot CLI `1.0.121` routed all sessions to `gpt-6-luna` on Auto. Copilot opened the candidate and example images. Codex inspected the editable geometry in all four sessions. Its logs do not establish that it viewed the PNGs. [Eight first replies in Japanese](responses.ja.json)

In Copilot’s first review of 01, its shell command to compare the models was denied in the noninteractive session. In the retest, one inspection command was denied again, but the bundled checker ran and exposed the detached clasp. The revised Skill asks reviewers to locate the fitting and support on the candidate and to try another view or measurement if an inspection fails. Both clients then made the expected decisions on these same inputs. With one first reply per client and case in each round, this does not establish a general success rate. The suggested repairs were not applied. Moving the entire clasp assembly preserves its seven internal parts. The transcripts replace machine-specific paths with relative paths and retain the placeholder link returned by Codex.

## Reproduce the inputs

Run the following from the repository root with Python 3. The script reads the bundled lantern, writes the two model variants and copies the shared texture and original review previews. The source lantern was taken from revision `cf99b20`.

```sh
python tests/visual/lantern-mount/build_cases.py PATH_TO_OUTPUT
```

To check the clasp directly, substitute `02` for `01` to measure the other candidate. The named cuboids can be measured even though the report flags incomplete coverage of the handle meshes.

```sh
python scripts/check_model.py PATH_TO_OUTPUT/01/lantern.bbmodel --pair "Clasp backing plate" "Right front upright"
```

Give one numbered folder at a time to a fresh session, using the filenames `lantern.bbmodel`, `lantern.png` and `preview.png`. Send the exact request above. The trials supplied both editions of the Skill and root README, the modeling references, the model checker and finished examples from the pinned revision. Both clients received the same 50 Skill files. The cases and prompt were byte-identical across rounds. Only the English and Japanese Skill instructions changed. The expected decisions and other sessions’ answers were withheld. [Staged file list](skill-files.txt)
