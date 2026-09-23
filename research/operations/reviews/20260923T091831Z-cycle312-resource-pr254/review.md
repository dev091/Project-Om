# Cycle 312 P1-BRAHMA-R5 independent resource-accounting review

## Verdict

**REJECT / NOT_ACCEPTED.**

PR #254 is a useful typed-accounting candidate, but it does not meet the
acceptance contract.  The exact committed suite is red and the independent
matrix found 16 consequential false accepts plus one crash.  In particular,
the implementation can describe all nine dimensions but cannot authenticate
the facts used to make several dimensions positive, and its mass
"conservation" check does not distinguish inputs from outputs.

This review is analytical/software-only.  It establishes no physical
feasibility, controllability, safety, or execution capability.

## Immutable target and reconstruction

- Repository: `dev091/Project-Om`
- PR: #254, open draft, unmerged
- Head: `a4f7e29149e46bea65a7916342924581852eaca3`
- Tree: `0d5d34bee29796db2cf946ad457fda7dcc888be0`
- Base: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Operations provenance supplied to the reviewer:
  `de211389c0ca872f4c2a9d7cf2a85607de2affbf`
- Git API recursive tree: 76 blobs, 528,066 bytes.
- Each PR-modified blob was fetched at the immutable head.  A temporary Git
  index reconstructed from the authenticated base plus the exact changed
  blobs wrote tree `0d5d34bee29796db2cf946ad457fda7dcc888be0`,
  exactly matching the remote tree.
- Runtime: CPython 3.12.14, Clang 22.1.3,
  Linux 6.18.44 x86_64, glibc 2.39.
- Review execution timestamp: 2026-09-23T09:16:18Z.

No PR, source branch, workflow, authority, merge, deployment, external
message, paid API, or physical operation was changed or initiated.

## Replays

1. Focused exact-head replay:

   `.venv/bin/python -m unittest -v tests.test_resource_accounting`

   Result: **61 passed, 1 failed / 62 total** in 0.019 s.

2. Full exact-head replay:

   `.venv/bin/python -m unittest discover -s tests -v`

   Result: **105 passed, 1 failed / 106 total** in 0.533 s.

Both failures are
`test_mass_sum_is_exact_where_float_would_drift`.  On the inspected
CPython 3.12.14 runtime,
`sum((0.1 for _ in range(10)), 0.0) == 1.0`.  The test asserts the
opposite.  This is a brittle interpreter-behaviour assertion, not evidence
that Decimal accounting itself produced an inexact result; nevertheless, the
required exact-head gate is red.

3. Independent adversarial matrix:

   `PYTHONPATH=. .venv/bin/python review-artifacts-cycle312/adversarial_matrix.py`

   Result: **26 cases: 9 fail-closed passes, 16 false accepts, 1 error,
   0 false rejects**.

The passing controls confirm that typed resource quantities reject an
UNKNOWN numeric value, negative mass, nonfinite typed values, mixed units,
mixed kinds, and a quantity/ledger boundary mismatch.  Safety remains
UNKNOWN, overall `is_feasible` remains false, and an unknown energy value
sorts behind a known huge value.

## Consequential findings

### F1 — Critical: mass total is promoted as conservation

`ResourceLedger.mass_balance()` returns
`self.total(QuantityKind.MASS)`; it has no input/output direction and never
computes inputs minus outputs.  `_physical_validity` then marks any fully
known mass list `CONSTRAINED` and describes it as "exactly accounted."

Independent attacks showed that a single unsigned 5 kg quantity and an
arbitrary 5 kg + 2 kg pair both receive a positive physical-validity verdict.
No conservation claim follows from either record.

Required remediation: typed flow direction/stage/species identity, an
authenticated closed boundary, exact input-output balance, explicit
inventory/waste terms, and UNKNOWN unless the complete graph is present.

### F2 — Critical: caller syntax is treated as source authentication

`source_ids` are grammar-checked only.  A known
`UNVERIFIED_SOURCE_VALUE` naming nonexistent
`SRC:DOES:NOT_EXIST:v1` receives a positive energy verdict.  A
`MEASUREMENT` with the arbitrary digest `11...11` also receives a positive
verdict because no receipt bytes, repository revision/path, command, or
source-body identity is recomputed.

`_from_ledger` considers only KNOWN versus UNKNOWN; it does not gate on
provenance label or authenticated evidence.  A source-free MODEL_OUTPUT is
therefore also positive.

Required remediation: immutable repository/operations-backed source and run
manifests; exact source revision, path, bytes, receipt bytes and identities;
independent loader verification; unverified source/model values must remain
explicitly UNKNOWN for acceptance.

