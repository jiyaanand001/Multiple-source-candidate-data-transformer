import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from candidate_transformer.normalize import normalize_date, normalize_email, normalize_phone, normalize_skill


class NormalizeTests(unittest.TestCase):
    def test_normalizes_email_phone_skill_and_date(self):
        self.assertEqual(normalize_email(" AARAV.MEHTA@Example.COM "), "aarav.mehta@example.com")
        self.assertEqual(normalize_phone("9876543210"), "+919876543210")
        self.assertEqual(normalize_skill("js"), "JavaScript")
        self.assertEqual(normalize_date("Apr 2022"), "2022-04")
