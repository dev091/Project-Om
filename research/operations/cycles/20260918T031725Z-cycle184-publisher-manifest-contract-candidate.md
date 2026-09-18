# Cycle 184 — Non-authenticating publisher-manifest contract candidate

- Cycle ID: `20260918T031725Z-cycle184-publisher-manifest-contract-candidate`
- Status: `COMPLETED_WITH_REVIEWED_BOUNDED_CANDIDATE`
- Recorded at: `2026-09-18T03:17:25Z`
- Repository: `dev091/Project-Om`
- Operations parent: `9480d8f862451d92c4b5d57a3c16b518d8064b2f`
- Frozen base: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Frozen candidate: draft PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- Candidate tree: `fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Phase: `Phase 1 — IN_PROGRESS`

## Purpose, continuity, and ownership

Cycle 183 found no public GPO/OFR publisher-signed binding for exact CFR XML bytes. Its next internal task was a machine-checkable contract for a future signed manifest, explicitly disconnected from source promotion and every project gate. Cycle 184 implemented that contract as a separate draft PR, retained a real first-head CI failure, corrected it with a successor commit, and obtained fresh independent reviews of the final immutable head.

The lead assistant re-read the current main plan, Phase 1 status, council configuration, research-council skill, operations contract, Cycle 183 checkpoint, PR #106 `AGENTS.md`, PR #2 workbench skill, and PR #3 integration plan from their actual refs. Preflight heads remained:

| Ref | Head | State / reviews |
|---|---|---|
| `main` | `9a6265a503dcaf2e56298927355859e9e8aa6b9c` | unchanged |
| PR #1 | `934fc0194b014b65588191f61ec698ffe1d864d0` | open draft / 0 GitHub reviews |
| PR #2 | `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` | open draft / 0 GitHub reviews |
| PR #3 | `d2800e79b6cea92058e587e860553d44f3442fcf` | open draft / 0 GitHub reviews |
| PR #106 | `3d75d48c28bdc7c41591ee0b993be0350b13d279` | open draft / 0 GitHub reviews |

The exact PR #106 checkout was reconstructed from its trusted CI `candidate.tar`, 4,843,520 bytes, SHA-256 `e211983f9bff0bb88f3f75381349ed4ed62fef0a375f1dae693e376b6a2c8e3e`; its receipt binds head `3d75d48c28bdc7c41591ee0b993be0350b13d279` and tree `56eed9549d0821d1f0cb0871e947d82a33b0b36b`. Exclusive branch `feature/phase1-publisher-manifest-contract-cycle184` was created from that exact commit. No concurrent owner or newer operations writer was observed.

## Candidate and bounded behavior

Draft PR #107 contains exactly two new files and no modifications or deletions:

| Path | Git blob | Local SHA-256 |
|---|---|---|
| `src/brahma/publisher_manifest_contract.py` | `65c144d71090194f81593055c1e2ce52e2815563` | `365f90d845525ce8695de63f0ba8d9f4caa76a91b8d28aefd6eb0c32e6ce74de` |
| `tests/test_publisher_manifest_contract.py` | `7b4a2de5e0be0bda5da98bf123cff1fda4a1d604` | `ef9d008fa0fc4d9836f892e277d5a20140cb6d9350303c79a1782282db9654c3` |

Diff: two commits, two added files, `+935/-0`, 0 commits behind PR #106. The module is dependency-free and performs schema/policy validation only. It does not read source bytes, compare the declared digest with a body, parse CMS, validate certificates, verify RFC 3161, query OCSP/CRL, establish publisher identity, modify the trust loader, or emit an authenticated result.

Every successful validation is frozen to:

- status `CONTRACT_VALID_ONLY`;
- authority `NON_AUTHENTICATING`;
- `authenticated=False`;
- `accepted=False`.

The closed schema binds manifest/policy identity, issuer declaration, package/granule/PREMIS identities, bibliographic revision, exact HTTPS XML resource and filename, raw-octet digest boundary, SHA-256 and byte count, ordered UTC lifecycle, monotonic supersession state, CMS/RFC3161/LTV requirements, and a fixed scope excluding legal status, PDF equivalence, scientific correctness, Vishnu, Mahesh, physical authorization, and Phase 1 acceptance. It rejects unknown or missing fields, non-exact types, duplicate JSON keys, BOM/nonfinite JSON, payloads over 65,536 bytes, unbounded text, Unicode/control ambiguity, URL/path tricks, digest representation drift, timestamp/replay/version ambiguity, unsupported signature profiles, omitted CMS attributes or validation material, and scope widening.

Positive fixtures use only clearly synthetic `TEST ONLY` identities and `example.invalid`; they are not representations of a GPO artifact.

## Actual implementation execution

### P1-E10-I — `scientific_computing::computational_scientist`

- Runtime ID: `/root/cycle184_manifest_impl`
- Initial implementation window: `2026-09-18T03:02:50Z`–`2026-09-18T03:02:57Z`
- Hardening window: `2026-09-18T03:06:44Z`–`2026-09-18T03:06:50Z`
- Import-repair window: `2026-09-18T03:11:03Z`–`2026-09-18T03:11:07Z`
- Ownership: the two new source/test paths only; no existing path changed

Focused evidence after contract hardening:

- seed 606: `22/22` pass; log SHA-256 `50af4f934d1353b9f61825060b367494f6f93d190dceb7cff600eb6c551e1301`;
- seed 707: `22/22` pass; log SHA-256 `628bdb62432929bfd158287b63e7f3ab32195a4e0a967e24e2d357c4c69d3fed`;
- lead replay seed 811: `22/22` pass; log SHA-256 `b50fbe2cf5560a507a2b718c7aca17c3afcf58c0cafa661080d3a50c38555c70`.

The reconstructed archive's initial full discovery ran 628 tests and ended with 10 setup/environment errors: missing Git repository metadata, missing `fastapi`, and missing `EXTERNAL_PYTHON_CACHE_PREFIX`. Log SHA-256 `5a642db37203988a258517c924bbe3f58f29a741906652dc50b4ad012a838f7d`. It was retained as a failure, not a pass.

## Retained first-head CI failure and recovery

Initial published head `6b017b9897f9356841154c70cc1ccb825f8308b1` used `from brahma...` in the new test. Local commands had supplied `PYTHONPATH=src`, masking repository-standard discovery behavior. Exact-head CI ran 663 tests and failed with one `ModuleNotFoundError: No module named 'brahma'`; artifact log SHA-256 `c8ae05b9ed620d30fc047a7fc90718d8c9c0886a62275180664ce1fb126dea18`.

Both review attempts against that head were interrupted before verdict because the target required correction. The test import alone was changed to `from src.brahma.publisher_manifest_contract import ...`; runtime source remained byte-identical. Root commands without a `PYTHONPATH` override then passed:

- seed 808: `22/22`; log SHA-256 `1e1eb117e212df17038380e4250994d19d688a795c684c51911d18892b354645`;
- seed 909: `22/22`; log SHA-256 `3386ded5b94ba7cc353d8f6bee58e156d2219499126028a2e16dc90b2676d2f1`.

The corrected successor `9cb4dea3985ecfee3a735082e347bd5c6c170f06` became the sole review target.

## Exact-head CI evidence

GitHub workflow `Unicode Device Profile Validation`, run `35302309579`, completed `SUCCESS` on the frozen head and tree:

- full suite seed 0: `684/684` pass, log SHA-256 `ef425d3a943a9b7029e270806cd4c46242da43f8a8aca6484e0a49be15f4d504`;
- full suite seed 1: `684/684` pass, log SHA-256 `e682202d2c9d70962d50a50fc719df697ad7a2bd25d3caf6bd3b08607e6f24c5`;
- Unicode profile: `27/27 ×2` pass;
- tracked checkout unchanged;
- evidence ZIP: 32,007 bytes, SHA-256 `31406761ed411a6a25cbbf724ff3a2e02f38397289eac39915d940b9b0e387ae`;
- receipt SHA-256 `d86b5ec9c0193ceb7e5f39e3638db7a1213a6251185ad7638348d05a3a7547e7`;
- receipt explicitly records `authority_issued=false`, `promotions=0`, and independent acceptance false before review.

Two inherited closure workflows remain failed. Both stop before tests with exact retained error `BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105`. Those workflows encode PR #106's historical direct-parent topology; their pins were not weakened, relabelled, or imported into this candidate. Therefore PR #107 is not an accepted integration candidate despite the successful exact-head software suite.

## Independent exact-head reviews

### P1-E10-S — `safety_ethics_governance::skeptic_red_team`

- Runtime ID: `/root/cycle184_safety_review`
- Fresh review window: `2026-09-18T03:12:28Z`–`2026-09-18T03:14:44Z`
- Verdict: `PASS_BOUNDED_CONTRACT_ONLY`

The first retry request was blocked by a platform content filter and produced no verdict; one benign defensive retry was made and the event is retained. The successful review verified exact head/tree/blobs and the two-file-only diff. Existing suite: `22/22` pass; log SHA-256 `9eab245e764f58d6de873bb850e49037ce8b53e912c90fb8e61f86092e2442d6`. Independent regression harness: 17 cases—16 malformed/direct-construction cases rejected and one valid boundary case remained non-authenticating; result SHA-256 `f0469b4b828173e0ea83df9a993d5561c7886cf737a230a170270e9ba510f388`.

The reviewer confirmed that presence booleans are declarations, not proof; external replay context is not repository authority; and there is no integration consumer outside the new source/test pair. Residual limitation: Python schema validation cannot verify the future cryptographic artifacts it describes.

### P1-E10-M — `metrology_verification::reproducibility_reviewer`

- Runtime ID: `/root/cycle184_metrology_review`
- Fresh review window: `2026-09-18T03:12:27Z`–`2026-09-18T03:16:33Z`
- Verdict: `PASS_BOUNDED_REPRODUCIBILITY`

Independent focused seeds 424242 and 515151 each passed `22/22`; log SHA-256 values were `9eab245e764f58d6de873bb850e49037ce8b53e912c90fb8e61f86092e2442d6` and `1e1eb117e212df17038380e4250994d19d688a795c684c51911d18892b354645`. Timing-normalized logs matched exactly. Fixed-context normalized output was byte-identical across seeds and preserved the non-authenticating boundary. The reviewer independently verified the exact-head CI results, two-file diff, and unchanged checkout.

A local reconstructed-archive full attempt ran 630 tests and ended with the same 10 environment/setup errors; it is retained as a failure and superseded for supported-host evidence by exact GitHub CI, not relabelled as a pass.

## Acceptance boundary, blockers, and gates

This cycle accepts only a reviewed software contract candidate. It does not accept an external publisher artifact, authenticate any body, or integrate a signature verifier. A caller can truthfully obtain only a normalized statement that supplied fields conform to the contract; the fields themselves remain unverified declarations.

- Contract schema/software behavior: `PASS_BOUNDED_CONTRACT_ONLY`
- Exact-head reproducibility: `PASS_BOUNDED_REPRODUCIBILITY`
- Inherited PR #106 topology workflows: `FAIL` by retained direct-parent pin
- Official signed exact-byte manifest: `ABSENT / EXTERNAL_DEPENDENCY`
- Publisher-authenticated source bodies: `0/4`
- Vishnu scientific acceptance: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`; no physical progression or arbitrary-matter authorization
- Phase 1: `IN_PROGRESS`
- `main`, PR #106, trust loader, source manifests, and benchmark inputs: untouched
- PR #107: draft, not merged, not an integration candidate

## Next ready task

Do not connect this contract to the trust loader without an actual official signed manifest and a separately reviewed cryptographic verifier. The next ready bounded task is an integration-boundary audit of PR #107 versus PR #106: prove that all 638 PR #106 blobs remain byte-identical, only the two declared paths were added, no import/runtime consumer exists, and rejected/failing carrier bytes were not introduced. That audit can decide whether PR #107 is a clean reviewable sidecar despite the intentionally retained historical-topology workflow failures. It cannot change `0/4` or scientific gates.

## References

- Draft PR #107: https://github.com/dev091/Project-Om/pull/107
- Frozen PR #107 head: https://github.com/dev091/Project-Om/commit/9cb4dea3985ecfee3a735082e347bd5c6c170f06
- Cycle 183 checkpoint: https://github.com/dev091/Project-Om/blob/9480d8f862451d92c4b5d57a3c16b518d8064b2f/research/operations/cycles/20260918T021428Z-cycle183-govinfo-openapi-signing-policy-audit.md
