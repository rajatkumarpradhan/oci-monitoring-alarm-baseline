"""Tests for the alarm audit CLI."""

import contextlib
import io
import json
import os
import unittest

from alarms.cli import EXIT_FINDINGS, EXIT_OK, EXIT_USAGE, main

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "..", "samples")
GOOD = os.path.join(SAMPLES, "alarms.json")
BROKEN = os.path.join(SAMPLES, "alarms-broken.json")


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class CliTest(unittest.TestCase):
    def test_a_clean_set_exits_zero(self):
        code, output, _ = run([GOOD])
        self.assertEqual(code, EXIT_OK)
        self.assertIn("findings            0", output)

    def test_a_broken_set_exits_one(self):
        code, output, _ = run([BROKEN])
        self.assertEqual(code, EXIT_FINDINGS)
        self.assertIn("MISSING_PENDING_DURATION_ON_CRITICAL", output)

    def test_json_output_reports_counts(self):
        code, output, _ = run([BROKEN, "--format", "json"])
        self.assertEqual(code, EXIT_FINDINGS)
        payload = json.loads(output)
        self.assertEqual(payload["alarms"], 4)
        self.assertEqual(payload["enabled"], 3)
        self.assertEqual(payload["severity"]["high"], 5)
        self.assertTrue(payload["blocking"])

    def test_a_missing_document_exits_with_usage(self):
        code, output, err = run(["/nonexistent/alarms.json"])
        self.assertEqual(code, EXIT_USAGE)
        self.assertEqual(output, "")
        self.assertIn("alarm document not found", err)


if __name__ == "__main__":
    unittest.main()
