# Project Om research operations

## Context lookup — start here

Read [CONTEXT-RECOVERY.md](CONTEXT-RECOVERY.md) first for project identity, authoritative source pointers, freshness checks and the verified large-file fallback. The operations state ledgers are multi-megabyte files; a blank file-reader response is not evidence that project context was lost. Prefer compact documents and the specific dated checkpoint needed. Resolve current branch refs before reporting current progress. This recovery entry point does not replace execution state, certify a phase, or prove live agents.

## Requested outcome and operating mode

Rahul authorized the existing Om Research Council to work on the six-month plan and requested ongoing day-and-night research. The council contains 13 domain teams and eight specialist roles per team (104 logical roles). Those definitions remain authoritative in agents/council.yaml.

The available background execution mechanism is a ChatGPT scheduled work cycle. Its maximum supported frequency is hourly. It can invoke task-scoped specialists and connected GitHub operations during a run; it is not an always-running server process. A schedule being enabled proves configuration only. Actual task timestamps and returned outputs establish execution. Missed runs, connection failures and platform limits must be reported honestly.

No paid model backend or permanent fleet has been provisioned. The Python API remains a planning/registry API. Its health endpoint now states this explicitly.

## Authoritative inputs and durable state

- main: research/SIX-MONTH-EXECUTION-PLAN.md and validation/phase1-status.md
- main: agents/council.yaml and skills/research-council/SKILL.md
- main: research/operations/team-backlog.json
- om-research-operations: research/operations/execution-state.json and dated cycle outputs
- main: src/council/operations.py defines lifecycle validation

The operations branch stores ongoing evidence without triggering main's CI for every routine research note. Read both branches before selecting work. Routine logs do not overwrite code or claim a phase is complete. Source changes use their own reviewable branch, meaningful tests and a draft PR.

## Team and agent execution

Materialize one unique role task per team/role. Initially all are queued, not running. Each cycle selects at most three oldest queued roles and prioritizes teams without an actual run, subject to dependency readiness. The standard role determines the specific contribution to the team's research question. Independent runs must receive their identity, question, evidence context, ownership and acceptance criteria.

Record starts only after a runtime actually begins that task. Record results only after an output/error returns. Keep agent runtime IDs separate from logical role IDs. Completion means that bounded assigned task completed, not that a scientific claim or the entire team is certified. Preserve interrupted or failed runs and retry with new run identity.

If the platform cannot instantiate independent agents, lead-agent work remains useful but is recorded separately and cannot complete imaginary specialist runs. Never manufacture eight reviews from one output.

After the initial queue completes, synthesize evidence and create the next bounded cycle of tasks from the approved plan. Keep records of old tasks instead of resetting historical state. Do not create repetitive work merely to claim activity.

## Research and quality

The standing research function is the lead orchestrator plus task-scoped literature, theory, computation and challenge specialists. Use primary sources and explicit provenance. Independently challenge consequential claims and recompute key results. All later physical work remains outside this computational execution setup.

The first actual research cycle is documented in research/cycles/2026-09-10-water-benchmark-evidence.md and independently reviewed in validation/2026-09-10-council-runtime-review.md. A numerical reference ledger is not a quantum solver, physical experiment or proof of matter creation.

## Operational evidence

The activation record gives the actual scheduler response, enabled state, timezone and schedule. A future first scheduled run is unverified until a returned run record exists. Session-local completed agent runs are recorded separately from background runs.

The scheduler prompt is in research/operations/automation-prompt.md. All automatic mutations are scoped to this repository. New paid infrastructure, secret/billing changes, external messages and physical actuation are outside this setup. No standalone public endpoint is deployed as a substitute for research execution.

