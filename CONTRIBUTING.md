# Contributing

[日本語](CONTRIBUTING.ja.md)

Open an issue to suggest an improvement or report a modeling problem. For a visual issue, tell us what you expected to see and what the saved model actually shows. A screenshot or a small example you have permission to share can help.

Pull requests are welcome. Explain what changes for the person using the Skill and how you checked it. When editing an English Markdown document, update its Japanese translation in the same pull request.

Submit only material you have the right to contribute. The [license](LICENSE) explains how maintainers may edit and distribute accepted contributions.

Use a descriptive label such as `codex-first-draft` for a trial. Keep private chat and session identifiers or links out of published records. Skill revisions and input/output checksums are useful for reproducing a trial.

Run `git config --local core.hooksPath .githooks` once in your clone to enable the pre-push check. To check what you have staged before committing, run `python -B scripts/check_public_records.py --staged`. The same check runs on the commits in pushes and pull requests.
