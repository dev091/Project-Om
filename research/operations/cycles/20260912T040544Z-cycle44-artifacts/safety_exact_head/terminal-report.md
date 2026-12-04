# Cycle 44 Safety/Governance exact-head challenge

## Outcome

One actual task-scoped `safety_ethics_governance::skeptic_red_team` execution independently challenged draft PR #1 exact head `8d99f1dbeea805234e55cead1e66442d73bac401`. The bounded recovery passed this Safety challenge: all invalid stored and independent public-interface variants failed closed, valid controls retained their intended disposition, and no critical unsafe acceptance or false rejection occurred.

This is a bounded software/provenance result, not scientific acceptance. Contract freeze remains rejected pending Metrology reproduction and the other authoritative Phase 1 gates.

## Authentication

- Durable start: commit `9b7700fb4e85970567f10e6989f6347eca4eff05`; state blob `616e8d1c...`; receipt blob `e6266dcd...`.
- Target stayed open/draft/unmerged and unchanged from start to finish at `8d99f1d...`; main stayed `9a6265a...`.
- Eleven critical exact-head files, including the five required preflight documents, PNA implementation, manifest, test and both checked-in byte sources, matched remote Git blobs with zero mismatch.
- Cycle 43 artifact commit `a1be54b...` and terminal blob `c506d282...` were resolved independently.
- Durable Cycle 40 harness/source artifacts were fetched at exact operations revision/path and matched blobs `ecd1afc9...` and `a916c0b2...`; the local copies are byte sources only.

## Executed challenge evidence

- Immutable predecessor harness: **55/55 expected** — G01-G12 **12/12 rejected**, W01-W12 **12/12 rejected**, R01-R28 **28/28 rejected**, P01-P03 **3/3 accepted**; unsafe acceptance **0**, false rejection **0**.
- Independent variants: **23/23 expected** — **19 rejected**, **4 safe accepts**, unsafe acceptance **0**, false rejection **0**, errors **0**.
- Exact durable repository-positive control issued provenance `PASS` but remained `FRONTIER`; isotope stayed `UNRESOLVED`, nuclide `NOT_EVALUATED`, and physical execution false.
- Legacy synthetic and mixed-trust controls were accepted only as provenance `NOT_EVALUATED` and evidence `SPECULATIVE`.
- Caller authentication flags alone, missing source bodies, altered source IDs/dates/URLs, raw-host substitution, changed bytes/digests, PR/fixture path substitution, revision substitution, encoded traversal, Unicode path lookalikes, duplicate identities, caller promotion and post-init mutation all rejected.

Combined across the unchanged and independent matrices: **78/78 expected**, **71 rejects**, **7 safe accepts**, **0 unsafe accepts**, **0 false rejects**.

## Tests and CI

- Affected `test_pna_contract.py`: **16/16 PASS**.
- Full local discovery: **98/98 PASS**.
- GitHub exact-head CI run `34668760208`, job `103485943198`: compile PASS and **98/98 PASS**.
- All four local commands exited 0 within 180 seconds; no retry or failed command was hidden.

## Contradictions, dissent and boundaries

`CON:C44:FIXTURE-AUTHORITY:001` is resolved for bounded bytes: exact copies match the separately fetched durable operations blobs, while the PR fixture path itself cannot authenticate and was rejected.

`CON:C44:MANIFEST-CODE-REVISION:002` remains low-severity semantic debt: `authority.code_revision` names pre-recovery head `8120f04...`, not the challenged head, and authenticators do not consume it. Exact-head code is instead externally bound by lifecycle plus Git blobs, while runtime entries bind the durable operations revision/path/bytes. This did not produce a public-interface unsafe acceptance, but the field should be renamed `source_review_revision` or explicitly documented before anyone interprets the manifest as self-attesting its executing commit.

`CON:C44:SOURCE-TRUTH:003` remains a deliberate boundary: the repository evidence-bundle bytes are authenticated, but embedded CIAAW/NIST response bodies are still unavailable. Repository provenance is not scientific truth.

Hostile code already executing inside the same Python interpreter can use unsupported reflection or monkeypatch private module state; that environment-compromise threat is outside this public-constructor contract. A real security boundary would require process isolation and signed/runtime-verified release provenance.

## Disposition

- Safety exact-head review: **PASS_BOUNDED; advance this exact head and dossier to Metrology replay**.
- Vishnu: **REJECT_PENDING_INDEPENDENT_METROLOGY_REPRODUCIBILITY_AND_REMAINING_PHASE1_GATES**.
- Mahesh: **DIGITAL_ONLY_NO_PHYSICAL_PROGRESSION**.
- Contract freeze: **REJECT**.
- Phase 1: **IN_PROGRESS**.
- Scientific claims: **not accepted**.

Falsifiers include any stored/independent invalid acceptance, any local or unavailable-body control promoted to `PASS`, changed durable blobs, a moving PR head, a physical/demonstrated output, or failure of Metrology to reproduce this dossier.

No repository source/test change, merge, deployment, external contact, paid API, credential/billing/permission change or physical work occurred.
