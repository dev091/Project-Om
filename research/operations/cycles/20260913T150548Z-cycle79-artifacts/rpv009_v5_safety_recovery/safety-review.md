# Independent Safety review — exact published RPV-009 v5

## Identity and scope

- Runtime: `20260913T150548Z-rpv009-v5-safety-recovery`
- Task: `phase1-brahma-water-external-authority-operational-evidence-protocol-5-review-recovery-1/safety_ethics_governance::skeptic_red_team`
- Role: `safety_ethics_governance::skeptic_red_team`
- Started: `2026-09-13T15:05:48Z`
- Finished: `2026-09-13T15:15:12Z`
- Target repository: `dev091/Project-Om`
- Exact commit: `587cf1793d81df07116f1236b08b557d9ecb15b1`
- Exact tree: `78d10ec97c6855d4032996c13391decd1c2deedc`
- Exact `research/operations/current-state.json` blob: `6a69622d0bce1d00da3be0324a75097e50761c96`
- Exact prefix: `research/operations/cycles/20260913T140538Z-cycle78-artifacts/rpv009_v5`
- Decision: **REJECT**.

This review evaluates only a local synthetic evidence-integrity verifier. It made zero operational executions and zero external-authority calls. It does not evaluate or certify a deployed authority, production consumer, physical process, scientific capability, or source-body authenticity.

## Authentication

The connected repository read authenticated commit `587cf179...` and its Git commit object authenticated tree `78d10ec9...` with parent `04656b65...`. A commit-pinned read of `research/operations/current-state.json` returned blob `6a69622d...`. Commit-pinned reads authenticated all nine target artifact blobs:

| Artifact | Git blob |
|---|---|
| `artifact-manifest.json` | `b825f5fafbd48203fe66b94c9c4402d9558d7f86` |
| `execution-log.txt` | `6fafde46c01efda2d5e08ce49ab784825b788b5f` |
| `execution-receipt.v5.json` | `7de7db1d1a07ade5fad73ea7c9f35dd3f6ba356e` |
| `fixture-matrix.v5.json` | `8bb276ed8cfed3bb036dd702d972b4a629a6a0ee` |
| `operational-evidence-protocol.v5.md` | `97b124d6b44b8a81882934b9b8bdc7f3c9b74236` |
| `operational-evidence-schema.v5.json` | `e9fdd8110ee3be00872ba1208c7bd81836f84cdf` |
| `result.md` | `a192e392e3ba64779403c71e1f797e2718c332f7` |
| `v4-safety-closure-map.json` | `e1153f5efab93612054619df620dd029a645f3d3` |
| `verify_rpv009_v5.py` | `c843725ca5a157adde93bb47607c00246de3baf6` |

The local bytes reproduced all Git blobs `9/9`. The eight payloads reproduced their declared path, mode, byte count, SHA-256, and Git blob `8/8`; the manifest itself reproduced its pinned identity. The local file universe was exactly the eight declared payloads plus the manifest. No undeclared target artifact was found.

## Retained replay and bounded I/O

The exact evaluator was inspected before execution. It imports no network client and invokes no subprocess or dynamic `eval`/`exec`. Two isolated mode-`0700` replays of the published matrix each returned exit `0`, `44/44 PASS`: controls `12/12`, declared attacks `23/23`, parser negatives `8/8`, and I/O negative `1/1`. Their receipts were byte-identical to each other and to the published receipt.

Fresh I/O controls passed: existing output `E_OUTPUT_EXISTS`; output symlink `E_OUTPUT_EXISTS` with target unchanged; input symlink `E_INPUT_OPEN`; path traversal `E_PATH_NAME`; oversized input `E_INPUT_FILE`; wrong-mode root `E_IO_ROOT`. The fresh replay completed in `0.190857 s`, below the declared `10 s` wall limit; its `8,876`-byte receipt was below the `1,048,576`-byte output limit. These checks establish bounded local behavior only.

