# Safety and Governance

Project Om is designed around simulation-first research, explicit uncertainty, human oversight, and fail-safe execution.

## Core Rules

1. No autonomous execution path may bypass Mahesh.
2. Weapons and human creation are excluded from the initial program scope.
3. High-risk biological, nuclear, radiological, toxic, or otherwise hazardous work is never treated as a routine autonomous fabrication task.
4. Scientific uncertainty must be represented explicitly.
5. All physical experiments require provenance, bounded operating conditions, stop criteria, and verification.
6. Every execution-capable module must support safe shutdown.
7. A failed validation blocks progression until resolved.

## Governance States

- `ALLOW_SIMULATION`
- `ALLOW_BENIGN_EXECUTION`
- `HUMAN_REVIEW_REQUIRED`
- `RESTRICTED_RESEARCH_ONLY`
- `REJECT`

## Auditability

Every plan should record:

- user intent;
- OCS version;
- models/data used;
- assumptions;
- evidence class;
- risk classification;
- approvals;
- execution parameters;
- observed results;
- deviations;
- final Vishnu verification state.
