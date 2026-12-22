# Chief of Staff

[![Handoff tests](https://github.com/TWS07-gif/chief-of-staff/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/TWS07-gif/chief-of-staff/actions/workflows/validate.yml)

**A deliberate AI-agent workflow.** Coordinate specialists when useful, preserve context in structured handoffs, and require evidence before accepting uncertain results.

[Agent skill](SKILL.md) · [Example handoff](examples/handoff.json) · [Validator](validate_handoff.py) · [Tests](test_validate_handoff.py)

## The design

```mermaid
flowchart LR
  A[Task and constraints] --> B{Will delegation help?}
  B -->|No| C[Work directly]
  B -->|Yes| D[Assign specialists]
  C --> E[Evidence handoff]
  D --> E
  E --> F[Independent review]
  F -->|Revise| E
  F -->|Accept| G[Verified delivery]
```

The core idea is that delegation should reduce error or time, not simply increase the number of agents. Work directly when a coordinator and reviewers would add needless overhead.

## Example: what an agent hands back

| Field | Purpose |
| --- | --- |
| Task and owner | Make responsibility and the goal explicit. |
| Claims and evidence | Point to specific sources, files or results rather than unsupported conclusions. |
| Limitations | Disclose what is unknown or not tested. |
| Review | Record a reviewer distinct from the author on a completed decision. |
| Next action | Preserve enough context to resume without replaying an entire conversation. |

A fictional [sample](examples/handoff.json) and a small dependency-free Python validator implement this structure. The validator rejects missing evidence references, inconsistent review states and self-review. It does **not** resolve citations, establish actual reviewer identity, verify claims, or execute autonomous agents.

## Run the example

Requires Python 3.8+; no network, API key or packages.

```bash
python validate_handoff.py examples/handoff.json
python -m unittest -v
```

The tests exercise valid and invalid structures, reject ambiguous JSON, and verify the GitHub integration offline. The test is reproducible, not a benchmark for AI performance.

## Capture real GitHub evidence

For a public pull request, record the exact head and base commit, state and merge result without copying the PR description or any credentials:

```bash
python github_evidence.py TWS07-gif/chief-of-staff 1 > pr-evidence.json
# For review of a known commit, provide --expected-head followed by its full SHA.
```

Link that evidence file from your handoff. The integration uses the [GitHub REST API](https://docs.github.com/en/rest/pulls/pulls#get-a-pull-request), no token or write permission. It refuses a changed head when you provide the expected SHA. This records metadata, not reviewer identity, code correctness or passing tests. Private repositories and rate-limited requests fail without producing an evidence record.

## What I learned

A professional agent workflow needs explicit scope, handoffs, review and termination criteria. An elaborate hierarchy can make a simple task slower. The most important failure mode is accepting a plausible claim without checking it.

This repository is a reusable **skill specification and local validation example**, with a small read-only GitHub API integration, not a deployed orchestration library. It deliberately avoids claims of productivity gains or reduced hallucination rates without a controlled comparison. That would be the next experiment: single agent versus coordinated review on identical tasks with a common quality rubric, time and usage budget.
