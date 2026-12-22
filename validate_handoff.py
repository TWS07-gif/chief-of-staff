"""Validate the *shape* of a Chief of Staff handoff, not its factual accuracy."""
import argparse
import json
from pathlib import Path


def present(value):
    return isinstance(value, str) and bool(value.strip())


def validate(data):
    """Return all structural errors without contacting services or reading citations."""
    if not isinstance(data, dict):
        return ["handoff must be an object"]
    errors = []
    for field in ("task", "owner", "summary", "next_action"):
        if not present(data.get(field)):
            errors.append(f"{field}: non-empty text required")
    status = data.get("status")
    if status not in ("draft", "blocked", "reviewed"):
        errors.append("status: expected draft, blocked, or reviewed")
    claims = data.get("claims")
    if not isinstance(claims, list) or not claims:
        errors.append("claims: at least one claim required")
    else:
        for index, claim in enumerate(claims):
            if not isinstance(claim, dict) or not present(claim.get("statement")):
                errors.append(f"claims[{index}]: statement required")
                continue
            refs = claim.get("evidence")
            if not isinstance(refs, list) or not refs or not all(map(present, refs)):
                errors.append(f"claims[{index}]: evidence references required")
    limitations = data.get("limitations")
    if not isinstance(limitations, list) or not limitations or not all(map(present, limitations)):
        errors.append("limitations: at least one explicit limitation required")
    review = data.get("review")
    if not isinstance(review, dict):
        errors.append("review: object required")
    else:
        decision = review.get("decision")
        if decision not in ("pending", "accepted", "revise"):
            errors.append("review.decision: expected pending, accepted, or revise")
        if decision != "pending":
            if not present(review.get("reviewer")) or not present(review.get("reason")):
                errors.append("review: completed decision needs reviewer and reason")
            elif isinstance(data.get("owner"), str) and review["reviewer"].strip().casefold() == data["owner"].strip().casefold():
                errors.append("review: reviewer must differ from owner")
        if status == "reviewed" and decision != "accepted":
            errors.append("reviewed status requires an accepted review")
        if status != "reviewed" and decision == "accepted":
            errors.append("accepted review requires reviewed status")
    return errors


def load_json(text):
    """Reject ambiguous JSON, including duplicated keys and nonstandard constants."""
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"nonstandard JSON constant: {value}")

    return json.loads(text, object_pairs_hook=unique_pairs,
                      parse_constant=reject_constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff", type=Path)
    args = parser.parse_args()
    try:
        data = load_json(args.handoff.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Invalid input: {exc}")
        return 1
    errors = validate(data)
    if errors:
        print("Invalid handoff:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Handoff structure valid; cited evidence still requires human or agent review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
