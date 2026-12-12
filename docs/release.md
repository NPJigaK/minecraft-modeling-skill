# Release checklist

Use the current review tools in a full clone. Keep the candidate ZIP, inventory and draft description outside the directory being checked. The complete source archive includes the examples, references, tests, license and contributor tools. It remains the only distribution for v0.2.0. Starting with [v0.3.0](scan-review.md#release-evidence-for-v030), offer one [installation ZIP](#verify-the-installation-zip). Keep the inventory as review evidence. GitHub also displays source archives for tags. Label those as source code in the release notes. Keep each inventory outside the folder it describes.

- [ ] Record the intended full commit ID independently of the local tag. Compare it with `git rev-parse 'refs/tags/v0.2.0^{commit}'`, substituting the candidate version. Check the English and Japanese installation links, the release notes, the attachment name and the source revision in the installed README against that version.
- [ ] Compare `LICENSE` with the previous release. Review the rights to ship the changed files and summarize any changes to terms or credit in the notes.
- [ ] Review the [public records](public-records.md) for the release range, both CI workflows and the [scanner report and coverage](scan-review.md). Record the individual findings and overall recommendation. Resolve publication concerns separately from the workflow result.
- [ ] [Check the release text](#check-the-release-text), including annotations and every proposed attachment name. Repeat after edits.
- [ ] [Verify the files](#verify-the-files) in a clean extraction against the inventory. Check the exact installation ZIP and the automatic source archive separately. Retain the inventory with the version and commit in the release evidence.
- [ ] Follow the README installation link in a fresh directory. Verify the resulting commit and local links. After publication, confirm the published tag, description, attachments and source archive match what was reviewed.

## Check the release text

The following Bash commands replay the [v0.2.0 release](https://github.com/NPJigaK/minecraft-modeling-skill/releases/tag/v0.2.0). Run them from the repository root with that tag fetched. For a candidate, substitute the intended tag and reviewed commit and prepare a UTF-8 JSON file locally in place of the GitHub CLI download.

```sh
work=$(mktemp -d)
tag=v0.2.0
commit=a5ed6d1b444dcbb83d786190b23699ef9b6bb1d1
gh api "repos/NPJigaK/minecraft-modeling-skill/releases/tags/$tag" > "$work/release.json"
python -B scripts/check_public_records.py --base v0.1.0 --head "$commit"
python -B scripts/check_release.py --tag "$tag" --commit "$commit" --release-json "$work/release.json"
```

The draft needs `tag_name`, `name`, `body` and an `assets` array with a `name` for each attachment. Use `[]` with no attachments. The check compares the local tag with the intended commit, follows annotated tags to their target and scans the names, annotations, title, notes and attachment names. The JSON file and each tag object have an 8 MiB limit. The command works offline and publishes nothing. Attachment contents need their own checks.

## Verify the files

To verify the [official v0.2.0 source ZIP](https://github.com/NPJigaK/minecraft-modeling-skill/archive/refs/tags/v0.2.0.zip), extract it into an empty folder. From a separate checkout of the current review tools, run the following command with the path of the extracted folder containing `SKILL.md`.

```sh
python -B scripts/distribution.py verify --manifest docs/releases/v0.2.0.inventory.json --root path/to/minecraft-modeling-skill-0.2.0
```

To prepare a candidate, continue in the same shell as the release text check. Disable checkout conversion for this archive command so a Windows Git configuration cannot change the bytes. The manifest records the original Git blobs, including their exact line endings. It covers paths, sizes and SHA-256 digests. It does not authenticate the publisher or check Unix permissions.

```sh
python -B scripts/distribution.py create --ref "$commit" --label "$tag" --output "$work/inventory.json"
git -c core.autocrlf=false -c core.eol=lf archive --format=zip -o "$work/skill.zip" "$commit"
python -B scripts/check_package.py "$work/skill.zip"
python -B -m zipfile -e "$work/skill.zip" "$work/unpacked"
python -B scripts/distribution.py verify --manifest "$work/inventory.json" --root "$work/unpacked"
```

Extract only an archive from a trusted source. For an independent check, use a separately reviewed inventory and point `--root` at the folder containing `SKILL.md` inside the extracted source archive. A Git checkout adds `.git` and may convert line endings. The verifier requires an exact distribution tree. It rejects missing, extra or changed files and links, then checks the Skill metadata and relative references.

The package checker accepts a directory or a ZIP. It checks text, paths, ZIP member names, comments and readable extra-field data, PNG text fields (`tEXt`, `zTXt`, `iTXt`) and GIF comments. It reads single-disk stored or deflated ZIPs in memory without extracting members. It reports other binary content and unparsed metadata separately. It cannot inspect image pixels, video, audio or arbitrary binary formats.

| Bound | Limit |
|---|---|
| Ordinary file, image or decoded PNG text field | 8 MiB each |
| ZIP or expanded member | 32 MiB each, with the ordinary file limit applied to non-ZIP payloads |
| ZIP central directory | 8 MiB |
| Combined file reads and expansion | 128 MiB |
| Entries and image records | 4,096 across the package and 4,096 records per image |
| Nesting | 4 nested ZIPs and 32 directory levels when walking an unpacked tree. ZIP member names are scanned as strings. |

An unsupported ZIP layout, broken supported metadata, link or exceeded limit makes the check incomplete. Investigate a nonzero exit before continuing. See [result codes and coverage](public-records.md#limits-and-results).

## Verify the installation ZIP

Build from the exact reviewed commit using its own tools. Use a fresh directory and a trusted checkout. The builder checks the committed files and local links. It writes one installation ZIP and a private working inventory. Each ZIP member has a fixed timestamp, path, mode and uncompressed encoding. The [installation guide](install-guide.md) becomes the package README. The [practice guide](practice.md) becomes the local verification page. Compare the [reviewed example list](../scripts/install-examples.txt) with the source tree. See the [two linked-texture projects and parity checks](scan-review.md#installation-zip) before reviewing historical file hashes.

```sh
commit=$(git rev-parse HEAD)
work=$(mktemp -d)
python -B scripts/build_install.py --ref "$commit" --output "$work/install"
zip="$work/install/minecraft-modeling-skill.zip"
inventory="$work/install/install.inventory.json"
sha256sum "$zip" "$inventory"
python -B scripts/check_package.py "$zip"
python -B -m zipfile -e "$zip" "$work/unpacked"
root="$work/unpacked/minecraft-modeling-skill"
python -B scripts/distribution.py verify --root "$root" --manifest "$inventory"
python -I -B "$root/scripts/check_model.py" "$root/assets/examples/field-satchel/satchel.bbmodel" --delivery --include satchel.png
```

Expect 139 verified files and a completed satchel check. Compare both SHA-256 digests with the **Installation ZIP** job for this commit. Check the [installation scan](scan-review.md#installation-zip) for that same build. A squash merge changes the commit linked by the guides. Rebuild and repeat on the final commit.

- [ ] Run `python -B scripts/run_tests.py` at this commit. Check that the [installation parity tests](../tests/test_install_parity.py) run. Decode every PNG, including both nested packs, and play the GIF and MP4. Reopen both linked projects from a relocated folder, checking the adjacent texture, UVs and display transforms.
- [ ] Register the extracted folder in fresh project and user scopes. Compare the same practical requests against the source Skill and the installation, keeping model, tools, prompts and scoring rules fixed. Check review accuracy and editing or creation quality separately. Record missing evidence and regressions.
- [ ] Attach only `minecraft-modeling-skill.zip` to the approved release. Record its SHA-256 and commit in the notes. Keep `install.inventory.json` with the evidence. After publication, download the attachment and compare size and SHA-256. Point the English and Japanese instructions to this exact artifact and verify the links. Retain prior assessments here and in the scan review.

The workflow builds and checks a candidate. Publication is a separate decision.

## Dry run with v0.2.0

On 2026-12-12 the manual clone command in the [tagged README](https://github.com/NPJigaK/minecraft-modeling-skill/blob/v0.2.0/README.md#quick-start) resolved to `a5ed6d1b444dcbb83d786190b23699ef9b6bb1d1`. The release had a lightweight tag and no uploaded bundle. Its four links led to the tagged Quick Start, examples, verification records and license. The license diff from v0.1.0 and the release notes both addressed client work and credit. The metadata and history checks passed.

The [v0.2.0 inventory](releases/v0.2.0.inventory.json) lists 162 files totaling 17,680,887 bytes. All matched both the GitHub source ZIP and the archive made with the command above. A Windows archive with automatic CRLF conversion differed in 50 text files. Disabling conversion for that command restored exact matches without changing global settings.

The Skill header and links passed in the fresh clone and extracted archive. The official ZIP check included two nested archives, 74 PNGs and one GIF. It reported no findings or incomplete checks. An opaque binary and a GIF extension remained outside text coverage. The [historical scan](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/48195314923) reported 7 High, 11 Medium and 0 Critical findings with 98.0% coverage and an overall recommendation of `DO_NOT_INSTALL`. [Review remains open](https://github.com/NPJigaK/minecraft-modeling-skill/issues/1). No release was published during the dry run.
