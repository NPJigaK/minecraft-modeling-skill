import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_tests.py"


class RunTestsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.root / "scripts").mkdir()
        (self.root / "tests").mkdir()
        shutil.copyfile(SCRIPT, self.root / "scripts" / SCRIPT.name)

    def write_test(self, filename, content):
        (self.root / "tests" / filename).write_text(content, encoding="utf-8")

    def run_tests(self):
        return subprocess.run(
            [sys.executable, "-B", "scripts/run_tests.py"],
            cwd=self.root, capture_output=True, text=True, check=False,
        )

    def test_discovers_multiple_modules(self):
        passing_test = (
            "import unittest\n"
            "class Example(unittest.TestCase):\n"
            "    def test_passes(self):\n"
            "        pass\n"
        )
        self.write_test("test_first.py", passing_test)
        self.write_test("test_second.py", passing_test)
        result = self.run_tests()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ran 2 tests", result.stderr)

    def test_empty_suite_fails(self):
        result = self.run_tests()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("No Python tests found", result.stderr)

    def test_failed_test_fails_the_run(self):
        self.write_test(
            "test_failing.py",
            "import unittest\n"
            "class Example(unittest.TestCase):\n"
            "    def test_fails(self):\n"
            "        self.fail('fixture failure')\n",
        )
        result = self.run_tests()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("fixture failure", result.stderr)

    def test_import_error_fails_the_run(self):
        self.write_test("test_import_error.py", "raise ImportError('fixture import failure')\n")
        result = self.run_tests()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("fixture import failure", result.stderr)
