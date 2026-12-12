# Contributing

Pull requests are welcome. Explain what changes for the person using the Skill and how you checked it.

Submit only material you have the right to contribute. You keep your rights and give the maintainers permission to use, edit and distribute your contribution in official versions of the Skill under the [license](LICENSE).

## Report a problem

Search [existing issues](https://github.com/NPJigaK/minecraft-modeling-skill/issues?q=is%3Aissue) for the symptom, including closed reports. If you need to [open an issue](https://github.com/NPJigaK/minecraft-modeling-skill/issues/new?template=problem-report.yml), use a public example so others can reproduce the problem and find the solution later.

- **Keep** the Skill tag or commit, the relevant tool and version, the shortest steps, and the expected and actual results. Include the view, distance or pose and whether you reopened the saved model when appearance matters.
- **Replace** private names and paths with consistent stand-ins such as `example/model.bbmodel`. Preserve filename case and the folder layout if the problem depends on them. Reproduce the issue with a bundled example or a small model you can share.
- **Omit** client names, unpublished assets, credentials, raw logs, chat links and identifiers. Summarize errors in your own words. Check the title, screenshots, attachments, embedded images and metadata before posting. Issues, pull requests and their attachments are public.

For example, a report about a private model could use the bundled satchel to show the same symptom.

> I copied only `satchel.bbmodel` from v0.2.0 into an empty folder and opened it in Blockbench 5.2.4. I expected the orange patch on the front, but the bag was gray. Adding `satchel.png` beside the model and reopening it restored the colors.

When you verify a fix or workaround, add the steps and the version that worked to the same issue. Only publish material you have permission to share.

If even a minimal example would expose sensitive information, keep the details private. You may request a private reporting option without identifying the project or describing the sensitive issue.

## Contribute a visual example or trial

Use the items that apply to your change.

- [ ] **New example.** Describe the intended use and feature to inspect. Include the editable source (such as a `.bbmodel`), all external PNGs at their saved relative paths with matching filename case, and a finished preview.
- [ ] **Edit.** Link the baseline. Name what should change and what should survive. Compare the original and reopened edit in matching views or poses. Refresh affected previews and verification notes. [Model handoff](SKILL.md#build-from-reference-material)
- [ ] **Documentation only.** Check changed links, anchors and captions. Limit claims to what the cited evidence shows.
- [ ] **New or revised assets.** [Reopen the delivery](references/finish-quality.md#check-the-saved-model) in a clean folder with the supplied PNGs. Capture relevant views at the intended display size. Record tool versions, camera angle, distance or pixel scale, lighting, shaders and pose or clip time. For game captures, include Minecraft and loader versions. State limitations and unverified behavior.
- [ ] **Trial.** Record the shareable request, inputs, criteria, Skill revision, client and tool versions, and results. Link editable outputs and evidence for each finding. Include SHA-256 hashes of published inputs and outputs. [Recorded trials](docs/verification.md#recorded-trials)
- [ ] **Checks.** [Run the relevant tests](#running-the-checks). Inspect model coverage for asset changes, test affected previews and verify committed trial records and hashes.
- [ ] **Before posting.** Confirm sharing rights and required credit. [Remove private details](#check-public-records) from text, files, screenshots and metadata.

The [grassland glider trial](assets/examples/grassland-creature-two-clients/README.md) shows editable deliveries, matched handoff views, documented readback limitations and hashes you can reproduce.

## Check public records

Use a descriptive label such as `codex-first-draft` for a trial. Keep private chat and session identifiers or links out of published records. Skill revisions and input/output checksums are useful for reproducing a trial.

To check what you have staged before committing, run `python -B scripts/check_public_records.py --staged`. Before pushing, [check the commit range or enable the optional pre-push hook](docs/public-records.md#optional-pre-push-hook). Inspect existing hooks first. Changing `core.hooksPath` affects every hook in the clone.

Choose the [public-record check](docs/public-records.md) that covers your changes. Before publishing, follow the [release checklist](docs/release.md) to verify the tag, release description, inventory and packaged files.

## Running the checks

Use Python 3.11 or later and Node.js 24. The [workflow](.github/workflows/public-records.yml) runs history checks and tests as independent jobs on Ubuntu and Windows with Python 3.11 and 3.14. Both use full history. Pull requests cover the test merge and commits introduced since the base. Pushes cover the new tip and its history outside the old tip. When the old tip is unavailable, the check covers all reachable commits.

From the repository root, run `python -B scripts/run_tests.py` for the Python suite and `node --test tests/shockwave-player.test.cjs` for preview controls. The Python command discovers tests in `tests/` and exits with an error if none run.

To reproduce the [optional PNG decoder checks](docs/model-checks.md#what-png-validation-covers) in an isolated environment, run `uv run --no-project --isolated --with pillow==13.0.0 python -B -m unittest discover -s tests -p test_png_structure.py`. The standard suite skips the decoder comparisons when Pillow is absent. The model checker uses only the standard library.

When adding a model or deliberately changing coverage, inspect its `scripts/check_model.py --json` report and update [the per-file baseline](tests/test_model_inventory.py) with the expected counts and reasons. Use `None` for a section the checker could not measure. Review any new gap before accepting it.

With full Git history, run `python -B scripts/check_trial_records.py` to check [the committed trial evidence](docs/verification.md#checking-the-public-trial-files). See the [scan comparison and review notes](docs/scan-review.md) for the pre-push hook, subprocess environments and independent asset checks.

To check the distribution, run `git -c core.autocrlf=false -c core.eol=lf archive --format=zip -o skill.zip HEAD`, extract the ZIP into an empty directory and run `python -B scripts/check_skill.py path/to/extracted-folder`. The offline check reads the Skill's block front matter and looks for unfinished instructions. It checks single-line Markdown links and reference definitions in Markdown files and `LICENSE`, including filename case, heading anchors and line references.

Run `python -B scripts/check_bird_mech.py --compile` with JDK 21 on `PATH` to regenerate the example in a temporary directory, compare the Java mesh and PNG by size and SHA-256, and compile the mesh on its own. Omit `--compile` to check the two files with Python alone. If they differ, the check prints a regeneration command. Inspect the input change before replacing the tracked files.

The [preview rendering tests](tests/preview/README.md) run separately on Ubuntu with pinned browsers. Run them when changing the shockwave example or its saved preview.
