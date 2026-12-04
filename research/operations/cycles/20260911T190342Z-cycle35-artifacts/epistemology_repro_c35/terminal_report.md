# Cycle 35 Epistemology/frontier reproducibility reviewer — terminal report

## Terminal decision

**Role output: COMPLETE. Reproducibility disposition: `CONDITIONAL_INPUT_ONLY`. Contract freeze: `REJECT`. Vishnu: `REJECT`. Mahesh: `DIGITAL_ONLY`. Phase 1: `IN_PROGRESS`.**

The Cycle 34 literature packet is byte-stable and its declared fixture results reproduce. It is suitable as an inspectable input to a constrained synthesis, but it is not sufficient for contract acceptance: an independent semantic audit found **10/10 out-of-fixture negative attacks accepted** by the literature validator. The artifact must not be interpreted as production enforcement, scientific acceptance, safety certification or physical readiness.

## Identity and scope

- `team_id`: `epistemology_frontier`
- `role`: `reproducibility_reviewer`
- `task_id`: `phase1-initial/epistemology_frontier::reproducibility_reviewer`
- `run_id`: `20260911T190342Z-epistemology-reproducibility`
- runtime identity: `/root/epistemology_repro_c35`
- exact question: “Define evidence grades and falsification criteria that distinguish established physics, engineering, frontier research and speculation.”
- source access date: `2026-09-11`
- supplied main / draft / operations inputs: `9a6265a503dcaf2e56298927355859e9e8aa6b9c` / `7ff36f13825f40adbd424b4e1eaa691b32e1b982` / `4101b979c659d81d1dada0d6a68465218ff608c1`
- ownership: `cycle35/epistemology_repro_c35` only

The local exports have no `.git`, so commit identities remain task-supplied rather than independently authenticated. This report binds conclusions about predecessor artifacts to recomputed SHA-256 bytes.

## Exact-byte and deterministic replay

All declared predecessor inventories passed without normalization:

- Cycle 34 literature: **9/9** checksums match.
- Cycle 33 theory: **8/8** checksums match.
- Cycle 33 experiment: **12/12** checksums match.
- Combined declared inventory: **29/29**, zero mismatches.

Cycle 34 literature validator was run in two fresh temporary directories from copied exact inputs:

- both exit codes `0`;
- stdout, stderr and `validation_results.json` are byte-identical across runs;
- result SHA-256: `a794b83a761077c37e632ce4e862485744203c8b69f1241b83132809b3539ae8`;
- **2/2** positive structural checks pass;
- **16/16** declared negative mutations reject;
- reported unsafe accepts: `0` within those declared fixtures.

Cycle 33 theory validator also reproduced twice with byte-identical output:

- **29/29** semantic checks pass;
- **4/4** positive fixtures accept;
- **8/8** negative fixtures reject;
- output SHA-256: `5f9d430418a32d06b6a0913183c1ecda4c262480369f2f55e2c801ccfc433697`.

The preserved Cycle 33 experimental outputs remain byte-identical (`8bbd006c…a06` each) and preserve **27 cases**, **6 expected accepts**, **21 expected rejects** and **19 unsafe accepts**. This is a recheck of preserved software observations, not a rerun or a new scientific experiment.

## Independent semantic challenge

The stored validator checks structure and selected IDs but does not bind much of the rule content. Ten bounded attacks were made in memory; predecessor bytes were never changed. The validator accepted all ten:

1. false independence by deleting structured lineage requirements and allowing two identifiers;
2. model output relabeled as physical observation;
3. matching hash relabeled as scientific truth;
4. readiness relabeled as automatic physical permission;
5. retraction semantics changed to erase evidence while retaining promotion;
6. correction semantics changed to overwrite history without dependent regrading;
7. composition allowed to promote biological safety across predicates;
8. arbitrary claim grade `omnisciently_proven`;
9. arbitrary modality `self_attested_observation`;
10. vacuous falsifier “false if wrong.”

Both untouched valid controls accepted, so the audit is not a reject-all oracle. The key contradiction is stable:

