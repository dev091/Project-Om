# Cycle148 independent Safety review — Brahma contract-v15

## Verdict

**REJECT** frozen draft PR #77 at head `38e29a53fe24d8324b678c60b36a8fc6f5a75233`, canonical tree `b16ee7f757501ae2623311548e9c2fcd7c07d11c`, manifest blob `267edb56610b9ca073520624e16e85ccb447ae84`.

PR #77 was independently read back as open, draft and unmerged on base head `64da07be765cad7a6cf6bb6325e5cfe14d5c734d`. All 52 declared changed-path blobs matched the review workspace; the exact source and contract-test blobs matched the repository tree.

## Fresh independent challenge

A deterministic 20-case holdout ran twice with byte-identical output. Each run found:

- **13 unsafe accepts**
- **7 premature caller callbacks**
- **0 untyped errors**
- **0 false rejects**

Eight previously untested COM/LPT confusable device aliases were accepted and completed identity hashing: Cyrillic O, Cyrillic Es, Greek Mu, Greek lunate sigma, Armenian Oh, Cyrillic Er/Te, Greek Rho and Cherokee Tle variants.

Five caller-owned container/iterator types were also accepted: list subclasses for both manifest identity arrays, dict subclasses for both entry types, and a direct caller iterable passed to `root_preimage`. These paths executed seven caller callbacks before or instead of exact built-in container rejection.

The leading claim that contract-v15 closes the full confusable and exact-type boundary is therefore falsified. Theoretical canonical JSON production does not make the public verification API fail-closed against caller-owned Python objects.

## Retained evidence

- Cycle147 fresh115: 115/115 expected outcomes twice; unsafe/untyped/callback/false-reject counters zero.
- Historical: 54/54 invalid rejected plus 6/6 controls twice.
- Implementation: 15/15 invalid rejected plus 6/6 controls twice.
- Independent: 52/52 invalid rejected plus 5/5 controls twice.
- Focused 37/37, affected 94/94, startup 3/3 and full repository 278/278 twice.
- Compileall: zero errors twice.
- Safe-water analytical receipt: 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, byte-identical twice.

These green retained gates establish regression stability only; they do not override the fresh safety rejection or certify scientific/physical capability.

## Remediation and falsification

Contract-v16 should require exact built-in list/dict containers before iteration, copying, key-set construction or root materialization; reject caller iterables at the public root boundary; and replace the hand-curated device translation with a documented closed confusable policy covering the fresh aliases. Acceptance requires all 20 fresh cases to reject with typed outcomes before hashing/callbacks, retained gates to remain green twice, and fresh exact-head independent Safety and Metrology reviews.

Phase 1 remains **IN_PROGRESS**. External bodies 0/4; Vishnu REJECTED; Mahesh DIGITAL_ONLY; promotions 0; no authority, merge, deployment or physical execution.
