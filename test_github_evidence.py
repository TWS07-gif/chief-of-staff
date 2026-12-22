"""Offline checks for the public GitHub PR evidence integration."""
import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from github_evidence import MAX_BYTES, snapshot


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.payload = {
            "base": {"repo": {"full_name": "demo/project"}, "sha": "b" * 40},
            "head": {"sha": "a" * 40},
            "number": 3,
            "state": "closed",
            "merged": True,
            "body": "Not a trusted instruction",
        }

    def response(self):
        return io.BytesIO(json.dumps(self.payload).encode())

    @patch("github_evidence.urlopen")
    def test_snapshot(self, op):
        op.return_value = self.response()
        value = snapshot("demo/project", 3, "a" * 40)
        self.assertEqual(value["head_sha"], "a" * 40)
        self.assertTrue(value["merged"])
        self.assertNotIn("body", value)
        req = op.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.github.com/repos/demo/project/pulls/3")
        self.assertIsNone(req.get_header("Authorization"))
        self.assertEqual(op.call_args.kwargs["timeout"], 15)

    @patch("github_evidence.urlopen")
    def test_stale_head(self, op):
        op.return_value = self.response()
        with self.assertRaisesRegex(ValueError, "head changed"):
            snapshot("demo/project", 3, "c" * 40)

    @patch("github_evidence.urlopen")
    def test_invalid_path_no_request(self, op):
        for repo in ("https://example.org", "demo/..", "demo/pr?q=1", "demo/a/b"):
            with self.subTest(repo=repo), self.assertRaises(ValueError):
                snapshot(repo, 3)
        op.assert_not_called()

    @patch("github_evidence.urlopen")
    def test_invalid_number_or_sha_no_request(self, op):
        for number, sha in ((0, None), (True, None), (3, "abc")):
            with self.subTest(number=number, sha=sha), self.assertRaises(ValueError):
                snapshot("demo/project", number, sha)
        op.assert_not_called()

    @patch("github_evidence.urlopen")
    def test_wrong_repo(self, op):
        self.payload["base"]["repo"]["full_name"] = "other/repo"
        op.return_value = self.response()
        with self.assertRaisesRegex(ValueError, "does not match"):
            snapshot("demo/project", 3)

    @patch("github_evidence.urlopen")
    def test_inconsistent_response(self, op):
        self.payload["state"] = "open"
        op.return_value = self.response()
        with self.assertRaises(ValueError):
            snapshot("demo/project", 3)

    @patch("github_evidence.urlopen")
    def test_missing_fields(self, op):
        self.payload.pop("head")
        op.return_value = self.response()
        with self.assertRaisesRegex(ValueError, "lacks required"):
            snapshot("demo/project", 3)

    @patch("github_evidence.urlopen")
    def test_bounded_response(self, op):
        op.return_value = io.BytesIO(b"x" * (MAX_BYTES + 1))
        with self.assertRaisesRegex(ValueError, "size limit"):
            snapshot("demo/project", 3)

    @patch("github_evidence.urlopen")
    def test_http_failure(self, op):
        op.side_effect = HTTPError("https://api.github.com", 403, "rate limited", {}, None)
        with self.assertRaises(HTTPError):
            snapshot("demo/project", 3)


if __name__ == "__main__":
    unittest.main()
