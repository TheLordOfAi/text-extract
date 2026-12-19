import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

from text_extract import extract, read_records


class ExtractTests(unittest.TestCase):
    def test_csv_quotes_and_unicode(self):
        rows = read_records(io.StringIO('title,description\nCaffè,"a,b"\n'), "csv")
        self.assertEqual(list(extract(rows, ["title", "description"], " | ")), ["Caffè | a,b"])

    def test_json(self):
        rows = read_records(io.StringIO('[{"text": "first"}, {"text": "second"}]'), "json")
        self.assertEqual(list(extract(rows, ["text"])), ["first", "second"])

    def test_jsonl_blank_lines(self):
        rows = read_records(io.StringIO('{"text":"a"}\n\n{"text":"b"}\n'), "jsonl")
        self.assertEqual(list(extract(rows, ["text"])), ["a", "b"])

    def test_clean_and_unique(self):
        rows = [{"text": "  a\n b "}, {"text": "a b"}, {"text": "   "}]
        self.assertEqual(list(extract(rows, ["text"], clean=True, unique=True)), ["a b"])

    def test_null_and_nonstring(self):
        rows = [{"title": None, "count": 0, "active": False}]
        self.assertEqual(list(extract(rows, ["title", "count", "active"])), ["0 false"])

    def test_missing_field(self):
        with self.assertRaisesRegex(ValueError, "missing fields text"):
            list(extract([{}], ["text"]))

    def test_invalid_jsonl(self):
        with self.assertRaisesRegex(ValueError, "JSONL line 2"):
            list(read_records(io.StringIO('{"text":"a"}\ninvalid\n'), "jsonl"))

    def test_invalid_json_shape(self):
        with self.assertRaises(ValueError):
            list(read_records(io.StringIO('{"text":"a"}'), "json"))

    def test_duplicate_csv_columns(self):
        with self.assertRaises(ValueError):
            list(read_records(io.StringIO("text,text\na,b\n"), "csv"))

    def test_invalid_csv_record(self):
        with self.assertRaises(ValueError):
            list(read_records(io.StringIO("a,b\n1,2,3\n"), "csv"))

    def test_cli_stdin(self):
        script = Path(__file__).resolve().parents[1] / "text_extract.py"
        result = subprocess.run(
            [sys.executable, str(script), "-", "--format", "jsonl", "-f", "text", "--jsonl-output"],
            input='{"text":"hello\\nworld"}\n', text=True, capture_output=True, check=True
        )
        self.assertEqual(json.loads(result.stdout), "hello\nworld")


if __name__ == "__main__":
    unittest.main()
