"""Offline tests for the handoff's structural validation contract."""
import copy
import json
import unittest
from pathlib import Path

from validate_handoff import validate


class HandoffTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).parent / "examples" / "handoff.json"
        self.example = json.loads(path.read_text(encoding="utf-8"))

    def test_valid(self):
        self.assertEqual(validate(self.example), [])

    def test_non_object(self):
        self.assertTrue(validate([]))

    def test_empty_task(self):
        self.example["task"] = "  "
        self.assertTrue(validate(self.example))

    def test_missing_evidence(self):
        self.example["claims"][0]["evidence"] = []
        self.assertTrue(validate(self.example))

    def test_non_text_evidence(self):
        self.example["claims"][0]["evidence"] = [False]
        self.assertTrue(validate(self.example))

    def test_missing_limitations(self):
        self.example["limitations"] = []
        self.assertTrue(validate(self.example))

    def test_same_reviewer(self):
        self.example["review"]["reviewer"] = " Research-Specialist "
        self.assertTrue(validate(self.example))

    def test_pending_draft(self):
        self.example["status"] = "draft"
        self.example["review"] = {"decision": "pending"}
        self.assertEqual(validate(self.example), [])

    def test_inconsistent_status(self):
        self.example["status"] = "blocked"
        self.assertTrue(validate(self.example))

    def test_no_mutation(self):
        before = copy.deepcopy(self.example)
        validate(self.example)
        self.assertEqual(self.example, before)


if __name__ == "__main__":
    unittest.main()
