# Checking public records

Run the commands from a checkout that has Python 3.11 or later and Git. The [record checker](../scripts/check_public_records.py) looks for private chat links, labeled chat identifiers and fingerprints of identifiers previously removed from the project. Diagnostics give the object ID, category and line and withhold the matched value. A clean result only covers these patterns and the selected material.

## Choose the input

| Command | Material inspected | Full history needed |
|---|---|---|
| `python -B scripts/check_public_records.py --staged` | Paths and blobs in the entire staged index, including unchanged entries. Unstaged edits and untracked files are outside the scan. | No |
| `python -B scripts/check_public_records.py --head HEAD` | Paths and blobs in one committed tree. This is also the default with no flags. | No |
| `python -B scripts/check_public_records.py --base HEAD~1 --head HEAD` | Each commit reachable from the tip outside the base's history, including its message and complete tree. The example needs a parent commit. | Yes |
| `python -B scripts/check_public_records.py --base 0000000000000000000000000000000000000000 --head HEAD` | Commit messages and trees for the entire history reachable from the tip, including merged branches. | Yes |

Only the last two commands read commit messages. A range includes intermediate commits even when a later commit removed the text. An empty range, including a rewind to an ancestor, still checks the resulting tip and its message. A shallow clone can check the index or a snapshot if the objects are present. For history checks, fetch the missing history with `git fetch --unshallow` first. An explicit unknown base is an error.

The checker processes each distinct path and each distinct blob once per run. It skips submodule entries. It reads Git objects directly with lazy fetching and replacement objects disabled. Unmerged index entries, missing objects and truncated reads stop the check.

## Pushes and pull requests

- The optional [pre-push hook](../.githooks/pre-push) reads one update per ref. Each non-deletion gets its own range. A failed check stops the push, including other refs in that push. Deletions send no new objects and are skipped.
- New refs and unavailable old tips use all ancestors of the new tip. A force push with an available old tip checks the commits newly reachable from the replacement tip.
- A lightweight tag or an annotated tag resolves to its commit for the history scan. A tag targeting a non-commit cannot pass this check. Run the [release metadata check](release.md#check-the-release-text) separately for tag names and annotations, release titles, notes and attachment names.
- The [workflow](../.github/workflows/public-records.yml) uses a full checkout. Push jobs check the event's ref update. Pull request jobs check the proposed merge against the base after confirming that the head is included. The workflow runs tests independently of the history result.

## Optional pre-push hook

From the repository root, check where Git gets its hook settings and which directory it will use.

```sh
git config --show-origin --show-scope --get-all core.hooksPath
git rev-parse --path-format=absolute --git-path hooks
git rev-parse --path-format=absolute --git-common-dir
git worktree list
```

An unset `core.hooksPath` gives no output from the first command. Inspect the effective hook directory from the second command and the default `hooks` directory under the Git common directory. Files ending in `.sample` are templates. Setting `core.hooksPath` replaces the entire hook directory Git uses, including hooks other than `pre-push`. A repository-local setting is shared by linked worktrees, and a relative hooks path for a push is resolved from the worktree doing the push.

Review the [tracked hook](../.githooks/pre-push) before using it.

- If the effective directory already points to this repository's `.githooks`, the hook is configured.
- Otherwise, if a different path is configured, the default directory has active hooks, or the clone has linked worktrees, keep the existing setup and run the [manual check](#run-the-equivalent-check-manually).
- If `core.hooksPath` is unset, the default directory has no active hooks and this is the only worktree, opt in with `git config --local core.hooksPath .githooks`. Rerun the inspection commands to confirm. To undo this opt-in, check that the local value is still the one you added with `git config --local --get-all core.hooksPath`, then run `git config --local --unset core.hooksPath` and confirm Git again uses the default directory.

The hook needs Python 3.11 or later as a `python` executable on Git's `PATH`. If it reports `python: not found`, run `python --version` in the environment that launches Git. Restore access to the interpreter there. Leave any pre-existing hook configuration in place.

If you enabled the hook yourself using the steps above, you can also undo that opt-in and run the manual check with `python3`, the Windows launcher `py -3`, or the full path to Python. Check its version first. A manual check alone will leave the failing hook active on the next push.

### Run the equivalent check manually

Use a full-history clone and run the checker for each ref you will create or update at each push destination. Use the actual local tip in place of `HEAD` if you are pushing another branch or a tag. Skip ref deletions.

- For an existing ref, get the current remote object ID with `git ls-remote --refs "PUSH_URL" refs/heads/my-branch`, substituting the push URL and destination ref. For a named remote such as `origin`, `git remote get-url --push --all origin` lists its push URLs. A successful query with no result means the ref is new. Substitute the remote ID for `REMOTE_OID` in `python -B scripts/check_public_records.py --base REMOTE_OID --head HEAD` if `git cat-file -e "REMOTE_OID^{commit}"` succeeds.
- For a new ref or an old remote tip unavailable locally, run `python -B scripts/check_public_records.py --base 0000000000000000000000000000000000000000 --head HEAD` to check the full reachable history.

## Limits and results

An initial 8 KiB sample containing a NUL marks the blob as binary unless it begins with a UTF-16 byte order mark. The checker drains binary blobs in chunks and reports counts of unique objects by signature. Multiple identical copies count once. It reads UTF-8 and BOM-marked UTF-16 text in chunks of at most 64 KiB and decodes each bounded object as a whole so matches can cross chunks. Invalid sequences use replacement characters. The 8 MiB limit applies separately to each text blob and raw commit object. The number of paths, objects and commits still affects total memory use.

For public records, release metadata and package text, exit code `0` means no matching private reference within scope. Code `1` means at least one finding. Code `2` means the check could not finish, including when a limit was exceeded. An incomplete check takes precedence over an earlier finding. Resolve either nonzero result before publishing.

Use the [package check](release.md#verify-the-files) for ZIP members and image text. Ordinary Git scans do not unpack binaries, inspect their metadata or read text from pixels, video or audio. Neither check independently establishes authorship, licensing or the absence of all sensitive data.
