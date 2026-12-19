from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("ctest_proof.py")


class CTestProof(unittest.TestCase):
    def check(self, content):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "report.xml"
            p.write_text(content, encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), str(p), "--test", "config",
                                   "--witness", "CONFIG_VALIDATED"], capture_output=True, text=True)

    def test_matching_stdout(self):
        self.assertEqual(self.check('<testsuite><testcase name="config"><system-out>CONFIG_VALIDATED\n</system-out></testcase></testsuite>').returncode, 0)

    def test_wrong_test_and_partial_match(self):
        data = '<testsuite><testcase name="control"><system-out>CONFIG_VALIDATED</system-out></testcase><testcase name="config"><system-out>Missing CONFIG_VALIDATED</system-out></testcase></testsuite>'
        self.assertEqual(self.check(data).returncode, 1)

    def test_skip_and_failure_not_accepted(self):
        for tag in ("skipped", "failure", "error"):
            with self.subTest(tag=tag):
                self.assertEqual(self.check(f'<testsuite><testcase name="config"><{tag}/><system-out>CONFIG_VALIDATED</system-out></testcase></testsuite>').returncode, 1)

    def test_duplicate_and_missing(self):
        for tests in ('', '<testcase name="config"/>' * 2):
            self.assertEqual(self.check('<testsuite>' + tests + '</testsuite>').returncode, 1)

    def test_bad_xml(self):
        self.assertEqual(self.check('<testsuite>').returncode, 2)


if __name__ == "__main__":
    unittest.main()
