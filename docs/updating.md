# Update a local installation

Choose a tag from [GitHub Releases](https://github.com/NPJigaK/minecraft-modeling-skill/releases) and read its notes and license before switching. For example, the [v0.2.0 release notes](https://github.com/NPJigaK/minecraft-modeling-skill/releases/tag/v0.2.0) describe changes to [client work and credit](https://github.com/NPJigaK/minecraft-modeling-skill/blob/v0.2.0/LICENSE#L20-L28).

## Inspect the active copy

Check which folder containing `SKILL.md` the agent loads in your workspace and record its path and registration scope. From that folder, run `git rev-parse --show-toplevel` using Bash (Git Bash on Windows). Confirm the Git root matches the skill folder. If Git finds no repository or reports a parent project, follow [agent-managed installations](#agent-managed-installations).

```sh
git rev-parse HEAD
git describe --tags --exact-match HEAD
git status --short --untracked-files=all --ignored
git diff --cached
git diff
```

Record the commit and exact tag when available. In the status output, the first column shows staged changes and the second shows unstaged changes. `??` marks untracked files and `!!` marks ignored files. The two diffs show the staged and unstaged edits separately. If you have private commits after the installed release, also review the diff from that release tag to `HEAD`.

## Prepare the new copy and switch

1. Keep the original folder, including `.git` and private files, as your rollback copy. From a private directory outside your agent's skill search paths, clone the chosen tag into a new folder. Check the revision against the intended release.

   ```sh
   git clone --branch v0.2.0 https://github.com/NPJigaK/minecraft-modeling-skill.git skill-v0.2.0
   git -C skill-v0.2.0 rev-parse HEAD
   ```

2. Reapply the text edits you want to keep. Use the old copy's staged and unstaged diffs and compare the two release tags for the same paths. Edit the new version of each file so it retains the release changes. Review the result with `git diff` in the new clone. Check untracked and ignored files too, since they do not appear in these diffs.
3. Copy private files individually after checking each destination. If upstream changed, moved or removed a binary you edited, keep your version separately while you decide how to carry the edit forward. Keep any edited models and their textures together. For files copied as-is, verify that the source and destination match in byte size and SHA-256. Reapply any relevant local rules from `.git/info/exclude` in the new clone.
4. Switch the agent's registration to the new folder at the same scope. For a fixed discovery path, close the agent session, move the original standalone clone to an unused private backup path outside the search paths, then move the new clone into the vacated path. Start a fresh session and check the loaded path and revision. To roll back, restore the old registration or move the new folder aside and put the original folder back. Confirm the path and revision again in a fresh session.

## Try an update from v0.1.0 to v0.2.0

Use the same Bash session for both blocks in an empty scratch directory outside any skill search path. Here `active-skill` stands in for a fixed installation path. Stop if a clone or move fails.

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
