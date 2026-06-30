import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from candidate_transformer.projection import project_profile


class ProjectionTests(unittest.TestCase):
    def test_project_profile_can_rename_and_flatten_fields(self):
        profile = {
            "full_name": "Aarav Mehta",
            "emails": ["aarav@example.com"],
            "skills": [{"name": "Python"}, {"name": "Docker"}],
            "overall_confidence": 0.91,
            "provenance": [],
        }
        config = {
            "fields": [
                {"path": "name", "from": "full_name", "type": "string"},
                {"path": "primary_email", "from": "emails[0]", "type": "string"},
                {"path": "skills", "from": "skills[].name", "type": "string[]"},
            ],
            "include_confidence": True,
            "include_provenance": False,
            "on_missing": "null",
        }

        projected = project_profile(profile, config)

        self.assertEqual(
            projected,
            {
                "name": "Aarav Mehta",
                "primary_email": "aarav@example.com",
                "skills": ["Python", "Docker"],
                "overall_confidence": 0.91,
            },
        )
