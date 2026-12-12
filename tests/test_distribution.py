import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "distribution.py"
FRONT_MATTER = b"---\nname: minecraft-modeling-skill\ndescription: Build and review Minecraft models.\n---\n"
EXAMPLE = "assets/examples/Model échantillon.bin"
EXAMPLE_BYTES = b"\0\xff\r\n" * (256 * 1024 + 1)
PRIVATE_MARKER = "withheld-test-value"


class PublishedInventoryTest(unittest.TestCase):
    def test_v020_inventory_reproduces_the_release_commit(self):
        root = SCRIPT.parents[1]
        version = "v0.2.0"
        commit = "a5ed6d1b444dcbb83d786190b23699ef9b6bb1d1"
        published = root / "docs" / "releases" / f"{version}.inventory.json"
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "inventory.json"
            subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "create", "--ref", commit, "--label", version,
                 "--output", str(output)], cwd=root, check=True, capture_output=True,
            )
            # Compare canonical text after any checkout line ending conversion.
            self.assertTrue(output.read_text(encoding="utf-8") == published.read_text(encoding="utf-8"),
                            "Published inventory differs from the v0.2.0 commit")


class DistributionTest(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.repo = self.directory / "checkout"
        self.repo.mkdir()
        self.root = self.directory / "extracted skill"
        self.manifest = self.directory / "inventory.json"
        self.git("init", "--quiet", "-b", "main")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.write("SKILL.md", FRONT_MATTER + b"[Readme](README.md#example)\n")
        self.write("README.md", b"# Example\r\n[License](LICENSE)\r\n")
        self.write("LICENSE", b"License text\n")
        self.write("scripts/check_model.py", b"# Check models\n")
        self.write(".github/workflows/check.yml", b"# Workflow\n")
        self.write(EXAMPLE, EXAMPLE_BYTES)
        self.git("add", "--all")
        self.git("update-index", "--chmod=+x", "scripts/check_model.py")
        self.git("commit", "--quiet", "-m", "Fixture")
        self.git("tag", "-a", "v1.2.3", "-m", "Fixture release")

    def git(self, *arguments, input=None):
        result = subprocess.run(
            ["git", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *arguments],
            cwd=self.repo, check=True, capture_output=True, input=input,
        )
        return result.stdout.strip()

    def write(self, relative, content):
        path = self.repo / relative
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(content)

    def run_script(self, *arguments, cwd=None):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), *arguments],
                                cwd=cwd or self.directory, capture_output=True, text=True)
        self.assertNotIn(PRIVATE_MARKER, result.stdout + result.stderr)
        return result

    def create(self, ref="v1.2.3", *arguments):
        return self.run_script("create", "--ref", ref, "--output", self.manifest, *arguments, cwd=self.repo)

    def verify(self, manifest=None, root=None):
        return self.run_script("verify", "--manifest", manifest or self.manifest, "--root", root or self.root)

    def assert_passes(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)

    def assert_fails(self, result, message):
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(message, result.stderr)

    def prepare_distribution(self, ref="v1.2.3"):
        self.assert_passes(self.create(ref))
        archive = self.directory / "fixture.zip"
        self.git("archive", "--format=zip", "-o", str(archive), ref)
        with ZipFile(archive) as distribution:
            distribution.extractall(self.root)

    def test_inventory_is_reproducible_and_uses_raw_commit_bytes(self):
        self.write("README.md", b"Index-only change\n")
        self.git("add", "README.md")
        self.write("README.md", b"Working-tree-only change\n")
        self.write("untracked.txt", b"Untracked change\n")

        self.prepare_distribution()
        manifest_bytes = self.manifest.read_bytes()
        inventory = json.loads(manifest_bytes)
        source_commit = self.git("rev-parse", "HEAD").decode("ascii")
        self.assertEqual(inventory["label"], "v1.2.3")
        self.assertEqual(inventory["schema_version"], 1)
        self.assertEqual(inventory["source_commit"], source_commit)
        paths = [entry["path"] for entry in inventory["files"]]
        tracked = self.git("ls-tree", "-rz", "--name-only", source_commit).decode("utf-8").rstrip("\0")
        self.assertEqual(paths, sorted(tracked.split("\0")))
        example = next(entry for entry in inventory["files"] if entry["path"] == EXAMPLE)
        self.assertEqual(example["size"], len(EXAMPLE_BYTES))
        self.assertEqual(example["sha256"], hashlib.sha256(EXAMPLE_BYTES).hexdigest())
        self.assertTrue(manifest_bytes.endswith(b"\n"))
        self.assertNotIn(b"\r\n", manifest_bytes)
        self.assert_passes(self.verify())

        self.assert_passes(self.create(source_commit, "--label", "v1.2.3"))
        self.assertEqual(self.manifest.read_bytes(), manifest_bytes)
        self.assert_passes(self.create("HEAD"))
        self.assertEqual(json.loads(self.manifest.read_bytes())["label"], "HEAD")

    def test_lists_missing_extra_and_modified_entries_without_paths(self):
        self.prepare_distribution()
        (self.root / "LICENSE").unlink()
        (self.root / PRIVATE_MARKER).write_text("unexpected", encoding="utf-8")
        (self.root / "empty directory").mkdir()
        (self.root / EXAMPLE).write_bytes(b"\1" + EXAMPLE_BYTES[1:])
        self.assert_fails(self.verify(), "1 missing, 2 extra, 1 modified")

    def test_exact_match_still_requires_working_local_links(self):
        self.write("README.md", f"# Example\n[Missing]({PRIVATE_MARKER}.md)\n".encode())
        self.git("commit", "--quiet", "-am", "Break link")
        self.prepare_distribution("HEAD")
        self.assert_fails(self.verify(), "Skill metadata and local link validation failed")

    def test_empty_license_cannot_be_used_as_release_evidence(self):
        self.write("LICENSE", b"")
        self.git("commit", "--quiet", "-am", "Remove license text")
        self.assert_fails(self.create("HEAD"), "missing required")

    def test_requires_a_separate_inventory_file(self):
        self.prepare_distribution()
        inside = self.manifest.replace(self.root / self.manifest.name)
        self.assert_fails(self.verify(manifest=inside), "outside the distribution root")

    def test_rejects_symlink_and_gitlink_entries_in_source_revision(self):
        oid = self.git("hash-object", "-w", "--stdin", input=b"README.md").decode("ascii")
        commit = self.git("rev-parse", "HEAD").decode("ascii")
        for mode, object_id in [("120000", oid), ("160000", commit)]:
            with self.subTest(mode=mode):
                self.git("update-index", "--add", "--cacheinfo", f"{mode},{object_id},unsupported")
                self.git("commit", "--quiet", "-m", "Unsupported entry")
                self.assert_fails(self.create("HEAD"), "unsupported entry")
                self.assertFalse(self.manifest.exists())

    def test_rejects_symlinks_in_extracted_tree(self):
        self.prepare_distribution()
        file = self.root / "README.md"
        outside = file.rename(self.directory / "copy.md")
        try:
            file.symlink_to(outside)
        except OSError as error:
            if getattr(error, "winerror", None) == 1314:
                self.skipTest("Windows symlink privilege is required")
            raise
        self.assert_fails(self.verify(), "symlink or reparse point")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO creation is unavailable")
    def test_rejects_nonregular_files_in_extracted_tree(self):
        self.prepare_distribution()
        os.mkfifo(self.root / "named pipe")
        self.assert_fails(self.verify(), "unsupported filesystem entry")

    def test_rejects_malformed_and_unsafe_inventories(self):
        self.prepare_distribution()
        original = self.manifest.read_text(encoding="utf-8")
        variants = [
            ('{"schema_version": 1, "schema_version": 1}', "duplicate JSON keys"),
            (original.replace('"schema_version": 1', '"schema_version": true'), "schema version"),
            (original.replace('"size": 13', '"size": -1'), "file size or SHA-256"),
            (original.replace('"label": "v1.2.3"', '"label": ""'), "nonempty, printable string"),
            (original.replace('"LICENSE"', f'"../{PRIVATE_MARKER}"'), "invalid file path"),
            (original.replace('"LICENSE"', '"C:/file"'), "invalid file path"),
            (original.replace('"LICENSE"', '"assets/.GIT/config"'), "invalid file path"),
            (original.replace('"LICENSE"', '"assets/CON.jpg"'), "invalid file path"),
            (original.replace('"LICENSE"', '"README.md"'), "duplicate file paths"),
            (original.replace('"LICENSE"', '"Scripts/other.py"'), "collide on some filesystems"),
            (original.replace('"LICENSE"', '"scripts"'), "file path as a directory"),
            (original.replace('"LICENSE"', '"NOTICE"'), "missing required"),
        ]
        for content, message in variants:
            with self.subTest(message=message):
                self.assertNotEqual(content, original)
                self.manifest.write_text(content, encoding="utf-8")
                self.assert_fails(self.verify(), message)