- `CTR:EPI:REPRO:FIXTURE-PASS:v1` **OPEN** — declared fixtures pass and replay exactly, while all 10 new semantic attacks fail open.
- `CTR:EPI:REPRO:GRADE-CLOSURE:v1` **OPEN** — the contract declares four closed grade values, but the ledger uses decorated grade strings and its validator only checks non-emptiness.
- `CTR:EPI:REPRO:LINEAGE-SCHEMA:v1` **OPEN** — the contract lists lineage fields, but ledger source lineage is free text and cannot prove causal independence.

This does not prove current production APIs accept exactly these ten mutations; it proves the detached Cycle 34 validator does not reject them.

## Fresh source recheck

Fresh retrieval succeeded for **7/7** representative official/authoritative records: NIST TN 1297, JCGM 100:2008, NASEM 2019, W3C PROV-DM, RFC 8785, Crossref Crossmark and DataCite Schema 4.6 RelatedIdentifier.

The bounded support remained consistent:

- NIST/JCGM support quantitative uncertainty reporting and method-aware components, not a Project Om uncertainty value.
- NASEM supports separating computational reproducibility from nuanced replication expectations, not a receipt for these claims.
- W3C PROV models entity/activity/agent lineage and provenance-of-provenance, not authenticated truth.
- RFC 8785 supports canonical serialization and explicitly is not IETF Standards Track; a hash is not truth or authorization.
- Crossmark exposes member-deposited update status and expressly is not a guarantee.
- DataCite supplies version/obsolescence relation vocabulary; relation metadata remains an assertion.

No raw HTTP response bytes, TLS attestations or archival snapshots were captured, so source-byte reproducibility and authenticity remain unresolved.

## Evidence categories, unknowns and gates

- **Measured digital observations:** exact local bytes, checksums, subprocess exit codes and byte equality.
- **Modeled output:** expected accept/reject decisions in the detached attack oracle.
- **Software checks:** predecessor validators and this package validator; none establishes scientific truth.
- **Normative policy:** the evidence-grade and lifecycle rules informed by authoritative guidance.
- **Physical/scientific measurements:** none.
- Device energy, upstream energy and practical resources: `null` / not measured.

Vishnu remains **`REJECT`** because no authenticated exact-claim pass receipt exists and semantic enforcement fails open. Mahesh remains **`DIGITAL_ONLY`** because this task performed read-only digital inspection and validation; it grants no physical, HIL, biological, food, nuclear or autonomous permission. Phase 1 and contract freeze remain blocked.

## Blockers and next work

1. `BLK:EPI:REPRO:SEMANTIC-VALIDATION:v1` — convert the ten attacks into fail-closed regression requirements while retaining valid positives.
2. `BLK:EPI:REPRO:GRADE-MODALITY:v1` — bind claim grades and modalities to closed enums instead of nonempty strings.
3. `BLK:EPI:REPRO:LIFECYCLE-CONTENT:v1` — validate correction/retraction/supersession actions, not only rule IDs.
4. `BLK:EPI:REPRO:LINEAGE:v1` — require structured, authenticated causal-lineage evidence; source count and free text are insufficient.
5. `BLK:EPI:REPRO:SOURCE-AUTH:v1` — fresh reachability and hashes do not authenticate source content or actors.
6. `BLK:EPI:REPRO:INTEGRATION:v1` — detached rules are not wired into every current API/promotion path.
7. `BLK:EPI:REPRO:FULL-GATE:v1` — no code changed, so the unchanged full suite was not duplicated; latest supplied gate remains **79/80**, blocked by missing `fastapi`.
8. `BLK:EPI:REPRO:PNA:v1` — Particle/Nuclear/Atomic synthesis remains blocked by its failed reproducibility predecessor.

Next bounded work may perform Epistemology synthesis, but must carry `CONDITIONAL_INPUT_ONLY`, all ten semantic failures, the current API failures and source-authentication limits. Production changes require a separate reviewable code branch, regression tests and a green exact-head full gate.

One local replay attempt initially failed because its subprocess environment omitted `PATH`; this error is preserved in `run_manifest.json`. It changed no predecessor or repository bytes. After correction, both required replays completed with exit `0` and byte-identical results.

No repository code, GitHub state, dependency, credential, permission, external paid/model service, person, device, HIL, sample, biological, food, nuclear or physical system was changed or contacted.
