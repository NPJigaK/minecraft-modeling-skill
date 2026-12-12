# Which copy of the Skill loads?

Keep **one copy** visible to your client when you can. If two copies share the name `minecraft-modeling-skill`, check the loaded path before you update either one. Use the [v0.3.0 installation ZIP](../README.md#installation) and check the [scan for that download](scan-review.md#release-evidence-for-v030).

## Tested locations

Each path below is a directory containing the complete release, with `SKILL.md` directly inside it. Workspace paths start at the project root. `~` is the test user's home.

| Client | Workspace | User |
|---|---|---|
| Codex CLI 0.131.0 | `.agents/skills/minecraft-modeling-skill` | `~/.agents/skills/minecraft-modeling-skill` |
| GitHub Copilot CLI 1.0.125 | `.github/skills/minecraft-modeling-skill` | `~/.copilot/skills/minecraft-modeling-skill` |

## v0.3.0 ZIP discovery

On December 13, 2026, we extracted the [verified ZIP](scan-review.md#release-evidence-for-v030) into each of the four locations above, one at a time. Each run used a fresh home, a fresh trusted project and a new client process on Ubuntu 24.04 under WSL 2. The package README identified `05463dc7e5378f2d4f93b6f632c7966bbf555f4f`.

Codex CLI's `skills/list` with `forceReload` and GitHub Copilot CLI's `skill list --json` each reported one enabled copy at the expected path. We checked the extracted `SKILL.md` against the ZIP by size and SHA-256. This measured discovery. It did not test hosted model responses, installers or multiple simultaneous ZIP copies.

## Earlier Git installations

With only one copy of [v0.2.0](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.2.0) present, both clients loaded the expected instructions at either scope. With **both copies present**, reversing the installation order gave the same results.

- **Codex** listed both paths. A plain-text `$minecraft-modeling-skill` mention through the [app server](https://learn.chatgpt.com/docs/app-server#skills) left both instruction bodies out of the first model request. Specifying either `SKILL.md` path loaded the corresponding copy.
- **Copilot** listed only the workspace copy in `copilot skill list --json`. Its `skill` tool loaded the workspace instructions by name. Moving the workspace copy out of discovery made the user copy available again.

If the wrong copy loads, close the session, move the extra standalone clone outside all skill directories and start a new session. Repeat the [active copy check](../README.md#installation). Keep any private work in the saved folder.

## Repeat the checks

The following steps reproduce the earlier Git tests for v0.1.0 and v0.2.0.

On December 13, 2026, each client ran with a temporary home and an empty, trusted Git project on Ubuntu 24.04.4 LTS (WSL 2, x86-64). Each observation used a fresh process. The test used clean clones of the [official repository](https://github.com/NPJigaK/minecraft-modeling-skill) from a local copy of the release tags.

1. Start with no copy visible. Put a clean v0.2.0 clone at one location in the table, check it, then add a second clone at the other location. Check which path and instructions the client loads after each change.
2. Move the first clone outside the search paths. Both clients loaded the remaining copy. Move that one out too. Neither client listed the Skill. Repeat with the other installation order in a fresh home and project.
3. At each location separately, start with [v0.1.0](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.1.0), [swap in v0.2.0 and restore v0.1.0](updating.md#prepare-the-new-copy-and-switch), then move the restored clone out. Both clients loaded the matching instructions at every step and stopped listing the Skill after removal. No clone needed to be deleted.

At each installed path, `git rev-parse HEAD` and `git describe --tags --exact-match HEAD` matched the public tag. The working trees stayed clean.

| Tag | Commit |
|---|---|
| `v0.1.0` | `ace3f9079c77bc4b4bf90f69ea9b3eb4e248cf6c` |
| `v0.2.0` | `a5ed6d1b444dcbb83d786190b23699ef9b6bb1d1` |

## What the test measured

A local test server stood in for the model. The test compared the loaded path and instruction body in the request to the installed file. The two releases use the same name but have different delivery instructions.

- **Codex** used `skills/list` with `forceReload`, then `turn/start` with one text item containing `$minecraft-modeling-skill Load the named skill and acknowledge. Do nothing else.` The second test sent the same text plus a `skill` item with the name and exact path.
- **Copilot** ran in offline mode with the same prompt without the leading `$`. The test server requested the `skill` tool by name and inspected the context in the next request.

These checks cover manual Git installations at the paths above. They leave a model's choice of Skill, hosted responses, interactive pickers, desktop and editor integrations, managed installers, other search paths and other operating systems untested.
