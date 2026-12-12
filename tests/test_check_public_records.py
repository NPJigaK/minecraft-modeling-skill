import hashlib
import io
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
from check_public_records import (
    CHUNK_BYTES, MAX_TEXT_BYTES, SAMPLE_BYTES, CheckError, git_environment, git_objects, git_output,
    private_reference, process_environment, read_text,
)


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


class GitObjectReaderTest(unittest.TestCase):
    oid = b"a" * 40

    def record(self, payload, size=None):
        length = len(payload) if size is None else size
        return self.oid + b" blob " + str(length).encode("ascii") + b"\n" + payload + b"\n"

    def test_reader_preserves_matches_across_chunk_boundaries(self):
        boundary = SAMPLE_BYTES + 3 * CHUNK_BYTES
        for encoding in ("utf-8", "utf-16-le", "utf-16-be"):
            with self.subTest(encoding=encoding):
                bom = "" if encoding == "utf-8" else "\ufeff"
                width = len("x".encode(encoding))
                prefix = bom + "x" * (boundary // width - 8 - len(bom)) + "\n"
                raw = (prefix + TEST_URL + " 確認").encode(encoding)
                self.assertLess(len(prefix.encode(encoding)), boundary)
                self.assertGreater(len(raw), boundary)
                response = io.BytesIO(self.record(raw))
                text = read_text((io.BytesIO(), response), self.oid)
                self.assertTrue(text.endswith(" 確認"))
                self.assertEqual(private_reference(text), ("direct chat URL", 2))

    def test_oversized_text_stops_after_the_probe(self):
        for start in (b"x", b"\xff\xfe"):
            with self.subTest(start=start):
                response = io.BytesIO(self.record(start.ljust(SAMPLE_BYTES, b"x"), MAX_TEXT_BYTES + 1))
                with self.assertRaisesRegex(CheckError, "exceeds"):
                    read_text((io.BytesIO(), response), self.oid)
                self.assertEqual(response.read(), b"\n")

    def test_binary_over_limit_is_drained_in_bounded_chunks(self):
        class BoundedReader(io.BytesIO):
            def read(self, size=-1):
                if not 0 <= size <= CHUNK_BYTES:
                    raise AssertionError("Unbounded read")
                return super().read(size)

        binary = self.record(b"\0" * (MAX_TEXT_BYTES + 1))
        streams = io.BytesIO(), BoundedReader(binary + self.record(b"Next"))
        self.assertIsNone(read_text(streams, self.oid))
        self.assertEqual(read_text(streams, self.oid), "Next")

    def test_truncated_text_binary_and_missing_separator_are_incomplete(self):
        for data in (self.record(b"x", 10), self.record(b"x" * SAMPLE_BYTES, SAMPLE_BYTES + 2),
                     self.record(b"\0" * SAMPLE_BYTES, SAMPLE_BYTES + 2), self.record(b"ok")[:-1],
                     self.oid + b" blob invalid\n"):
            with self.subTest(length=len(data)), self.assertRaises(CheckError):
                read_text((io.BytesIO(), io.BytesIO(data)), self.oid)


class GitEnvironmentTest(unittest.TestCase):
    def test_both_git_readers_receive_only_required_environment(self):
        preserved = {
            "PATH": "git-bin",
            "HOME": "user-config",
            "LANG": "C.UTF-8",
            "TMPDIR": "temporary-files",
            "GIT_DIR": "linked-repository",
            "GIT_COMMON_DIR": "shared-repository",
            "GIT_WORK_TREE": "workspace",
            "GIT_INDEX_FILE": "alternate-index",
            "GIT_OBJECT_DIRECTORY": "extra-objects",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": "shared-objects",
            "GIT_SHALLOW_FILE": "shallow-boundary",
            "GIT_CONFIG_GLOBAL": "user-settings",
        }
        if os.name == "nt":
            preserved["SYSTEMROOT"] = "windows-root"
        fixed = {"GIT_NO_LAZY_FETCH": "1", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_OPTIONAL_LOCKS": "0"}
        ambient = {
            **preserved,
            "CHECKER_TEST_SECRET": "unrelated",
            "GIT_ASKPASS": "credential-helper",
            "GIT_TRACE": "1",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.hooksPath",
            "GIT_CONFIG_VALUE_0": "other-hooks",
            "GIT_CONFIG_PARAMETERS": "injected-config",
            **{name: "opposite" for name in fixed},
        }
        with patch("check_public_records.os.environ", ambient):
            environment = git_environment()
        with (
            patch("check_public_records.GIT_ENV", environment),
            patch("check_public_records.subprocess.run") as run,
            patch("check_public_records.subprocess.Popen") as popen,
        ):
            run.return_value.returncode = 0
            popen.return_value.__enter__.return_value.returncode = 0
            git_output("rev-parse", "HEAD")
            with git_objects():
                pass
        for launch in (run, popen):
            self.assertEqual(launch.call_args.kwargs["env"], preserved | fixed)


class GitRecordCheckTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.record = self.repo / "runs.json"
        self.env = {
            **process_environment(),
            "GIT_CONFIG_GLOBAL": str(self.repo / "empty.gitconfig"),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
        }
        self.git("init", "-b", "main", "--quiet")

    def git(self, *args, cwd=None, env=None):
        return subprocess.check_output(
            ["git", "-c", "commit.gpgsign=false", *args], cwd=cwd or self.repo,
            env=self.env | (env or {}), text=True, stderr=subprocess.PIPE,
        ).strip()

    def check(self, *args, cwd=None, env=None):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *args], cwd=cwd or self.repo,
            env=self.env | (env or {}), capture_output=True, text=True,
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

    def test_chat_path_nested_under_a_directory_is_withheld(self):
        path = self.repo / "records" / TEST_URL.removeprefix("https://")
        path.parent.mkdir(parents=True)
        path.write_text("example", encoding="utf-8")
        self.git("add", "records")
        result = self.check("--staged")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("direct chat URL", result.stderr)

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

    def test_separate_index_and_object_directories(self):
        self.write_record()
        self.commit()
        git_dir = self.repo / ".git"
        objects = git_dir / "separate objects"
        objects.mkdir()
        alternate = {
            "GIT_INDEX_FILE": str(git_dir / "separate index"),
            "GIT_OBJECT_DIRECTORY": str(objects),
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(git_dir / "objects"),
        }
        self.git("read-tree", "HEAD", env=alternate)
        self.record.write_text(TEST_URL, encoding="utf-8")
        self.git("add", "runs.json", env=alternate)

        self.assertEqual(self.check("--staged").returncode, 0)
        committed = self.check("--head", "HEAD", env=alternate)
        self.assertEqual(committed.returncode, 0, committed.stderr)
        staged = self.check("--staged", env=alternate)
        self.assertEqual(staged.returncode, 1, staged.stderr)
        self.assertIn("staged index", staged.stderr)

    def test_linked_worktree_metadata_selects_its_index(self):
        self.write_record()
        head = self.commit()
        fixture = Path(self.enterContext(tempfile.TemporaryDirectory()))
        linked = fixture / "linked tree"
        linked.mkdir()
        common = self.repo / ".git"
        git_dir = common / "worktrees" / "linked"
        git_dir.mkdir(parents=True)
        marker = linked / ".git"
        marker.write_text(f"gitdir: {git_dir.as_posix()}\n", encoding="utf-8")
        (git_dir / "gitdir").write_text(f"{marker.as_posix()}\n", encoding="utf-8")
        (git_dir / "commondir").write_text("../..\n", encoding="utf-8")
        (git_dir / "HEAD").write_text(f"{head}\n", encoding="utf-8")
        self.git("read-tree", "HEAD", cwd=linked)
        (linked / "runs.json").write_text(TEST_URL, encoding="utf-8")
        self.git("add", "runs.json", cwd=linked)

        self.assertEqual(self.check("--staged").returncode, 0)
        detected = self.check("--staged", cwd=linked)
        self.assertEqual(detected.returncode, 1, detected.stderr)
        explicit = {
            "GIT_DIR": str(git_dir), "GIT_COMMON_DIR": str(common), "GIT_WORK_TREE": str(linked),
        }
        (git_dir / "commondir").unlink()
        detected = self.check("--staged", cwd=fixture, env=explicit)
        self.assertEqual(detected.returncode, 1, detected.stderr)
        self.assertIn("staged index", detected.stderr)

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

    def test_shallow_clone_allows_snapshots_but_rejects_history(self):
        self.write_record()
        self.commit()
        self.git("commit", "--allow-empty", "--quiet", "-m", "tip")
        shallow = Path(self.enterContext(tempfile.TemporaryDirectory())) / "shallow"
        self.git("clone", "--quiet", "--depth=1", self.repo.as_uri(), str(shallow))
        for args in (("--staged",), ("--head", "HEAD")):
            self.assertEqual(self.check(*args, cwd=shallow).returncode, 0)
        history = self.check("--base", ZERO, "--head", "HEAD", cwd=shallow)
        self.assertEqual(history.returncode, 2)
        self.assertIn("complete Git clone", history.stderr)

    def test_local_push_checks_each_new_ref_and_skips_deletions(self):
        remote = Path(self.enterContext(tempfile.TemporaryDirectory())) / "remote.git"
        self.git("init", "--quiet", "--bare", str(remote))
        hooks = (SCRIPT.parents[1] / ".githooks").as_posix()

        def push(*refs):
            self.git("-c", f"core.hooksPath={hooks}", "push", str(remote), *refs)

        self.write_record()
        self.commit()
        self.git("branch", "clean")
        self.git("tag", "--no-sign", "-a", "good", "-m", "clean tag")
        push("refs/tags/good")
        self.assertIn("refs/tags/good", self.git("ls-remote", str(remote)))
        push(":refs/tags/good")
        self.assertEqual(self.git("ls-remote", str(remote)), "")

        self.write_record(private=True)
        contaminated = self.commit()
        self.write_record()
        self.commit()
        self.git("tag", "--no-sign", "-a", "bad", "-m", "clean annotation")
        with self.assertRaises(subprocess.CalledProcessError) as caught:
            push("refs/heads/clean", "refs/tags/bad")
        self.assertIn(contaminated, caught.exception.stderr)
        self.assertNotIn(TEST_UUID, caught.exception.stderr)
        self.assertEqual(self.git("ls-remote", str(remote)), "")

    def test_binary_summary_counts_objects_and_withholds_names(self):
        for name, sample in (
            ("one.png", b"\x89PNG\r\n\x1a\n\0"),
            ("two.png", b"\x89PNG\r\n\x1a\n\0"),
            ("archive.zip", b"PK\x03\x04\0"),
            ("other", b"\0opaque"),
        ):
            (self.repo / name).write_bytes(sample)
        self.git("add", ".")
        result = self.check("--staged")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 unique blobs (PNG=1, ZIP=1, other=1)", result.stdout)
        self.assertNotIn("one.png", result.stdout)

    def test_oversized_index_entry_is_incomplete_even_with_an_earlier_match(self):
        self.write_record(private=True)
        (self.repo / "z.txt").write_bytes(b"x" * (MAX_TEXT_BYTES + 1))
        self.git("add", "z.txt")
        result = self.check("--staged")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("value withheld", result.stderr)
        self.assertIn("exceeds", result.stderr)
        self.assertNotIn("passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
