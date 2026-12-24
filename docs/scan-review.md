# Reviewing SkillSpector findings

## Reviewing changes on main

The [SkillSpector badge](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml?query=branch%3Amain) tracks the workflow on `main`. The checkout and [installation ZIP](#installation-zip) are scanned independently. A passing checkout check can include known High findings. For the published installation ZIP, see the [v0.3.0 results](#release-evidence-for-v030).

The [checkout scan of 39553d7](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/48983457511) reported 7 High, 15 Medium and 0 Critical findings. The overall recommendation was `DO_NOT_INSTALL`. Coverage was partial at 103 of 105 components (98.1%). All 40 Skill references resolved. The scanner excluded the icon from analysis and could only partly inspect the finished model. Two Git metadata files were also excluded. Keep [issue 1](https://github.com/NPJigaK/minecraft-modeling-skill/issues/1) open while the High findings await further review.

The [baseline](scan-baseline.json) records each rule, file, reason for tracking it and what should trigger another review. All entries share the review date of 2026-12-12 and expire on 2027-06-12 UTC. Each signature is the SHA-256 of the scanner fingerprint, message, evidence, code excerpt and occurrence count, serialized by [the comparison script](../scripts/check_scan.py). Each copy matches once. The three similar findings in the verification tables have the same scanner fingerprint and distinct excerpts.

| Result | Condition |
|---|---|
| Fail | Missing, failed or inconsistent scan, different scanner version or mode, suppressed findings, expired review, any Critical finding, or a High finding with new or changed evidence |
| Warn | New or changed findings below High, missing reviewed evidence, fewer scanned components or references, lower coverage, new analysis limitations or lost reference coverage |
| Pass without a warning | The report remains within the reviewed scope. Known findings and the scanner recommendation remain visible. |

Both jobs set `fail-on: critical`. The action fails on a Critical finding even if the overall assessment is lower. Conversely, a Critical overall assessment alone can pass this threshold. When a scan produces a report, the checkout comparison or the [installation gate](#installation-gate) still runs, including after a threshold failure.

To reproduce the checkout comparison, unpack the workflow's report artifact and run `python -B scripts/check_scan.py path/to/results.json` from the repository root. An archive has a different scope as shown below.

When a check changes, inspect the affected code or asset and the report's reference and coverage records. A signature only covers the evidence the scanner reports. Review changes to a hook or binary directly even if its signature stays the same. For each decision to retain a finding, document the reason and renewal trigger, copy the reviewed signature from the diagnostic and link the supporting scan in the pull request. Check that removed entries really left the distribution. Renew the shared dates only after reviewing every entry.

## Installation ZIP

The **Installation ZIP** job builds the [installation package](release.md#verify-the-installation-zip) from the proposed commit in a separate checkout, verifies the ZIP and its extracted contents and runs the satchel delivery check. It scans the extracted folder with the same pinned static scanner as the checkout. Download `skillspector-install-results` for this report and `skillspector-results` for the checkout. Neither job suppresses findings. This result applies only to the tested ZIP.

### What the Skill can use offline

The [first candidate](https://github.com/NPJigaK/minecraft-modeling-skill/pull/145) included one editable example. An agent could read design notes but could not inspect the icon pixels, compare the wearable silhouettes, inspect wing pivots, play the effect or rehearse a contact review offline. The [installation guide](install-guide.md) now points to all 124 example files and a pair of [motion exercises](practice.md). The instructions, all three reference guides, example guide and model checker are shared between the checkout and the ZIP. Contributor tools, test answers and repository metadata stay in the checkout.

| Check | Single-project candidate | All-example candidate |
|---|---|---|
| Installed files | 12 | 139 |
| Editable projects | 1 | 20 gallery projects and 2 motion exercises |
| Images and footage | Two satchel PNGs | 66 PNGs, GIF and MP4, plus two PNGs inside the resource packs |
| Local code classified as executable | Model checker | Checker, two optional example generators and two scripts for the local player |

### Why the two Java project copies differ

Restoring the original projects and direct binary references produced `DO_NOT_INSTALL` in a static 2.13.9 trial. The Skill now links to annotated comparisons for the native icon and the high-detail drafts. Each comparison links to the actual local files. This keeps the assets in the scanned tree and gives the reader a view, scale and question to check.

Repeated data in two embedded PNGs triggered MP2. The builder verifies each decoded image against its adjacent PNG by byte length and SHA-256 before switching that project to a relative texture link. Keep each pair together. Removing the adjacent PNG loses the texture in these two copies. The finished project's display label ending in `strip` also hit the analyzer's `json_quote_ownership_limit`. With linked textures alone, the trial still returned `CAUTION` at 76/77 components. In the installation copy only, the label ends in `trim`. The UUID and hierarchy stay the same. The two originals and trial hashes remain in Git.

The [parity tests](../tests/test_install_parity.py) check every other model field, compare the remaining 122 example files byte for byte, and compare the JSON reports and exit codes for all 22 projects. Reports for unsupported formats must retain the same limits. In a relocated installation, Blockbench 5.2.4 reopened the two changed projects with their external PNGs, matching decoded pixels, 589 elements and all saved display transforms. These tests cover files and measurements. They cannot establish the quality of every new design an agent makes.

### Installation gate

Run `python -B scripts/check_scan.py --install path/to/results.json` on the installation report. Require `SAFE`, a score of at most 7, all 79 in-scope components fully inspected, no limitations, and all 41 direct Skill references resolved and analyzed. Check the exact component paths, including ten entries inside two example resource packs, five executable paths and 70 binary exclusions. Independently decode all 68 PNGs, the GIF and the MP4. SkillSpector's coverage percentage excludes these media.

The only expected finding is LP3 on `SKILL.md` for local file reads and writes. The checker follows texture links in normal mode and creates temporary files for delivery checks. Optional generators write example output. Review paths and file access with the host, keep inputs isolated and work on copies. The package does not grant tools automatically. Reassess changes to the scripts, package or scanner before changing this check.

## Release evidence for v0.3.0

Install the [ZIP attached to v0.3.0](https://github.com/NPJigaK/minecraft-modeling-skill/releases/download/v0.3.0/minecraft-modeling-skill.zip). The [installation scan](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/49018951680/job/150775697627) ran on the extracted files built from [`05463dc`](https://github.com/NPJigaK/minecraft-modeling-skill/commit/05463dc7e5378f2d4f93b6f632c7966bbf555f4f). SkillSpector 2.13.9 returned **SAFE**, score 7, with 0 Critical, 0 High and 1 Medium finding (LP3). All 79 in-scope components and 41 direct references were analyzed. No findings were suppressed. See the [installation gate](#installation-gate) for scope and file access.

The Windows and Linux builds matched the CI digest. Compare the downloaded ZIP with these values before extraction.

| Check | Expected value |
|---|---|
| Bytes | 16,035,112 |
| SHA-256 | `a4c43d1f73d3dbdbd0bdf35d71d36c241760657098f1b550d18e9d0a6b4a3f93` |

Use `Get-FileHash -Algorithm SHA256 .\minecraft-modeling-skill.zip` in PowerShell or `sha256sum minecraft-modeling-skill.zip` on Linux. After extraction, the **Source revision** line in the installed README should match the [release notes](https://github.com/NPJigaK/minecraft-modeling-skill/releases/tag/v0.3.0).

We verified all 139 files against the build inventory, decoded 68 PNGs including two pack textures, 60 GIF frames and 210 MP4 frames, and checked [discovery at both scopes](installation-checks.md#v030-zip-discovery). Both linked projects reopened with their adjacent PNGs in Blockbench 5.2.4.

GitHub's automatic source archives include developer tools and tests. The [checkout scan](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/49018951680/job/150775697855) reported 3 High and 27 Medium findings with 98.6% coverage and a recommendation of `DO_NOT_INSTALL`. The three High findings concern the optional pre-push hook and two Git metadata files. These paths are absent from the installation ZIP. Checkout findings remain under review in [issue 1](https://github.com/NPJigaK/minecraft-modeling-skill/issues/1).

## Release evidence for v0.2.0

SkillSpector recommended `DO_NOT_INSTALL` for v0.2.0. It reported 7 High, 11 Medium and 0 Critical findings with 98.0% coverage. Two High findings concerned Git metadata present in the checkout. The other five also appeared in the release tree. See the [hook and subprocess review](#hook-and-subprocess-review) and [independent asset checks](#independent-asset-checks).

[Release scan](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/48195314923) · [Report artifact](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/48195314923/artifacts/16234595762) · [Open triage](https://github.com/NPJigaK/minecraft-modeling-skill/issues/1)

## Checkout and release tree

On 2026-12-12 we scanned revision `a5ed6d1b444dcbb83d786190b23699ef9b6bb1d1` using Python 3.12 on Ubuntu 24.04 and SkillSpector 2.13.9 at `9af01233e8f77a83c230829787e243e56d5c24e7`, the [version pinned by the action](https://github.com/NPJigaK/skillspector-action/blob/69eb745a0286aea42a25892f3cafd44e57a5749c/Dockerfile). We used the static JSON scan with no LLM. At release time the [workflow](../.github/workflows/skillspector.yml) checked execution only.

| Input | High | Medium | Critical findings | Components scanned / in scope | Coverage |
|---|---:|---:|---:|---:|---:|
| Original Actions report | 7 | 11 | 0 | 96 / 98 | 98.0% |
| Clean Linux checkout | 5 | 11 | 0 | 96 / 98 | 98.0% |
| Checkout copy with two metadata files marked executable | 7 | 11 | 0 | 96 / 98 | 98.0% |
| Tracked files from `git archive` | 5 | 11 | 0 | 95 / 97 | 97.9% |

Every local scan completed, found one Skill named `minecraft-modeling-skill` and resolved all 39 references, including all eight references under `assets/`. The reference ledger marked 38 analyzed and the icon out of scope. Two analysis limitations remained. The aggregate assessment in each run was score 100, severity `CRITICAL`, recommendation `DO_NOT_INSTALL`.

The two SC9 findings on `.git/description` and `.git/info/exclude` were absent in the archive and in a fresh checkout where both files had mode 0644. Changing just these two files to 0755 in a disposable checkout reproduced both findings. This isolates a sufficient condition without assuming how the CI files got their permissions. The archive omitted the checkout's Git config and 14 sample hooks. Its denominator fell by one. All tracked files, including the actual pre-push hook, scripts and examples, remained present.

The following rule and file counts were common to all three local scans and the release report.

| Rule | Count | Locations |
|---|---:|---|
| SC9 | 1 | `.githooks/pre-push` |
| E2 | 2 | `scripts/check_public_records.py`, `tests/test_check_public_records.py` |
| AE1 | 2 | References in `SKILL.md` to the two assets below |
| LP3 | 1 | `SKILL.md` |
| AST4 | 5 | Two calls each in `scripts/check_public_records.py` and `tests/test_check_public_records.py`, one in `tests/test_check_model.py` |
| EA2 | 3 | `docs/verification.md` |
| MP2 | 2 | `assets/examples/rx78-beam-rifle-model-comparison/{astra,finished}/beam_rifle.bbmodel` |

To repeat the comparison, use a fresh directory with a pinned scanner in a separate environment. Keep the folder name constant. In an additional run with other basenames, AS3 flagged the historical Skill path at line 71 of `assets/examples/rx78-beam-rifle-model-comparison/run-record.json` in both trees. The same bytes scanned under the canonical name produced no AS3 finding.

```sh
name=minecraft-modeling-skill
git clone --depth 1 --branch v0.2.0 "https://github.com/NPJigaK/$name.git" "checkout/$name"
git -C "checkout/$name" rev-parse HEAD
mkdir -p "archive/$name" control
git -C "checkout/$name" archive HEAD | tar -x -C "archive/$name"
cp -a "checkout/$name" "control/$name"
chmod +x "control/$name/.git/description" "control/$name/.git/info/exclude"
for tree in checkout control archive; do
  skillspector scan "$PWD/$tree/$name" --no-llm --format json --output "$PWD/$tree.json"
done
```

## Hook and subprocess review

- **SC9, tracked hook.** Retain the [pre-push hook](../.githooks/pre-push) as opt-in executable code. Review it before setting local `core.hooksPath` to `.githooks`. It requires a POSIX shell, `dirname`, Git and Python 3 available as `python` on `PATH`. Git supplies ref updates on standard input. The hook skips deletions, resolves the proposed commit and calls the local checker. An unavailable old tip triggers a full reachable-history check. The hook invokes no installer or upload command.
- **E2, checker.** The release passed the parent environment to Git. The current [record checker](../scripts/check_public_records.py) now passes named settings for executable lookup, home and configuration, locale, temporary storage and Windows runtime paths. It preserves Git's repository, linked worktree, index, object store, shallow boundary, discovery and configuration file selection. It fixes `GIT_NO_LAZY_FETCH=1`, `GIT_NO_REPLACE_OBJECTS=1` and `GIT_OPTIONAL_LOCKS=0`. Command-supplied configuration, tracing, credential prompts and unrelated environment entries are omitted. The trial checker shares this environment.
- **E2, test harness.** The [tests](../tests/test_check_public_records.py) use temporary repositories, synthetic identities and isolated system and global Git configuration. Only the selected runtime entries are inherited. Tests exercise a separate index and object store and a linked checkout.

The two previous E2 signatures were retired from the checkout baseline. A return of either High finding now fails the comparison. The narrower environment still passes selected settings to Git. The scanner can flag these flows as TT2. Review the executable search path and Git configuration files, including the configured worktree and ownership settings. The checker does not require credentials. Keep secrets out of the runner.

## Independent asset checks

The two AE1 entries persisted in the export. The hashes below identify the exact bytes checked using Python's JSON and base64 decoders and Pillow 13.0.0. Both images passed PNG verification and a second open with full pixel decoding.

| File | Bytes | SHA-256 | Checks and limits |
|---|---:|---|---|
| [Inventory icon](../assets/examples/field-satchel/inventory-icon.png) | 446 | `06bcedb487af427ae4e1edf60171b5278239f54be0dfad524bdb180c30d28fa7` | Single-frame 16 × 16 RGBA PNG. Scanner reported `opaque_content`. |
| [Finished model](../assets/examples/rx78-beam-rifle-model-comparison/finished/beam_rifle.bbmodel) | 781124 | `fc7aad4e24704e0c76ccd4417b0a60cfe2ef12e0243d7001a859e31418962a82` | UTF-8 JSON, Blockbench 4.10 `java_block`, 454 elements and one texture. Scanner reported `json_quote_ownership_limit`. |
| [Companion PNG](../assets/examples/rx78-beam-rifle-model-comparison/finished/beam_rifle.png) and embedded copy | 31707 each | `2b3897a556772a6a709f985b4b35ba740d3c3e931494a57d1a62d3d7a093a98b` | Strict base64 decode, matching sizes and hashes, single-frame 512 × 512 RGBA PNG. |

The [inventory tests](../tests/test_model_inventory.py) check the recorded bytes, PNG structure and the embedded copy. When a file changes, rerun the pinned scan, check the reference ledger and the two limitations, and repeat the independent checks. For each PNG, call Pillow's `Image.open(...).verify()`, then reopen and call `load()`. Update the test and evidence together. Format and integrity checks leave the scanner's analysis gaps open.
