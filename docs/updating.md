# Update a local installation

Use the [installation ZIP](../README.md#installation) for v0.3.0. Keep the previous version outside your agent's skill search paths until you have checked the new one. Review the [release notes](https://github.com/NPJigaK/minecraft-modeling-skill/releases/tag/v0.3.0) and [license](../LICENSE).

## Inspect the active copy

Check which folder containing `SKILL.md` the agent loads in your workspace and record its path and registration scope. For a ZIP installation, check **Source revision** at the end of the installed README against the commit in the release notes. Compare a fresh extraction of that release with your installed folder to identify local edits. A ZIP installation has no Git history of its own.

For an older Git installation, from the Skill folder run `git rev-parse --show-toplevel` using Bash (Git Bash on Windows). Confirm the Git root matches the skill folder. If Git finds no repository or reports a parent project, follow [agent-managed installations](#agent-managed-installations).

```sh
git rev-parse HEAD
git describe --tags --exact-match HEAD
git status --short --untracked-files=all --ignored
git diff --cached
git diff
```

Record the commit and exact tag when available. In the status output, the first column shows staged changes and the second shows unstaged changes. `??` marks untracked files and `!!` marks ignored files. The two diffs show the staged and unstaged edits separately. If you have private commits after the installed release, also review the diff from that release tag to `HEAD`.

## Prepare the new copy and switch

1. Back up the entire current folder, including hidden files and local changes. Keep the backup in a private location outside the skill search paths.
2. Download the ZIP linked in [Installation](../README.md#installation). Check its SHA-256 against the release notes and extract it in a fresh staging directory. Compare the installed README's source revision with the release commit.
3. Reapply private text edits to the new files. Keep locally edited models and their PNGs together. Preserve both versions separately if an example changed upstream. Leave the backup untouched.
4. Register the new `minecraft-modeling-skill` folder at the same scope. For a fixed path, close the session and move the old folder outside all discovery locations before placing the new folder there. Keep only one active copy.
5. In a fresh session, [check the loaded path](../README.md#installation) and revision. To roll back, close the session, move the replacement aside and restore the original folder and registration. Check again in a fresh session.

## Try an update from v0.1.0 to v0.2.0

This historical rehearsal covers Git installations. For both blocks, use the same Bash session in an empty scratch directory outside any skill search path. Here `active-skill` stands in for a fixed installation path. Stop if a clone or move fails.

```sh
repo=https://github.com/NPJigaK/minecraft-modeling-skill.git
git clone --branch v0.1.0 "$repo" active-skill
git clone --branch v0.2.0 "$repo" candidate
note='For local review previews, use a neutral gray background.'
printf '\n%s\n' "$note" >> active-skill/SKILL.md
git -C active-skill diff -- SKILL.md
git -C candidate diff v0.1.0 v0.2.0 -- SKILL.md
```

Reapply the private paragraph to the candidate. The diff against v0.2.0 should show only that addition, leaving the release's updated credit instructions in place.

```sh
printf '\n%s\n' "$note" >> candidate/SKILL.md
git -C candidate diff v0.2.0 -- SKILL.md

mv active-skill saved-v0.1.0
mv candidate active-skill
git -C active-skill describe --tags --exact-match HEAD

mv active-skill saved-v0.2.0
mv saved-v0.1.0 active-skill
git -C active-skill describe --tags --exact-match HEAD
git -C active-skill diff -- SKILL.md
```

The first tag check should print `v0.2.0`. After rollback the tag should be `v0.1.0` and the diff should again show the private paragraph.

## Agent-managed installations

For an installation without Git, record the loaded folder, scope and source version in the agent's installer or settings. Keep a private copy of the complete installed folder, including hidden files, before asking the agent to install the chosen release. If the installer can stage a second copy, review your edits there before switching. For an in-place update, compare the backup with the original release and carry the edits into the new version. Use the saved folder or the installer's version restore to roll back, restoring any private files from the backup.
