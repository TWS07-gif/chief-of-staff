"""Capture a bounded, read-only GitHub pull-request evidence snapshot."""
import argparse
from datetime import datetime, timezone
import json
import re
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen

from validate_handoff import load_json

REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}")
SHA = re.compile(r"[0-9a-f]{40}")
MAX_BYTES = 2_000_000


def snapshot(repository, number, expected_head=None):
    """Read public metadata only, with no credentials or writes to GitHub."""
    if not isinstance(repository, str) or not REPO.fullmatch(repository):
        raise ValueError("expected GitHub repository in OWNER/REPO form")
    if repository.split("/")[1] in (".", ".."):
        raise ValueError("invalid repository name")
    if type(number) is not int or number < 1:
        raise ValueError("pull request number must be positive")
    if expected_head is not None and not SHA.fullmatch(expected_head):
        raise ValueError("expected head must be a full lowercase 40-character SHA")
    url = f"https://api.github.com/repos/{repository}/pulls/{number}"
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "chief-of-staff-pr-evidence/1",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with urlopen(request, timeout=15) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("GitHub response exceeded the evidence size limit")
    data = load_json(raw.decode("utf-8"))
    try:
        full_name = data["base"]["repo"]["full_name"]
        head = data["head"]["sha"]
        base = data["base"]["sha"]
        state = data["state"]
        merged = data["merged"]
        pr_number = data["number"]
    except (KeyError, TypeError) as exc:
        raise ValueError("GitHub response lacks required PR evidence") from exc
    if (not isinstance(full_name, str) or full_name.casefold() != repository.casefold()
            or type(pr_number) is not int or pr_number != number
            or not isinstance(head, str) or not SHA.fullmatch(head)
            or not isinstance(base, str) or not SHA.fullmatch(base)
            or state not in ("open", "closed") or type(merged) is not bool
            or (merged and state != "closed")):
        raise ValueError("GitHub response does not match the requested PR")
    if expected_head is not None and expected_head != head:
        raise ValueError(f"PR head changed: expected {expected_head}, observed {head}")
    return {
        "source": url,
        "pull_request": f"https://github.com/{repository}/pull/{number}",
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "head_sha": head,
        "base_sha": base,
        "state": state,
        "merged": merged,
        "limitations": [
            "Public GitHub metadata at capture time only; not a code review.",
            "No evidence of test status, reviewer approval, or authorship.",
            "Recheck the head SHA before relying on this record."
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository")
    parser.add_argument("number", type=int)
    parser.add_argument("--expected-head")
    args = parser.parse_args()
    try:
        result = snapshot(args.repository, args.number, args.expected_head)
    except (OSError, URLError, ValueError) as exc:
        print(f"Could not capture PR evidence: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
