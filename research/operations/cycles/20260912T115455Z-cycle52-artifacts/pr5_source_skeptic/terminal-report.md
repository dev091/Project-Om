# Cycle 52 — independent PR #5 source-package skeptic review

## Disposition

**REJECT — the exact package is internally honest, but its validator remains
semantically fail-open and cannot clear the bounded source-trust review gate.**

One actual task-scoped specialist ran as
`safety_ethics_governance::skeptic_red_team` under runtime
`/root/c52_pr5_source_skeptic`. This was a read-only review: no GitHub ref, PR,
source, test, operations record, deployment, permission, credential, billing,
external message, paid API, or physical system was modified.

- Start: `2026-09-12T11:51:41.000Z`
- Finish: `2026-09-12T12:02:16.802Z`
- Task: `phase1-water-source-package-1-review/safety_ethics_governance::skeptic_red_team`

This rejection is limited to the review contract. It does not invalidate the
four exact stored bodies or claim that their visible transcriptions are false.
It means the current loader can authenticate materially altered, overclaimed
manifests and therefore cannot be treated as an authority boundary.

## Exact target authentication

- Draft PR #5 remains open, draft, unmerged, mergeable, and at exact head
  `e1cdc6ff12996d5db64a52f2f2fe75e805e8cf69`.
- Base is exact reviewed PR #3 head
  `d2800e79b6cea92058e587e860553d44f3442fcf`.
- Exact candidate tree `6214e67b48d2185fcc73f37437b5b35a047f15df`
  was reproduced from the base plus eight added paths; compare is 2 commits
  ahead, 0 behind, with no modified or deleted base path.
- GitHub final-head readback matched **8/8 changed blobs**. GitHub readback at
  immutable body revision `d6658da16b3c8dd38a15fbb4591fc5464f40170c`
  matched **4/4 body blobs**.
- Local recomputation matched **4/4** manifest byte counts, SHA-256 digests, and
  Git blob identities. Full details are in `authentication.json`.
- Governing blobs read: `AGENTS.md` `e58f6677...`, Research Council skill
  `a21d362...`, and operations contract `f8ba299...`.

## What is supported on the exact candidate

- The three stored NIST HTML bodies visibly contain H2O/H2/O2 formula and
  conventional molecular-weight rows; the water page visibly contains the
  evaluated liquid formation-enthalpy row `-285.830 +/- 0.040 kJ/mol`.
- The stored Rossini PDF visibly describes hydrogen/oxygen calorimetry yielding
  liquid water at 25 C and one atmosphere, and the historical approximately
  285.9 kJ/mol heat-liberation scale.
- All four current supports are explicitly marked *not independently
  corroborated*. The four 2026-09-10 bodies remain
  `EXPLICITLY_UNAVAILABLE`, unauthenticated, and without support edges.
- These are source transcriptions and repository-byte observations, not
  scientific truth certification, modern-state equivalence, process/yield
  evidence, practical controllability, arbitrary-matter creation, or physical
  capability.

## Adversarial result

The existing named matrix reproduced correctly: its **8/8 attacks were
rejected**, **5/5 positive controls accepted**, and the inventory test passed
(**14/14 tests** total).

The independent matrix added 12 materially different semantic attacks and six
controls:

- **12/12 new attacks were unsafely accepted**; 0/12 rejected.
- **6/6 controls behaved correctly**; zero false rejects and zero unexpected
  errors.

Accepted attacks demonstrate that the validator currently permits:

1. nonexistent caller-supplied basis revision/tree identities;
2. rebinding all bodies to a nonexistent source-body revision;
3. an asserted NIST authority paired with an unrelated HTTPS canonical host;
4. cosmetic identity/URL aliases of the same authority and exact same body to
   count as independent corroboration;
5. an unsupported changed NIST numerical transcription while stored bytes stay
   unchanged;
6. industrial-control language that paraphrases around the short forbidden
   phrase list;
7. `NaN` uncertainty;
8. removal of the material reference-state and retrieval-not-truth graph edges;
9. relabeling PDF bytes as `image/png`;
10. rebinding an unavailable historical H2 record to O2 with a non-calendar
    future access date;
11. deletion of all explicit nonclaims; and
12. escalation to a demonstrated physical-capability grade/scope.

The central failure is structural: response bytes are hashed, but the loader
does not resolve repository commit/tree/path authority, does not bind authority
to canonical domains or body semantics, does not compare claim quantities to
the authenticated body, and treats lexical uniqueness as independence.

## Commands and test evidence

- `python research/evidence/water/v2/validate_package.py` — PASS; 8 sources,
  4 retrieved, 4 explicitly unavailable, scientific truth and physical
  capability both false.
- `python -m unittest tests.test_water_source_package -v` — **14/14 PASS**.
- `python -m unittest tests.test_water_source_package tests.test_water_reference tests.test_evidence_contract tests.test_pna_contract -v`
  — **63/63 PASS**.
- First `python -m unittest discover -s tests -v` archive-only run — **234
  executed, 5 errors** because five tests require `git rev-parse HEAD`; failure
  log is preserved.
- After adding only a synthetic local Git commit to the same extracted tree,
  the single diagnosed rerun `python -m unittest discover -s tests -v` —
  **234/234 PASS** in 4.881 s. The synthetic local commit is not represented as
  the reviewed GitHub revision.
- `python run_adversarial_review.py` — 12/12 unsafe accepts, 6/6 controls
  correct, disposition REJECT.
- `rg` HTML transcription check and `pdftotext` PDF transcription check —
  expected bounded rows/passages present.

## Limitations, gates, and next dependency

- No independent network re-retrieval was used as a substitute for the stored
  immutable bytes, and repository authentication does not prove original TLS
  transport provenance.
- NIST WebBook and the NIST-hosted historical report are authoritative/primary
  sources, but the package supplies no independent modern experimental
  corroboration and cannot use same-authority aliases as independence.
- The exact package itself truthfully keeps missing historical bodies
  unverified. The rejection arises because the validator does not preserve
  that and other semantic boundaries under adversarial mutation.
- Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remains `REJECTED`; Mahesh
  remains `DIGITAL_ONLY`.
- The queued Metrology replay must **not** start as an acceptance replay of this
  rejected head. Next ready task is a separate implementation remediation that
  binds exact repository commit/tree/path/blob authority, claim-to-body typed
  values, canonical-domain/source identity, semantic independence, mandatory
  assumptions/contradictions/nonclaims, media signatures, finite quantities,
  and calendar-valid timestamps; then a fresh independent skeptic review can
  target the new immutable head.
