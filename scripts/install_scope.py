"""Review the paths entering the Skill ZIP separately from its scan report."""

from pathlib import Path


GUIDE = "docs/install-guide.md"
PRACTICE = "docs/practice.md"
EXAMPLES = Path(__file__).with_name("install-examples.txt").read_text(encoding="utf-8").splitlines()
PLAYBACK = "tests/visual/toolbox-motion/playback/"
FILES = (
    "LICENSE", "SKILL.md", GUIDE, PRACTICE, "docs/examples.md", "docs/model-checks.md",
    "references/finish-quality.md", "references/modeling-decisions.md", "references/use-cases.md",
    "scripts/check_model.py", *EXAMPLES,
    *(PLAYBACK + name for name in ("A.bbmodel", "B.bbmodel", "toolbox.png", "end-poses.png", "prompt.ja.txt")),
)
DESTINATIONS = {path: path for path in FILES}
DESTINATIONS.update({GUIDE: "README.md", PRACTICE: "docs/verification.md"})

COMPARISON = "assets/examples/rx78-beam-rifle-model-comparison/"
LINKED_PROJECTS = {COMPARISON + variant + "/beam_rifle.bbmodel" for variant in ("astra", "finished")}
