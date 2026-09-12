# Project Om: measured self-improvement

## Scope
Use after completed Project Om research/build work to propose a better version of
code, a skill, retrieval strategy, solver configuration or evaluation workflow.
This skill is loaded by the Project Om council orchestrator. It is not a native
ChatGPT installation and does not modify the foundation model's weights.

## Runtime contract
The implemented numerical evaluator runs inspected local callbacks in one bounded
cycle. It does not generate candidates, launch language-model agents, supply a
security sandbox, run forever, or automatically promote changes into production.
The configuration is `research/operations/self-improvement-policy.json`.

## Work cycle
1. Read the current champion, previous learning ledger, unresolved failures and
   actual execution receipts. A queued role is not a completed independent review.
2. Form one specific, falsifiable change hypothesis and preserve the baseline.
3. Create a separately versioned candidate through the repository-authority loader,
   binding exact commit, path, Git blob, byte hash, callable, config and dependencies.
   Authentication requires its loader-minted opaque proof; copying or populating
   public identity metadata is not authentication.
   Do not let candidate code alter the evaluator, safety gates, evaluation data,
   reference answers or promotion policy.
4. Select on development cases only. Allocate protected validation inputs outside
   candidate generation. A public fixture is development-only and can return only
   `development_candidate_only`, never scientific nomination. Validation history
   requires a durable ledger and separately authenticated expected head; missing,
   truncated or reused history fails closed.
5. Execute, record errors, replay and compare. Never replace a failed run with an
   invented success. The default target is a 1% **relative reduction in measured
   error**, not a guaranteed 1% gain in intelligence or correctness each run.
6. Retain the baseline on regressions, insufficient evidence, invalid scores,
   replay failure or exhausted budget. Preserve negative results and lessons.
7. For any later nomination, require a separate protected-validation interface,
   then obtain independent review with actual runtime receipts,
   citations and applicable physics/uncertainty checks; apply Vishnu and Mahesh
   checks. This repository does not auto-promote or certify a candidate.
8. Push an approved, tested patch with a rollback revision. Keep source history
   and evaluation artifacts. Use earlier lessons on the next authorized cycle.

## Reporting
Report what was executed, the exact workload and metric, baseline/candidate IDs,
case count, evidence, failures, review status and next concrete blocker.
Do not claim permanent workers, independent agent consensus, institutional
research equivalence, percentage capability or model self-training from this skill.

## Roles
AI-for-Science frames candidates; Scientific Computing owns execution; Metrology
owns fixed measurement; a genuinely separate skeptic attempts falsification;
Vishnu handles verification and Mahesh controls experimental progression. These
are responsibilities, not evidence that those workers ran during a given turn.
