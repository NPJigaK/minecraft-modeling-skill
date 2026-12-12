# Reviewing SkillSpector findings

## Reviewing changes on main

The [SkillSpector badge](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml?query=branch%3Amain) tracks the workflow on `main`. A passing check can include known High findings. For the published release, see the [v0.2.0 results](#release-evidence-for-v020).

The [checkout scan of 39553d7](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/48983457511) reported 7 High, 15 Medium and 0 Critical findings. The overall recommendation was `DO_NOT_INSTALL`. Coverage was partial at 103 of 105 components (98.1%). All 40 Skill references resolved. The scanner excluded the icon from analysis and could only partly inspect the finished model. Two Git metadata files were also excluded. Keep [issue 1](https://github.com/NPJigaK/minecraft-modeling-skill/issues/1) open while the High findings await further review.

The [baseline](scan-baseline.json) records each rule, file, reason for tracking it and what should trigger another review. All entries share the review date of 2026-12-12 and expire on 2027-06-12 UTC. Each signature is the SHA-256 of the scanner fingerprint, message, evidence, code excerpt and occurrence count, serialized by [the comparison script](../scripts/check_scan.py). Each copy matches once. The three similar findings in the verification tables have the same scanner fingerprint and distinct excerpts.

| Result | Condition |
|---|---|
| Fail | Missing, failed or inconsistent scan, different scanner version or mode, suppressed findings, expired review, any Critical finding, or a High finding with new or changed evidence |
| Warn | New or changed findings below High, missing reviewed evidence, fewer scanned components or references, lower coverage, new analysis limitations or lost reference coverage |
| Pass without a warning | The report remains within the reviewed scope. Known findings and the scanner recommendation remain visible. |

The action uses `fail-on: none` so the comparison can run. To reproduce it, unpack the workflow's report artifact and run `python -B scripts/check_scan.py path/to/results.json` from the repository root. Use a checkout report for this comparison. An archive has a different scope as shown below.

When a check changes, inspect the affected code or asset and the report's reference and coverage records. A signature only covers the evidence the scanner reports. Review changes to a hook or binary directly even if its signature stays the same. For each decision to retain a finding, document the reason and renewal trigger, copy the reviewed signature from the diagnostic and link the supporting scan in the pull request. Check that removed entries really left the distribution. Renew the shared dates only after reviewing every entry.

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
- **E2, checker.** Retain the parent environment for [Git reads](../scripts/check_public_records.py). Repository discovery, linked worktrees, alternate indexes and object storage can depend on `GIT_DIR`, `GIT_COMMON_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY` and `GIT_ALTERNATE_OBJECT_DIRECTORIES`. Git also reads system, global and local configuration, including ownership checks. The checker sets `GIT_NO_LAZY_FETCH=1`, `GIT_NO_REPLACE_OBJECTS=1` and `GIT_OPTIONAL_LOCKS=0`. It uses argument lists and reads local objects. CI checks out full history with persisted credentials disabled.
- **E2, test harness.** The [tests](../tests/test_check_public_records.py) invoke Git and the current Python interpreter in temporary repositories, set synthetic author and committer names and email addresses, and disable commit signing per invocation. The inherited environment preserves executable lookup, Python setup, temporary storage, locale and Windows runtime settings such as `SystemRoot`. Run in a trusted development shell with no Git repository or index overrides pointing at another checkout.

Both E2 findings remain review concerns. Inherited configuration can change Git behavior, and child processes receive unrelated environment entries. Neither check requires credentials. Keep secrets out of the runner and review Git configuration and executable lookup before running repository code. No environment values were collected for this report.

## Independent asset checks

The two AE1 entries persisted in the export. The hashes below identify the exact bytes checked using Python's JSON and base64 decoders and Pillow 13.0.0. Both images passed PNG verification and a second open with full pixel decoding.

| File | Bytes | SHA-256 | Checks and limits |
|---|---:|---|---|
| [Inventory icon](../assets/examples/field-satchel/inventory-icon.png) | 446 | `06bcedb487af427ae4e1edf60171b5278239f54be0dfad524bdb180c30d28fa7` | Single-frame 16 × 16 RGBA PNG. Scanner reported `opaque_content`. |
| [Finished model](../assets/examples/rx78-beam-rifle-model-comparison/finished/beam_rifle.bbmodel) | 781124 | `fc7aad4e24704e0c76ccd4417b0a60cfe2ef12e0243d7001a859e31418962a82` | UTF-8 JSON, Blockbench 4.10 `java_block`, 454 elements and one texture. Scanner reported `json_quote_ownership_limit`. |
| [Companion PNG](../assets/examples/rx78-beam-rifle-model-comparison/finished/beam_rifle.png) and embedded copy | 31707 each | `2b3897a556772a6a709f985b4b35ba740d3c3e931494a57d1a62d3d7a093a98b` | Strict base64 decode, matching sizes and hashes, single-frame 512 × 512 RGBA PNG. |

The [inventory tests](../tests/test_model_inventory.py) check the recorded bytes, PNG structure and the embedded copy. When a file changes, rerun the pinned scan, check the reference ledger and the two limitations, and repeat the independent checks. For each PNG, call Pillow's `Image.open(...).verify()`, then reopen and call `load()`. Update the test and evidence together. Format and integrity checks leave the scanner's analysis gaps open.
