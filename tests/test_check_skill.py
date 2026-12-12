import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_skill.py"
FRONT_MATTER = "---\nname: minecraft-modeling-skill\ndescription: Build and review Minecraft models.\n---\n"


class CheckSkillTest(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.directory / "unpacked release"
        self.write("SKILL.md", FRONT_MATTER + "# Model workflow\nSee the [guide](docs/Guide.md#tool-setup).\n")
        self.write("docs/Guide.md", "# Tool setup\n\nUse the [sample](../assets/Sample.txt).\n")
        self.write("assets/Sample.txt", "Sample asset\n")

    def write(self, path, content):
        destination = self.root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")

    def run_check(self):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(self.root)],
            cwd=self.directory, capture_output=True, text=True, check=False,
        )

    def assert_passes(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def assert_fails(self, *messages):
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        for message in messages:
            self.assertIn(message, result.stderr)

    def test_unpacked_tree_with_relative_links_and_fragments(self):
        self.write("docs/Guide.md", "# Tool setup #\n# Tool setup\n<a name='tool-preset'></a>\n\nOptions\n-------\n")
        self.write("docs/Parts #1.md", "## caf\N{LATIN SMALL LETTER E WITH ACUTE}\n")
        self.write(".github/workflows/test.yml", "# Fixture workflow\n")
        self.write(".githooks/pre-push", "# Fixture hook\n")
        self.write("LICENSE", "# License\n\nSee the [guide](docs/Guide.md#options).\n")
        self.write(
            "README.md",
            "# Contents\n\n[Same page](#contents)\n"
            "[Lines](LICENSE#L1-L3) and [another line](LICENSE#L3)\n"
            "[Space and literal hash](<docs/Parts%20%231.md#caf%C3%A9>)\n"
            "[Repeated heading](docs/Guide.md#tool-setup-1) and [explicit anchor](docs/Guide.md#tool-preset)\n"
            "[Workflow](.github/workflows/test.yml) and [hook](.githooks/pre-push)\n"
            "[URL](https://example.invalid/missing#anchor) and [email](mailto:someone@example.invalid)\n"
            "[Asset reference][sample]\n[sample]: assets/Sample.txt \"A title\"\n"
            "\n[^note]: Text for a footnote.\n",
        )
        self.assert_passes()

    def test_ignores_fenced_and_inline_examples(self):
        self.write(
            "SKILL.md", FRONT_MATTER + "```md\n[TODO: example]\n[Example](missing.md)\n```\n"
            "`[TODO: example]` and `[Example](missing.md)` are literal.\n",
        )
        self.assert_passes()

    def test_moved_file_fails_with_source_location(self):
        (self.root / "docs/Guide.md").rename(self.root / "docs/Moved.md")
        self.assert_fails("SKILL.md:6:", "docs/Guide.md#tool-setup", "does not exist")

    def test_renamed_heading_fails(self):
        self.write("docs/Guide.md", "# Configuring the tool\n\n```md\n# Tool setup\n```\n")
        self.assert_fails("SKILL.md:6:", "anchor #tool-setup does not exist")

    def test_wrong_filename_and_directory_case_fail(self):
        self.write("LICENSE", "[Wrong filename](docs/guide.md) and [wrong directory](Assets/Sample.txt)\n")
        self.assert_fails("LICENSE:1:", "use 'Guide.md' instead of 'guide.md'", "use 'assets' instead of 'Assets'")

    def test_missing_local_image_inside_link_fails(self):
        self.write("README.md", "[![Preview](assets/missing.png)](https://example.invalid/)\n")
        self.assert_fails("README.md:1:", "assets/missing.png", "does not exist")

    def test_missing_reference_link_destination_fails(self):
        self.write("README.md", "[Example][example]\n\n[example]: <assets/Missing%20file.txt>\n")
        self.assert_fails("README.md:3:", "assets/Missing%20file.txt", "does not exist")

    def test_path_can_neither_escape_the_tree_nor_use_checkout_metadata(self):
        (self.directory / "outside.md").write_text("# Outside\n", encoding="utf-8")
        self.write(".git/note.md", "# Checkout-only note\n")
        self.write("README.md", "[Outside](../outside.md)\n[Git metadata](.git/note.md)\n")
        self.assert_fails("README.md:1:", "path leaves the distribution", "README.md:2:", "'.git'")

    def test_invalid_line_anchor_fails(self):
        self.write("LICENSE", "# License\n")
        self.write("README.md", "[Too many lines](LICENSE#L1-L2)\n")
        self.assert_fails("README.md:1:", "anchor #L1-L2 does not exist")

    def test_missing_skill_file_fails(self):
        (self.root / "SKILL.md").unlink()
        self.assert_fails("SKILL.md:", "required file is missing")

    def test_wrong_skill_filename_case_fails(self):
        intermediate = self.root / "skill-name.tmp"
        (self.root / "SKILL.md").rename(intermediate)
        intermediate.rename(self.root / "skill.md")
        self.assert_fails("SKILL.md:", "incorrect filename case")

    def test_missing_or_invalid_metadata_fails(self):
        for metadata, message in [
            ("# Title\n", "front matter"),
            (FRONT_MATTER.replace("name: minecraft-modeling-skill\n", ""), "expected name:"),
            (FRONT_MATTER.replace("minecraft-modeling-skill", "example-skill"), "expected name:"),
            (FRONT_MATTER.replace("description: Build and review Minecraft models.\n", ""), "nonempty description"),
            (FRONT_MATTER.replace("Build and review Minecraft models.", " # Missing"), "nonempty description"),
            (FRONT_MATTER.replace("Build and review Minecraft models.", '["Invalid"]'), "nonempty description"),
            (FRONT_MATTER.replace("Build and review Minecraft models.", "false"), "nonempty description"),
            (FRONT_MATTER.replace("Build and review Minecraft models.", "\n  - Invalid"), "nonempty description"),
        ]:
            with self.subTest(metadata=metadata):
                self.write("SKILL.md", metadata)
                self.assert_fails("SKILL.md:", message)

    def test_placeholder_description_and_instruction_fail(self):
        metadata = FRONT_MATTER.replace("Build and review Minecraft models.", '"[TODO: Briefly describe this skill.]"')
        self.write("SKILL.md", metadata + "\n[TODO: Add the task-specific guidance.]\n")
        self.assert_fails("SKILL.md:3: unfinished description placeholder",
                          "SKILL.md:6: unfinished instruction placeholder")

    def test_block_description_is_accepted(self):
        metadata = FRONT_MATTER.replace("Build and review Minecraft models.",
                                        ">-\n  Build and review models\n  and textures for Minecraft.")
        self.write("SKILL.md", metadata)
        self.assert_passes()

    def test_malformed_license_fails(self):
        for line, message in [
            ("license: [", "expected a nonempty license string"),
            ("license See LICENSE", "malformed front matter field"),
        ]:
            with self.subTest(line=line):
                self.write("SKILL.md", FRONT_MATTER.replace("description:", f"{line}\ndescription:"))
                self.assert_fails(f"SKILL.md:3: {message}")

    def test_valid_optional_front_matter_is_accepted(self):
        fields = '# Optional information\nlicense: See LICENSE\nmetadata:\n  authors: ["Example author"]\n'
        self.write("SKILL.md", FRONT_MATTER.replace("description:", fields + "description:"))
        self.assert_passes()
