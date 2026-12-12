import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_public_records.py"
sys.path.insert(0, str(SCRIPT.parent))
from check_public_records import private_reference


TEST_UUID = "-".join(("00000000", "0000", "4000", "8000", "000000000001"))
TEST_URL = "/".join(("https:", "", "chatgpt.com", "c", TEST_UUID))
ZERO = "0" * 40


class PrivateReferenceTest(unittest.TestCase):
    def test_private_identifiers_and_links(self):
        field = "session_" + "id"
        samples = (
            json.dumps({field: TEST_UUID}),
            f"**Codex Session ID:** `{TEST_UUID}`",
            f"スレッドID：{TEST_UUID}",
            f"CopilotConversationId = {'synthetic' + '12345'}",
            "Thread: " + TEST_UUID,
            "ses" + "_" + "01ABCDEF0123456789XYZ",
            "[conversation](" + TEST_URL + ")",
            TEST_URL.replace("/", r"\/"),
            "/".join(("https:", "", "github.com", "copilot", "c", TEST_UUID)),
            "https://" + "github.com/copilot?conversation" + "Id=" + TEST_UUID,
            "/".join(("https:", "", "chatgpt.com", "codex", "tasks", "task_" + "0" * 24)),
            "/".join(("codex:", "", "threads", TEST_UUID)),
            "/".join(("codex:", "", "chats", TEST_UUID)),
        )
        for index, sample in enumerate(samples):
            with self.subTest(index=index):
                self.assertIsNotNone(private_reference(sample))

    def test_public_evidence_and_text_about_fields(self):
        evidence = {
            "model_uuid": TEST_UUID,
            "nodes": [{"uuid": TEST_UUID}],
            "skill_revision": "f" * 40,
            "request_sha256": "1" * 64,
            "run_id": "codex-first-delivery",
            "session_id": None,
            "chat_id": "redacted",
        }
        self.assertIsNone(private_reference(json.dumps(evidence)))
        self.assertIsNone(private_reference("See GitHub Copilot at https://github.com/features/copilot"))
        self.assertIsNone(private_reference("Model UUID: " + TEST_UUID))

    def test_known_identifier_is_caught_under_an_unrelated_label(self):
        identifier = TEST_UUID.replace("00000000", "aabbccdd")
        fingerprint = hashlib.sha256(identifier.encode("ascii")).hexdigest()
        with patch("check_public_records.KNOWN_PRIVATE_IDS", {fingerprint}):
            result = private_reference("Recorded output\nPublic key: " + identifier.upper())
        self.assertEqual(result, ("previously disclosed chat identifier", 2))

    def test_scanner_source_and_synthetic_fixtures_are_safe_to_commit(self):
        self.assertIsNone(private_reference(SCRIPT.read_text(encoding="utf-8")))
        self.assertIsNone(private_reference(Path(__file__).read_text(encoding="utf-8")))


class GitRecordCheckTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.record = self.repo / "runs.json"
        self.env = {**os.environ, "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
                    "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid"}
        self.git("init", "-b", "main", "--quiet")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "commit.gpgsign=false", *args], cwd=self.repo, env=self.env, text=True,
            stderr=subprocess.PIPE,
        ).strip()

    def check(self, *args, cwd=None):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *args], cwd=cwd or self.repo, env=self.env,
            capture_output=True, text=True,
        )
        self.assertNotIn(TEST_UUID, result.stdout + result.stderr)
        self.assertNotIn(TEST_URL, result.stdout + result.stderr)
        return result

    def write_record(self, private=False):
        field = "session_" + "id" if private else "run_id"
        self.record.write_text(json.dumps({field: TEST_UUID if private else "example-run"}), encoding="utf-8")
        self.git("add", "runs.json")

    def commit(self, message="test snapshot"):
        self.git("commit", "--quiet", "-m", message)
        return self.git("rev-parse", "HEAD")

    def test_staged_snapshot_is_read_from_index_even_from_subdirectory(self):
        self.write_record(private=True)
        self.record.write_text("{}", encoding="utf-8")
        subdirectory = self.repo / "models"
        subdirectory.mkdir()
        result = self.check("--staged", cwd=subdirectory)
        self.assertEqual(result.returncode, 1)
        self.assertIn("staged index", result.stderr)
        self.git("add", "runs.json")
        self.assertEqual(self.check("--staged").returncode, 0)

    def test_long_unicode_path_is_checked_from_a_different_directory(self):
        # Enable long paths only in this temporary Git repository.
        self.git("config", "core.longpaths", "true")
        cwd = self.repo / "作業 フォルダー"
        cwd.mkdir()
        relative = Path("記録 一覧", *("long path " + "x" * 60 for _ in range(4)), "公開.json")
        self.assertGreater(len(str(relative)), 260)
        record = self.repo / relative
        record.parent.mkdir(parents=True)
        record.write_text(TEST_URL, encoding="utf-8")
        self.git("add", "--", relative.as_posix())
        record.write_text("{}", encoding="utf-8")
        staged = self.check("--staged", cwd=cwd)
        self.assertEqual(staged.returncode, 1, staged.stderr)
        self.assertIn("staged index", staged.stderr)
        contaminated = self.commit()
        self.git("add", "--", relative.as_posix())
        clean = self.commit()
        self.assertEqual(self.check("--staged", cwd=cwd).returncode, 0)
        self.assertEqual(self.check("--head", clean, cwd=cwd).returncode, 0)
        result = self.check("--base", ZERO, "--head", clean, cwd=cwd)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(contaminated, result.stderr)

    def test_rewind_to_ancestor_still_checks_the_resulting_tree(self):
        self.write_record(private=True)
        old = self.commit()
        self.write_record()
        newer = self.commit()
        result = self.check("--base", newer, "--head", old)
        self.assertEqual(result.returncode, 1)
        self.assertIn(old, result.stderr)

    def test_deleted_record_in_earlier_commit_fails_range_and_all_history(self):
        self.write_record()
        base = self.commit()
        self.write_record(private=True)
        contaminated = self.commit()
        self.git("rm", "--quiet", "runs.json")
        head = self.commit()

        self.assertEqual(self.check("--head", head).returncode, 0)
        for boundary in (base, ZERO):
            with self.subTest(boundary=boundary):
                result = self.check("--base", boundary, "--head", head)
                self.assertEqual(result.returncode, 1)
                self.assertIn(contaminated, result.stderr)

    def test_merge_range_includes_non_first_parent_commits(self):
        self.write_record()
        base = self.commit()
        self.git("checkout", "-b", "topic", "--quiet")
        self.write_record(private=True)
        contaminated = self.commit()
        self.write_record()
        self.commit()
        self.git("checkout", "main", "--quiet")
        self.git("merge", "--no-ff", "--quiet", "-m", "merge", "topic")
        result = self.check("--base", base, "--head", "HEAD")
        self.assertEqual(result.returncode, 1)
        self.assertIn(contaminated, result.stderr)

    def test_nonancestor_base_still_checks_the_new_side(self):
        self.write_record()
        self.commit()
        self.git("branch", "before")
        self.write_record(private=True)
        self.commit()
        self.write_record()
        head = self.commit()
        self.git("checkout", "before", "--quiet")
        self.git("commit", "--allow-empty", "--quiet", "-m", "old side")
        self.assertEqual(self.check("--base", "before", "--head", head).returncode, 1)

    def test_commit_message_and_utf16_record_are_checked(self):
        self.write_record()
        (self.repo / "review.txt").write_text(TEST_URL, encoding="utf-16")
        (self.repo / "binary.asset").write_bytes(b"\0" + TEST_URL.encode("ascii"))
        self.git("add", "review.txt", "binary.asset")
        head = self.commit("Run notes: " + TEST_URL)
        result = self.check("--base", ZERO, "--head", head)
        self.assertEqual(result.returncode, 1)
        self.assertIn("message", result.stderr)
        self.assertEqual(result.stderr.count("value withheld"), 2)

    def test_invalid_boundary_is_an_error(self):
        self.write_record()
        self.commit()
        result = self.check("--base", "missing", "--head", "HEAD")
        self.assertEqual(result.returncode, 2)
        self.assertIn("could not complete", result.stderr)


if __name__ == "__main__":
    unittest.main()
