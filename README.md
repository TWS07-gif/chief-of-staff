# Chief of Staff

A small **agent orchestration skill specification** for Hermes Agent. It explores how a coordinating agent can delegate complex work, retain project state and check evidence before reporting results.

[Read the skill definition](SKILL.md)

**Project type:** written agent workflow / design specification, not a standalone runtime.

## Proposed workflow

```mermaid
flowchart TD
  A[Request and constraints] --> B[Coordinator]
  B --> C{Task risk and complexity}
  C -->|Simple| D[Specialist]
  C -->|Complex| E[Department lead]
  E --> D
  D --> F[Evidence and state update]
  F --> G{Review}
  G -->|Verified| H[Deliver result]
  G -->|Needs correction| B
```

The diagram is the proposed workflow, not a record of a deployed system.

## What it proposes

- Assign specialist work to department heads and analysts.
- Route low-risk tasks directly to a specialist instead of forcing every task through the hierarchy.
- Maintain a shared project-state file and use explicit handoffs.
- Escalate disagreements to the coordinator, recording the reasoning.
- Require evidence references for deliverables and escalate bugs for review.

## What I learned

A hierarchy can clarify responsibility, but more agents and review layers can make simple work slower. A shared state file and verification trace are useful only when the underlying information is accurate and maintained.

## Status and limitations

The repository contains the written skill, not a standalone runtime or a tested multi-agent application. It assumes a host that supports agent delegation and compatible memory tooling; those integrations and the project-state workflow are not bundled or independently validated here.

No benchmark establishes cost savings, reduced hallucinations or faster completion. A useful next step is a controlled comparison against a single-agent baseline on identical tasks, measuring completion quality, time and total usage.

## Use

Read [SKILL.md](SKILL.md) to see the proposed instructions. Adapt them to a compatible agent environment and verify which tools are available before use.
