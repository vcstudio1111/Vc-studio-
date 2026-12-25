import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from reel_brief_kit.cli import main

BRIEF = {
    "creator_name": "Suruj",
    "service": "personalized AI videos",
    "audience": "creators",
    "hook": "Watch this.",
    "magic_moment": "a bike appears with a finger snap",
    "cta": "Message me.",
}


class CliTests(unittest.TestCase):
    def run_cli(self, argv):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(argv)
        return code, stdout.getvalue(), stderr.getvalue()

    def write_brief(self, directory, payload):
        path = Path(directory) / "brief.json"
        path.write_text(
            payload if isinstance(payload, str) else json.dumps(payload),
            encoding="utf-8",
        )
        return str(path)

    def test_markdown_output_to_stdout(self):
        with tempfile.TemporaryDirectory() as directory:
            code, stdout, _ = self.run_cli([self.write_brief(directory, BRIEF)])
        self.assertEqual(code, 0)
        self.assertIn("# Reel brief: personalized AI videos", stdout)

    def test_json_output_to_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "plan.json"
            code, stdout, _ = self.run_cli(
                [self.write_brief(directory, BRIEF), "--format", "json",
                 "--output", str(output)]
            )
            plan = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(code, 0)
        self.assertEqual(stdout, "")
        self.assertEqual(plan["duration_seconds"], 36)
        self.assertEqual(len(plan["scenes"]), 4)

    def test_missing_file_exits_with_error(self):
        code, _, stderr = self.run_cli(["does-not-exist.json"])
        self.assertEqual(code, 2)
        self.assertIn("not found", stderr)

    def test_invalid_json_exits_with_error(self):
        with tempfile.TemporaryDirectory() as directory:
            code, _, stderr = self.run_cli([self.write_brief(directory, "{nope")])
        self.assertEqual(code, 2)
        self.assertIn("not valid JSON", stderr)

    def test_invalid_brief_exits_with_error(self):
        with tempfile.TemporaryDirectory() as directory:
            code, _, stderr = self.run_cli(
                [self.write_brief(directory, {"creator_name": "Suruj"})]
            )
        self.assertEqual(code, 2)
        self.assertIn("is required", stderr)


if __name__ == "__main__":
    unittest.main()