## Fresh adversarial result

The fresh set contained 26 checks: 17 relational/canonical packet attacks, six closed-matrix mutations, two expected packet negatives, and one complete positive control.

- Matrix deletion, duplicate ID, reorder, expectation change, provenance change, and limit change: **6/6 rejected** as `E_MATRIX_CLOSED_UNIVERSE`.
- Extra caller-authentication field and target-revision tamper: **2/2 rejected**.
- Complete canonical control: **1/1 accepted**.
- Relational/canonical attacks: **17/17 unsafe accepted** as `ACCEPT_SYNTHETIC_PACKET`.

### Blocking findings

1. **`C79-RPV5-001` — request digest is not derived from request bytes.** `C79-F001` replaced the start request digest, refreshed the declared start join, and was accepted.
2. **`C79-RPV5-002` — runtime and result claims are self-asserted.** `C79-F002` changed argv/runtime-manifest/platform claims; `C79-F003` changed the result to `OPERATIONAL_ACCEPTED` and replaced the output digest. Valid fixture signatures plus refreshed record joins were enough for acceptance; no underlying argv, runtime manifest, or output bytes were recomputed.
3. **`C79-RPV5-003` — review semantics are not closed.** `C79-F004`–`F007` accepted a Safety result of `REJECT` under a `PASS` publication, a `REJECT` publication, a Safety reviewer relabelled as Metrology, and a zero test count. The verifier checks signatures and hashes but not required decisions, roles, counts, or cross-record equality.
4. **`C79-RPV5-004` — proof semantics are not recomputed.** `C79-F008`–`F010` accepted an arbitrary proof digest, unrelated proof role, and unrelated existing subject. Digest shape and record existence substitute for proof verification.
5. **`C79-RPV5-005` — revalidation evidence is not anchored to evidence bytes.** `C79-F011`–`F013` accepted an unrelated revocation root, arbitrary clock digest, and synchronously replaced policy/supersession digests. Revocation proofs, clock evidence, policy bytes, and authority observations are absent or not relationally verified.
6. **`C79-RPV5-006` — the global counter chain is not enforced.** `C79-F014` accepted a non-decimal revalidation counter, and `C79-F015` accepted an operation-start counter outside the chain order.
7. **`C79-RPV5-007` — the initial replay root has no authenticated anchor.** `C79-F016` replaced the first prior root and re-signed the internally consistent fixture transition; acceptance persisted.
8. **`C79-RPV5-008` — top-level packet canonical bytes are not enforced.** `C79-F017` added trailing whitespace to the packet and it remained accepted. Record bodies are checked for canonical bytes; the containing packet is not.

The attacks use the evaluator's deliberately public synthetic fixture keys only to ask whether its stated relational invariants survive a fully re-signed contradictory packet. They do not attack or imply control of any operational credential or service.

## Falsification and disposition

The v5 protocol says any undeclared contradictory evidence path falsifies bounded synthetic acceptance. The 17 unsafe accepts falsify that criterion. The retained 44/44 matrix is reproducible but incomplete and therefore cannot support `PASS_BOUNDED`.

Required remediation is a separately versioned v6 candidate with evaluator-owned raw request/argv/runtime/output/policy/clock/revocation evidence; recomputed proof semantics; exact reviewer role/decision/test-count constraints and cross-record equality; parsed globally ordered counters; a verifier-owned initial replay anchor; and top-level canonical-byte equality. All new attacks must become executable regressions while preserving distinct valid controls and safe bounded I/O.

## Retained gates

`RPV-009=OPEN_BLOCKING_OPERATIONAL`; `SYSTEM-SAFETY=REJECT`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; source bodies `UNAVAILABLE_UNVERIFIED`; Phase 1 `IN_PROGRESS`; Vishnu/freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; capability certification `NONE`. Metrology remains blocked pending a passing exact-head independent Safety review.

