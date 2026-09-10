# Independent Council runtime and first-benchmark review

Review date: 2026-09-10 UTC. Review execution: one task-scoped Codex reviewer, separate from the implementation lead and literature/theory reviewer. This document records actual file inspection, code execution, scoped repairs, and independent calculation. It does not represent 104 independently executed agents or a persistent worker service.

## Decision

The repository defines 13 domain teams, eight specialist roles per team, 104 logical agent specifications, 13 domain skill entries, and a master Council skill. These definitions load. They are not 104 running model processes. No concrete agent backend, continuous research worker, durable queue, or scheduled executor was present in the inspected source baseline.

The first water proposal passes conceptual and independent arithmetic review **as a computational reference ledger** under its stated assumptions. It does not establish practical synthesis, a quantum solver, or completion of Phase 1. Actual scheduled research requires separately verified scheduler configuration and successful saved cycles.

## Authoritative material inspected

- `research/SIX-MONTH-EXECUTION-PLAN.md`: six-month simulation-first mission, routing to relevant domains, independent challenge, and explicit Phase 1 exit gates.
- `agents/council.yaml`, `agents/README.md`, `skills/registry.yaml`, and `skills/research-council/SKILL.md`: logical topology, specialist roles, review contract, and prohibition on unsupported execution claims.
- `validation/phase1-status.md` and `validation/CHATGPT-COUNCIL-LIVE-STATUS.md`: existing completion boundary and explicit distinction between logical roles and background workers.
- `src/council/`, `src/brahma/`, `src/simulation/registry.py`, `src/vishnu/core.py`, `src/mahesh/core.py`, tests, `requirements.txt`, and `.github/workflows/research99-ci.yml`.
- `research/cycles/2026-09-10-water-benchmark-evidence.md`: the literature review and benchmark specification independently assessed below.

This working directory was provided as retrieved repository files; `git rev-parse HEAD` returned `fatal: not a git repository`. Therefore this reviewer does not assert a locally verified commit SHA or a successful remote push. The lead must attach the actual GitHub commit and CI results when publishing this work.

## Baseline evidence and exact blockers

| Check | Observed result | Consequence |
|---|---|---|
| `python --version` | Python 3.12.14 | Local execution environment identified. |
| Initial `python -m unittest discover -s tests -v` | 9 tests passed | Existing tests cover the kernel and small utilities, not real Council API startup or agent execution. |
| Initial `CouncilOrchestrator().status()` | 13 teams, eight roles, 104 logical agents, 13 skills; master loaded | Registry and plan construction work with PyYAML available. |
| Initial API import | `ModuleNotFoundError: No module named 'fastapi'` | Local API startup was initially unverified and failed; `httpx` was also absent. This is dependency absence in the initial local environment, not proof a deployed service was down. |
| Initial CI workflow | Compile step and standard-library tests; no requirements installation | The green baseline job did not exercise dependency imports, registry/router startup, or API startup. No YAML test was explicitly skipped: relevant coverage was absent. |
| `src/council/executor.py` | `AgentBackend` is a protocol; executor calls an injected backend sequentially | There is no supplied model backend. The method name `run_parallel_plan` does not prove parallelism or isolation. |
| `src/council/orchestrator.py` and API | Builds specifications; `/council/plan` returns a plan | A listed workflow or healthy HTTP endpoint is not research execution evidence. |
| Runtime source search | No persistent queue, worker loop, run store, scheduler, lease, or heartbeat record | No basis for a 24/7 execution claim from this code alone. |
| Literature and simulation modules | Literature backend is a protocol; simulation registry has no registered concrete solver in baseline | Retrieval and solver work need actual connected execution or implementations. |
| Vishnu/Mahesh scaffolds | Vishnu returns failed/unimplemented verification; Mahesh returns simulation-only permission | These are initial scope boundaries, not implemented independent scientific verification or a validated general safety classifier. They are not wired as enforced pipeline acceptance gates. |
| Brahma baseline | Seven unresolved graph levels, empty pathways, no attached evidence ledger or real solver | The kernel is incomplete as openly recorded in the Phase 1 tracker. |

`render.yaml` describes a web application. Even an externally reachable copy of that application would only prove its exposed functions work; it would not prove any research worker runs. No remote deployment or scheduler was inspected by this reviewer.

## Observed integrity defects and scoped repairs

The implementation lead explicitly delegated these four repairs after the initial read-only findings. The reviewer changed only the listed modules, the new regression test file, and this report.

