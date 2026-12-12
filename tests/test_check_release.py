import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_release.py"
TAG = "v1.2.3"
PRIVATE_ID = "session" + "_" + "0123456789abcdef"
PRIVATE_REF = "/".join(("chatgpt.com", "c", PRIVATE_ID))
PRIVATE_URL = "https://" + PRIVATE_REF


class ReleaseCheckTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.release = self.repo / "release.json"
        self.git("init", "--quiet")
        self.commit = self.commit_snapshot()
        self.write_release()

    def git(self, *args, input=None):
        return subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "commit.gpgsign=false", "-c", "tag.gpgSign=false", *args],
            cwd=self.repo, input=input, capture_output=True, check=True,
        ).stdout.decode("ascii").strip()

    def commit_snapshot(self):
        self.git("commit", "--allow-empty", "--quiet", "-m", "test snapshot")
        return self.git("rev-parse", "HEAD")

    def write_release(self, **overrides):
        record = {"tag_name": TAG, "name": "モデル release", "body": "Model and texture updates.", "assets": []}
        record.update(overrides)
        self.release.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")

    def run_check(self, *arguments):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *arguments], cwd=self.repo,
            capture_output=True, text=True, encoding="utf-8",
        )
        for value in (PRIVATE_ID, PRIVATE_REF, PRIVATE_URL):
            self.assertNotIn(value, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result

    def check(self, *, tag=TAG, commit=None):
        return self.run_check("--tag", tag, "--commit", commit or self.commit, "--release-json", str(self.release))

    def test_accepts_lightweight_and_clean_annotated_tags(self):
        self.git("tag", TAG)
        self.write_release(body="", draft=True, assets=[{"name": "skill.zip", "size": 123}])
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("passed", result.stdout)

        self.git("tag", "-f", "-a", "-m", "", TAG)
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_checks_title_notes_and_all_attachment_names(self):
        self.git("tag", TAG)
        self.write_release(name=PRIVATE_ID, body=f"Updates\n{PRIVATE_URL}",
                           assets=[{"name": "skill.zip"}, {"name": f"{PRIVATE_ID}.zip"}])
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("release title, line 1", result.stderr)
        self.assertIn("release notes, line 2", result.stderr)
        self.assertIn("release attachment 2 name, line 1", result.stderr)
        self.assertEqual(result.stderr.count("value withheld"), 3)

    def test_checks_local_and_release_tag_names(self):
        self.git("tag", PRIVATE_REF)
        self.write_release(tag_name=PRIVATE_REF)
        result = self.check(tag=PRIVATE_REF)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("local tag name", result.stderr)
        self.assertIn("release tag name", result.stderr)
        self.assertEqual(result.stderr.count("value withheld"), 2)

    def test_subdirectory_does_not_hide_a_reference_in_tag_or_asset_names(self):
        tag = "/".join(("release", "chatgpt.com", "c", "synthetic-record"))
        self.git("tag", "-a", "-m", "Release", tag)
        self.write_release(tag_name=tag, assets=[{"name": tag + ".zip"}])
        result = self.check(tag=tag)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stderr.count("value withheld"), 4)
        self.assertNotIn("synthetic-record", result.stdout + result.stderr)

    def test_checks_all_annotations_including_a_nested_tag_without_a_ref(self):
        self.git("-c", f"user.name={PRIVATE_ID}", "tag", "-a", "-m", PRIVATE_URL, PRIVATE_REF)
        self.git("tag", "-a", "-m", f"Outer annotation\n{PRIVATE_ID}", TAG, f"refs/tags/{PRIVATE_REF}")
        self.git("tag", "-d", PRIVATE_REF)
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("annotated tag 1 message, line 2", result.stderr)
        self.assertIn("annotated tag 2 message, line 1", result.stderr)
        self.assertIn("annotated tag 2 name, line 1", result.stderr)
        self.assertIn("annotated tag 2 tagger, line 1", result.stderr)
        self.assertEqual(result.stderr.count("value withheld"), 4)

    def test_exact_tag_ref_required_even_when_branch_matches(self):
        self.git("branch", TAG)
        result = self.check()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("could not complete", result.stderr)

        self.git("tag", TAG)
        self.git("branch", "-f", TAG, self.commit_snapshot())
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_requires_case_sensitive_tag_name(self):
        self.git("tag", TAG)
        self.write_release(tag_name=TAG.upper())
        result = self.check(tag=TAG.upper())
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("exact local tag is unavailable", result.stderr)

    def test_rejects_different_or_abbreviated_commit(self):
        self.git("tag", TAG)
        different_commit = self.commit_snapshot()
        mismatch = self.check(commit=different_commit)
        self.assertEqual(mismatch.returncode, 2, mismatch.stderr)
        self.assertIn("expected commit", mismatch.stderr)
        abbreviated = self.check(commit=self.commit[:12])
        self.assertEqual(abbreviated.returncode, 2, abbreviated.stderr)
        self.assertIn("full Git object ID", abbreviated.stderr)

    def test_rejects_incorrect_tag_target_type(self):
        data = f"object {self.commit}\ntype tag\ntag {TAG}\n\nAnnotation\n".encode()
        broken = self.git("hash-object", "-w", "-t", "tag", "--literally", "--stdin", input=data)
        self.git("update-ref", f"refs/tags/{TAG}", broken)
        result = self.check()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("wrong target type", result.stderr)

    def test_rejects_invalid_encoding_in_an_annotation(self):
        data = f"object {self.commit}\ntype commit\ntag {TAG}\n\n".encode() + b"\xff"
        broken = self.git("hash-object", "-w", "-t", "tag", "--literally", "--stdin", input=data)
        self.git("update-ref", f"refs/tags/{TAG}", broken)
        result = self.check()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("valid UTF-8", result.stderr)

    def test_does_not_silently_skip_oversized_metadata(self):
        self.git("tag", TAG)
        with self.release.open("r+b") as record:
            record.truncate(8 * 1024 * 1024 + 1)
        result = self.check()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("exceeds the text limit", result.stderr)

    def test_rejects_absent_or_malformed_metadata_and_withholds_values(self):
        self.git("tag", TAG)
        self.release = self.repo / f"{PRIVATE_ID}.json"
        result = self.check()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Could not read", result.stderr)

        bad_metadata = (
            b"\xff", b"[]", b"{}", b"{" + PRIVATE_URL.encode(),
            b'{"tag_name":"v1.2.3","tag_name":"v1.2.3","name":"Model","body":"","assets":[]}',
            b'{"tag_name":"v1.2.3","name":"Model","body":"\\ud800","assets":[]}',
        )
        for index, data in enumerate(bad_metadata):
            with self.subTest(index=index):
                self.release.write_bytes(data)
                result = self.check()
                self.assertEqual(result.returncode, 2, result.stderr)

        for key, value in (("name", None), ("body", None), ("assets", None), ("assets", [{}]),
                           ("tag_name", PRIVATE_REF)):
            with self.subTest(key=key):
                self.write_release(**{key: value})
                result = self.check()
                self.assertEqual(result.returncode, 2, result.stderr)

    def test_withholds_invalid_command_line_arguments(self):
        result = self.run_check(f"--{PRIVATE_ID}")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Invalid command line", result.stderr)


if __name__ == "__main__":
    unittest.main()
