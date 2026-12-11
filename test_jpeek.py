"""Unit tests for jpeek CLI."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

JPEEK = Path(__file__).resolve().parent / "jpeek.py"


class JPeekTests(unittest.TestCase):
    def test_line_count_under_100(self) -> None:
        lines = JPEEK.read_text(encoding="utf-8").splitlines()
        self.assertLess(len(lines), 100)

    def test_ndjson_filter_and_csv_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "logs.ndjson"
            records = [
                {"id": 1, "status": 200, "user": {"name": "alice"}},
                {"id": 2, "status": 500, "user": {"name": "bob"}},
                {"id": 3, "status": 500, "user": {"name": "carol"}},
            ]
            src.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(JPEEK), str(src), "-w", "status=500", "-s", "id,user.name", "-o", "csv"],
                capture_output=True,
                text=True,
                check=True,
            )
            lines = [line.strip() for line in proc.stdout.strip().splitlines() if line.strip()]
            self.assertEqual(lines[0], "id,user.name")
            self.assertEqual(lines[1], "2,bob")
            self.assertEqual(lines[2], "3,carol")

    def test_json_array_and_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "items.json"
            src.write_text(json.dumps([{"k": 1}, {"k": 2}, {"k": 3}]), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(JPEEK), str(src), "-n", "2", "-o", "json"],
                capture_output=True,
                text=True,
                check=True,
            )
            out = json.loads(proc.stdout)
            self.assertEqual(len(out), 2)


if __name__ == "__main__":
    unittest.main()