1. **Water routing and unknown fallback.** A request containing only `water` initially selected metrology and safety, omitting chemistry and thermodynamics. The all-team fallback was unreachable because the mandatory teams were appended first. Added `water`/`h2o` to chemistry and thermodynamics and moved unknown-question fallback before gate-team insertion. File: `src/council/router.py`.
2. **Duplicate identity quorum.** Three result rows using the same `agent_id` across two claimed teams passed baseline quorum. Quorum now rejects duplicate or blank normalized IDs and counts distinct nonblank identities. This is a metadata integrity check; actual independent contexts still require runtime evidence. File: `src/council/quorum.py`.
3. **Unverified target marked demonstrated.** Any target string, including `perpetual motion matter generator`, received a `DEMONSTRATED` product root despite absent evidence. The root now remains `SPECULATIVE`, the existing schema's conservative state, until a future adapter supplies evidence. This does not dispute known water chemistry; it avoids treating a user's requested target as a demonstrated claim. File: `src/brahma/decomposition.py`.
4. **Placeholder reproducibility readiness.** Revision `unknown`, solver `none`, and source `placeholder` passed the baseline metadata check. Blank and conventional placeholder values now fail required metadata checks, including any bad source within a populated list. Output explicitly states `validation_scope: metadata_only`. A complete manifest is still not proof of an executed rerun or a genuine source. File: `src/council/reproducibility.py`.

Meaningful regression coverage is in `tests/test_integrity_regressions.py`: known/unknown routing, duplicate and blank agent identity rejection, positive distinct-identity quorum, target evidence state, placeholder and mixed-invalid manifest rejection, and the complete-manifest boundary.

Verification after repairs:

```text
python -m unittest discover -s tests -p 'test_integrity_regressions.py' -v
Ran 9 tests ... OK

python -m unittest discover -s tests -p 'test_*.py' -v
Ran 21 tests ... OK
```

The full run included three API startup tests supplied by the lead while this reviewer worked. Dependencies had become available by that run. A non-fatal Starlette TestClient/httpx deprecation warning appeared. These results establish local tests at this working state, not remote CI or continuous operation.

## Meaning of operational status

| Status | Minimum evidence | What it does not mean |
|---|---|---|
| Defined | Registry specification and role/skill mapping | A process exists or a model call occurred. |
| Queued | Durable task record with input, scope, owner, acceptance criteria, and pending state | The task has started. |
| Scheduled | Enabled scheduler record with identity, timezone, cadence, prompt, and next due time | A successful cycle has already run or execution is guaranteed. |
| Running | Actual invocation identity and observed active runtime status for that task | Every logical role is active or the task has completed. |
| Completed | Saved output and execution record, plus applicable verification and dissent | An entire phase or all teams have completed their work. |
| Blocked/failed | Saved reason, attempted operation, scope affected, and retry/next-action state | A fabricated success or an invisible retry forever. |

Task-scoped agents in the current conversation can provide genuine separate analyses. Once their tasks finish, their status is completed; they must not continue to be reported as running. Shared model lineage or parent-provided context also limits independence claims: distinct execution is not independent experimental evidence.

## Minimal honest ongoing operation

Use an available ChatGPT scheduled task for one bounded research cycle each hour, with the configured timezone recorded as `America/New_York`. This is recurring research across the day, not an uninterrupted 104-process service. Do not claim the schedule exists until creation/readback succeeds; do not claim it works unattended until a scheduled cycle actually executes and saves evidence.

Each cycle should:

1. Read the latest authorized GitHub plan, status, task backlog, and latest completed cycle before selecting one bounded, materially useful item. Record the input commit or retrieved-file fingerprint.
2. Instantiate relevant task-scoped specialists if the scheduled runtime actually exposes agent execution. Use at least two separate consequential analyses and a skeptical/reproducibility check as required by the Council contract. If tools or independent execution are unavailable, record the limitation and avoid a Council-reviewed label.
3. Perform actual evidence retrieval, computation, implementation, or validation for that item. Source discovery alone must not become a feasibility claim. Route only relevant domain teams; track coverage across the backlog without forcing irrelevant findings from every team each hour.
4. Preserve a bounded output with timestamps, actual invocation identities, sources, code/data versions, executed commands, test results, failed hypotheses, dissent, scope, and next action. Save meaningful results and status to the authorized GitHub repository using existing access. Do not publish empty heartbeat commits.
5. Prevent overlapping acceptance or duplicate tasks using a durable cycle identity and latest-state check. Record a blocked cycle if GitHub, source, scheduler, or agent access is unavailable; never silently mark work complete. Do not install paid infrastructure to mask missing capabilities.

