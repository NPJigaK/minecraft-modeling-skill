import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run_tests import run_suite


class RunTestsTest(unittest.TestCase):
    def setUp(self):
        self.tests = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def write_test(self, filename, content):
        (self.tests / filename).write_text(content, encoding="utf-8")

    def run_tests(self):
        # Discovery adds its directory to sys.path and imports the fixtures.
        output = io.StringIO()
        with patch.object(sys, "path", sys.path.copy()), patch.dict(sys.modules), redirect_stderr(output):
            code = run_suite(self.tests)
        return code, output.getvalue()

    def test_discovers_multiple_modules(self):
        passing_test = (
            "import unittest\n"
            "class Example(unittest.TestCase):\n"
            "    def test_passes(self):\n"
            "        pass\n"
        )
        self.write_test("test_first.py", passing_test)
        self.write_test("test_second.py", passing_test)
        code, output = self.run_tests()
        self.assertEqual(code, 0, output)
        self.assertIn("Ran 2 tests", output)

    def test_empty_suite_fails(self):
        code, output = self.run_tests()
        self.assertEqual(code, 1, output)
        self.assertIn("No Python tests found", output)

    def test_failed_test_fails_the_run(self):
        self.write_test(
            "test_failing.py",
            "import unittest\n"
            "class Example(unittest.TestCase):\n"
            "    def test_fails(self):\n"
            "        self.fail('fixture failure')\n",
        )
        code, output = self.run_tests()
        self.assertEqual(code, 1, output)
        self.assertIn("fixture failure", output)

    def test_import_error_fails_the_run(self):
        self.write_test("test_import_error.py", "raise ImportError('fixture import failure')\n")
        code, output = self.run_tests()
        self.assertEqual(code, 1, output)
        self.assertIn("fixture import failure", output)
