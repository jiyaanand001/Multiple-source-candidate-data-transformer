import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from candidate_transformer.merge import merge_records
from candidate_transformer.models import CandidateRecord


class MergeTests(unittest.TestCase):
    def test_merge_prefers_structured_identity_and_keeps_agreed_values(self):
        records = [
            CandidateRecord(
                source="recruiter.csv",
                source_type="csv",
                fields={"full_name": "Aarav Mehta", "emails": ["aarav@example.com"], "skills": ["Python"]},
            ),
            CandidateRecord(
                source="resume.txt",
                source_type="resume",
                fields={"full_name": "A. Mehta", "emails": ["aarav@example.com"], "skills": ["py", "Docker"]},
            ),
        ]

        profile = merge_records(records)

        self.assertEqual(profile["full_name"], "Aarav Mehta")
        self.assertEqual(profile["emails"], ["aarav@example.com"])
        self.assertEqual([skill["name"] for skill in profile["skills"]], ["Docker", "Python"])
        self.assertGreater(profile["skills"][1]["confidence"], 0.82)
