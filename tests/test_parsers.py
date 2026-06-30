import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from candidate_transformer.parsers.json_parser import parse_ats_json


class ParserTests(unittest.TestCase):
    def test_malformed_json_returns_no_records(self):
        bad_file = Path(__file__).resolve().parents[1] / "outputs" / "bad_test.json"
        bad_file.write_text("{not json", encoding="utf-8")
        try:
            self.assertEqual(parse_ats_json(bad_file), [])
        finally:
            bad_file.unlink(missing_ok=True)