### F3 — Critical: ledgers are not bound to pathways

`ResourceLedger` carries no pathway identity, source tree, estimator code
identity, or run receipt.  `score_pathway(pathway, ledger)` accepts any
typed ledger.  A ledger created for an attacker fixture can therefore make a
different pathway's energy dimension positive.

Required remediation: bind ledger, quantities, boundary, pathway ID,
candidate revision/tree, estimator bytes, inputs and run receipt in one
authenticated closure and re-check the binding before scoring.

### F4 — High: unit vocabulary and semantic duplication are open

Units are arbitrary nonblank strings.  ENERGY measured in `bananas` is
accepted and positive if every ENERGY term uses the same string.  Duplicate
IDs are rejected, but two IDs for the same physical term are summed; the
independent matrix double-counted one semantic mass term as 2 kg.

Required remediation: canonical dimensional unit registry/conversions and
stable physical-term/source/role identities with semantic deduplication.

### F5 — High: raw pathway values bypass typed quantity validation

When no ledger is supplied, `score_pathway` converts raw
`estimated_energy_j` and `estimated_cost_usd` with `Decimal(str(...))`
and assigns positive verdicts without finite/nonnegative validation.
Negative energy, infinity, NaN and negative cost were all accepted as
`CONSTRAINED`.  Ranking placed the negative-energy pathway ahead of a
positive one.

Required remediation: one validated typed ingestion path only; reject
negative/nonfinite ENERGY/COST and do not rank unauthenticated declared
values as scientific evidence.

### F6 — High: valid missing-ledger state crashes

A pathway with a nonempty uncertainty list but no ledger reaches
`ledger.boundary.boundary_id` in `_uncertainty` and raises
`AttributeError`.  Missing accounting evidence should produce a typed
UNKNOWN verdict, not an exception.

### F7 — Blocking reproducibility evidence is absent

GitHub Actions run `35823191676` has one failed job
`107059246578`, zero artifacts, and the same 106-test / one-failure result.
Although run metadata names the PR head, checkout used synthetic merge commit
`9345279c62975cd660d72d1771b212a3935f060f`.  Its tree is the exact PR tree,
but it is not an exact-head commit execution.  The workflow also uses mutable
`actions/checkout@v4`, `actions/setup-python@v5`, and range-only
`requirements.txt`.

The PR body's 31-killed-mutation statement is not independently replayable
from the exact tree because no mutation manifest, command transcript, or
per-mutant artifacts are committed.

## Nine dimensions and practical/safety claims

All nine dimension enum members are represented separately and a report
omitting one is rejected.  There is no aggregate numeric score.  Safety is
always UNKNOWN and `is_feasible` remained false in the inspected code.
Those are useful fail-closed properties.

They do not cure the false-positive per-dimension verdicts above.  A
`CONSTRAINED` verdict derived from forged or source-free quantities can be
misread downstream as evidence-backed resource or physical feasibility.
Nothing reviewed here certifies practical feasibility, a safe operation,
matter creation, a device, a validated estimator, or physical execution.

## Dependency note

The PR body reports a local trial merge with unmerged PR #253.  That trial
merge is not part of PR #254's immutable tree, has no accepted independent
artifact here, and cannot establish integration acceptance.  PR #254 was
reviewed only at the exact head/tree listed above.

## Required next candidate

A separately versioned successor should:

1. fix the CPython-dependent test and provide a green exact-head locked gate;
2. implement authenticated pathway/ledger/source/run closure;
3. replace mass totals with typed closed-boundary flow conservation;
4. add canonical units and semantic deduplication;
5. remove the raw numeric bypass and validate finite/nonnegative values;
6. fail closed without crashing when ledger evidence is absent; and
7. commit regressions for all 16 false accepts and the missing-ledger crash.

Independent Safety and Metrology re-review must occur against the successor's
frozen published head before any integration or scientific acceptance.

## Artifact hashes

- `adversarial_matrix.py`:
  `aa090b26b80decd863199f78d117f7a689ef4450591d4b20ce4e1bef17c423a0`
- `adversarial-matrix.json`:
  `f8ab4fe1e54325ad60be9530d02bdebc063b78015de11f05373c12d9d6cbf7c7`
- `focused.log`:
  `7f1038055d1d51a46eacf34b2bcc1f2296c23eda8db5a07e0534e6de6ae6c912`
- `full.log`:
  `9d87e325c9f86b9476846b9dfaa893c3a87c1e582ff0194dbc97f32afbcc5d66`
- `runtime.txt`:
  `b8aae21b327f3637d41030eb5f8d150e763571a1d95e52f9f078ba451414f592`
