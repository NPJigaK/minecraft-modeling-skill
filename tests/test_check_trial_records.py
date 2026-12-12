import hashlib
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_trial_records.py"
sys.path.insert(0, str(SCRIPT.parent))
from check_trial_records import (
    FIRST_REVISION,
    GLIDER,
    RIFLE,
    RIFLE_REVISION,
    SKILL_INPUT_PATHS,
    SKILL_PREFIX,
    Check,
    GitError,
    GitFiles,
    fingerprint,
    main,
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


class FixtureFiles:
    def __init__(self, blobs):
        self.blobs = blobs

    def oid(self, revision, path):
        key = (revision, path)
        return key if key in self.blobs else None

    def fingerprint(self, key):
        return fingerprint(io.BytesIO(self.blobs[key]))

    def git(self, *args):
        raise GitError("fixture history unavailable")


class TrialComparisonTest(unittest.TestCase):
    def setUp(self):
        self.log = io.StringIO()
        self.enterContext(redirect_stderr(self.log))
        self.files = FixtureFiles({("HEAD", "model.bbmodel"): b"published model"})
        self.check = Check(self.files, "HEAD")

    def test_corrupt_output_reports_trial_path_and_both_digests(self):
        expected = digest(b"submitted model")
        self.check.sha("handoff", "model.bbmodel", expected)
        self.assertEqual(self.check.errors, 1)
        self.assertIn(f"[handoff] model.bbmodel: expected {expected}, actual {digest(b'published model')}",
                      self.log.getvalue())

    def test_matching_digest_with_wrong_recorded_size_fails(self):
        expected = digest(b"published model")
        self.check.sha("finished", "model.bbmodel", expected, size=16)
        self.assertEqual(self.check.errors, 1)
        self.assertIn(f"expected 16 bytes and {expected}, actual 15 bytes and {expected}", self.log.getvalue())

    def test_missing_public_input_fails_separately_from_unpublished_input(self):
        expected = digest(b"input")
        self.check.sha("production", "request.txt", expected)
        self.check.sha("production", "reference.png", expected, unpublished=True)
        self.assertEqual((self.check.errors, self.check.unpublished), (1, 1))
        self.assertIn(f"ERROR [production] request.txt: expected {expected}, actual missing from Git tree",
                      self.log.getvalue())
        self.assertIn(f"UNPUBLISHED [production] reference.png: expected {expected}, actual no public trial bytes",
                      self.log.getvalue())

    def test_unpublished_input_is_checked_when_present(self):
        self.files.blobs[("HEAD", "reference.png")] = b"different image"
        self.check.sha("production", "reference.png", digest(b"trial image"), unpublished=True)
        self.assertEqual((self.check.errors, self.check.unpublished), (1, 0))

    def test_readme_excerpts_require_original_cutoffs_and_line_endings(self):
        for revision, heading, expected in [
            (FIRST_REVISION, "## Initial release criteria", b"Intro\r\n\r\n"),
            (RIFLE_REVISION, "## Choosing an AI model", b"Intro\n"),
        ]:
            with self.subTest(revision=revision):
                path = "README.md"
                self.files.blobs[(revision, path)] = b"placeholder"
                blob = f"Intro\n\n{heading}\nOther content".encode()
                with patch.object(self.files, "git", return_value=blob):
                    self.check.sha("historical", path, digest(expected), revision=revision)
                    self.check.sha("historical", path, digest(blob), revision=revision)
                with patch.object(self.files, "git", return_value=b"Intro\n"):
                    self.check.sha("historical", path, digest(expected), revision=revision)
        self.assertEqual((self.check.matched, self.check.excerpts, self.check.errors), (2, 2, 4))
        self.assertIn("Missing README cutoff", self.log.getvalue())

    def test_missing_history_fails_without_becoming_unpublished(self):
        revision = "a" * 40
        manifest = {path: digest(b"input") for path in SKILL_INPUT_PATHS}
        self.check.skill("historical", revision, manifest)
        self.assertEqual((self.check.errors, self.check.excerpts, self.check.unpublished), (1, 0, 0))
        self.assertIn(f"[historical] Skill revision: expected {revision}, actual required Git history unavailable",
                      self.log.getvalue())

    def test_removed_output_entry_fails_even_if_count_is_unchanged(self):
        self.check.keys("handoff", "runs.json", {"other.png": digest(b"texture")}, {"texture.png"})
        self.assertEqual(self.check.errors, 1)
        self.assertIn("ERROR [handoff] runs.json/texture.png: expected recorded entry, actual missing",
                      self.log.getvalue())


class PublicCheckoutTest(unittest.TestCase):
    def run_with_changed_record(self, changed_path, edit):
        original = Check.record

        def change_record(check, trial, path):
            record = original(check, trial, path)
            if path == changed_path:
                edit(record)
            return record

        log = io.StringIO()
        with patch.object(Check, "record", change_record), redirect_stderr(log), redirect_stdout(io.StringIO()):
            status = main()
        return status, log.getvalue()

    def test_complete_checkout_reconstructs_all_readme_excerpts(self):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT)], cwd=ROOT, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("207 matching checks including 6 README excerpts, 4 unpublished inputs, 0 errors",
                      result.stdout)
        self.assertEqual(result.stderr.count("UNPUBLISHED"), 4)

    def test_missing_output_makes_main_fail(self):
        path = f"{GLIDER}/codex-edits-copilot/grassland_glider_preview.png"
        original = GitFiles.oid

        def without_handoff_preview(files, revision, filename):
            if filename != path:
                return original(files, revision, filename)
            return None

        log = io.StringIO()
        with patch.object(GitFiles, "oid", without_handoff_preview), redirect_stderr(log), redirect_stdout(io.StringIO()):
            self.assertEqual(main(), 1)
        self.assertIn(f"ERROR [Glider codex-edits-copilot] {path}: expected ", log.getvalue())
        self.assertIn(", actual missing from Git tree", log.getvalue())

    def test_corrupt_and_missing_handoff_receipts_make_main_fail(self):
        runs_path = f"{GLIDER}/runs.json"
        wrong_checksum = digest(b"different received model")

        def change_received_files(record):
            runs = {row["case"]: row for row in record["runs"]}
            runs["codex-edits-copilot"]["received_files"]["grassland_glider.bbmodel"] = wrong_checksum
            del runs["copilot-edits-codex"]["received_files"]["meadow_glider_preview.png"]

        status, errors = self.run_with_changed_record(runs_path, change_received_files)
        self.assertEqual(status, 1)
        received_model = f"{GLIDER}/copilot/grassland_glider.bbmodel"
        self.assertIn(f"ERROR [Glider codex-edits-copilot received] {received_model}: expected {wrong_checksum}, actual ",
                      errors)
        missing_receipt = f"{runs_path}/received_files/meadow_glider_preview.png"
        self.assertIn(f"ERROR [Glider copilot-edits-codex] {missing_receipt}: expected recorded entry, actual missing",
                      errors)

    def test_substituting_a_valid_historical_blob_for_a_skill_input_fails(self):
        files = GitFiles(ROOT)
        other_path = f"{GLIDER}/.gitattributes"
        _, other_checksum = files.fingerprint(files.oid(RIFLE_REVISION, other_path))

        def replace_skill_file(record):
            del record["input_files"][f"{SKILL_PREFIX}SKILL.md"]
            record["input_files"][f"{SKILL_PREFIX}{other_path}"] = other_checksum

        status, errors = self.run_with_changed_record(f"{RIFLE}/run-record.json", replace_skill_file)
        self.assertEqual(status, 1)
        self.assertIn("ERROR [Rifle first drafts] Skill inputs/SKILL.md: expected recorded entry, actual missing", errors)

    def test_changing_the_unpublished_cli_digest_fails(self):
        path = f"{RIFLE}/run-record.json"

        def replace_cli_digest(record):
            record["cli_sha256"] = "0" * 64

        status, errors = self.run_with_changed_record(path, replace_cli_digest)
        self.assertEqual(status, 1)
        self.assertIn(f"ERROR [Rifle first drafts] {path}/cli_sha256: expected ", errors)
        self.assertIn(", actual " + "0" * 64, errors)

    def test_changing_a_rifle_model_readback_digest_fails(self):
        def replace_model_digest(record):
            record["readback"]["finished"]["model_sha256"] = "0" * 64

        status, errors = self.run_with_changed_record(f"{RIFLE}/verification.json", replace_model_digest)
        self.assertEqual(status, 1)
        self.assertIn(f"ERROR [Rifle finished Blockbench readback] {RIFLE}/finished/beam_rifle.bbmodel: expected "
                      + "0" * 64 + ", actual ", errors)

    def test_shallow_checkout_exits_before_comparing_files(self):
        log = io.StringIO()
        with patch.object(GitFiles, "git", return_value=b"true\n") as git, redirect_stderr(log):
            self.assertEqual(main(), 2)
        git.assert_called_once_with("rev-parse", "--is-shallow-repository")
        self.assertIn("Git history unavailable in a shallow checkout", log.getvalue())