Required operating proof is a scheduler ID and enabled schedule, one real completed saved cycle, and a later scheduler-triggered saved cycle. Last successful run, next due run, and failures should be visible. The lead owns creating/verifying that schedule and publishing the durable record; this reviewer made no scheduler changes.

## Independent water-benchmark review

**Review outcome: PASS for the proposed conditional analytical reference ledger; Phase 1 integration and the real-solver gate remain open.**

The evidence review correctly specifies existing `H2(g) + 0.5 O2(g) -> H2O(l)` feedstock, one modeled mole of reaction extent, 298.15 K, 1 bar, an idealized gas standard state, source-pinned rounded molar masses, and liquid water formation enthalpy. It does not infer a controllable physical process or quantum prediction from tabulated thermodynamics.

An independent calculation was executed with `fractions.Fraction`, using exact rational representations of the transcribed decimals and stoichiometric coefficients, separately from the evidence review's Decimal calculation. Ordinary floating-point arithmetic also reproduced the feed mass within `1e-12 g`.

| Independent check | Result |
|---|---|
| Hydrogen and oxygen element residuals | Exactly `0`, `0` |
| Feed mass | `18.01528 g` |
| Tabulated product mass | `18.0153 g` |
| Product minus feed mass | `0.00002 g`; within the declared `0.0001 g` rounding tolerance |
| Conditional heat into reacting system | `-285.830 kJ` |
| Conditional heat into surroundings | `+285.830 kJ` |
| Gas-minus-liquid standard enthalpy difference | `44.004 kJ/mol` |
| Zero initial hydrogen at positive extent | Final hydrogen would be `-1 mol`; inventory condition rejects |
| Gas value used in liquid benchmark | Fails `1e-6 kJ` arithmetic comparison |
| Reversed heat sign | Fails `1e-6 kJ` arithmetic comparison |

The governing relationships were independently assessed:

- `A nu = 0` balances the two elements. The extent formulation prevents positive water output from replacing missing modeled hydrogen inventory with an energy claim.
- `Delta H = xi * Delta_r H°` has units `mol * kJ/mol = kJ`. Reference-state elemental formation enthalpies use the stated conventional zero.
- `Q_system = Delta H` follows under the documented constant-pressure, pressure-volume-work-only, negligible macroscopic kinetic/potential-change assumptions and reference-temperature endpoints. It is not a claim that enthalpy alone equals practical electrical work or full process cost.
- The review explicitly separates reversible-work/Gibbs-energy and entropy modeling from its enthalpy ledger. Upstream production, separation, losses, and practical equipment remain unestimated, not free.
- Liquid and gas formation values belong to specified phases. The alternative 298.15 K standard-state difference is correctly distinguished from normal-boiling-point vaporization and from a stable pure-steam endpoint at 1 bar.
- `1e-6 kJ` checks arithmetic reproduction only; it does not imply physical certainty at that scale. The source's `±0.040 kJ/mol` remains separate, with coverage and correlations unestablished. The mass threshold covers displayed rounding, not a metrological uncertainty budget.
- No `E=mc²` extrapolation is used as a chemical pathway, missing-feedstock substitute, or practical energy estimate. Relativistic mass corrections are explicitly outside the declared chemical-precision accounting.

This reviewer used the source values already retrieved and cited by the separate literature reviewer. This is an independent model/arithmetic review, not a second independently performed NIST retrieval or experimental replication. The lead is separately checking source transcription.

Before treating this as the Phase 1 runnable benchmark, implement and run the actual adapter with a stored input/expected-output manifest, pin source values and phases, attach actual code revision and model version, retain the source uncertainty labels, and execute the negative cases. Fail closed on negative/nonfinite inventory, missing feedstock, missing phase/conditions/sign convention, unsupported requests, and mismatched units. Mark inapplicable or unexecuted atomic/quantum models explicitly instead of presenting graph placeholders as solver results.

## Remaining acceptance boundaries

The scoped repairs remove observed integrity defects; they do not supply model workers, source-validation infrastructure, a real numerical solver, enforced scientific gate implementations, or guaranteed scheduler availability. Quality scores remain rubric calculations rather than proof of research quality. The six-month plan and Phase 1 exit gates remain authoritative; no research certification or full completion is asserted by this review.
