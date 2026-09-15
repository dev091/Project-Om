# Cycle 126 — mapping v13 exact-key remediation and independent reviews

- Cycle: `20260915T133531Z`
- Phase: Phase 1 remains `IN_PROGRESS`
- Operations start: `5ae96c1bc41e41fb2d2aa812c38c0b24576a0e74` / state blob `613f600e4b413ae3e35b07b0d52bdbc54340b07a` / revision 322
- Review start: `96070b9543cadf8686e4a3eedb2b1f30cda52a4c` / state blob `baa2e89731b7d1fc7f55e9b6ecd9a68dd0e4f996` / revision 323
- Lead assistant: preflight, ownership/lifecycle writes, dependency ordering, publication and exact Git readback only
- Actual specialist runtimes:
  - `/root/cycle126_mapping_v13` — `scientific_computing::computational_scientist`
  - `/root/cycle126_pr55_safety` — `safety_ethics_governance::skeptic_red_team`
  - `/root/cycle126_pr55_metrology` — `metrology_verification::reproducibility_reviewer`

## Preflight and frozen inputs

Current main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. PR #1/#2/#3 remained open draft at `934fc0194b014b65588191f61ec698ffe1d864d0`, `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, and `d2800e79b6cea92058e587e860553d44f3442fcf`. No submitted GitHub reviews were present. Required plan/status/council/skills/operations/integration documents were reread from their actual branches. Cycle 125 had no running owner and left PR #54 rejected by Safety.

Frozen PR #54 was open/draft at head/tree `39a7ac30dac1d4c0873a1290ed71d7f7de7c0ae9` / `171392e8a997770fefb62835c6720b6868e09297`, manifest blob `87eb94371522564fadea33584f09ce0fa57e4c36`, root `22e8d1c18357d86eceab25ed87facf5fa81c633b7bf6925c29bd87b8e57d6706`. Cycle 125 Safety findings C125-SAF-001/002 remained rejected and were not relabeled.

## Mapping v13 candidate — draft PR #55

The Computational Scientist published draft PR #55 from the exact PR #54 head:

- Branch: `phase1/source-body-shared-key-mapping-v13-cycle126`
- Final head/tree: `496535934638c168f0ff3da978c2b9ebf1912019` / `44f9051c2d6716b1abbf7f7164feb50e22e36660`
- Execution commit/tree: `1229078cca52580cb5ad80ab37a8963fd94f9975` / `be4748be6c7be02ffb002d97ef1379190e55a485`
- Evidence payload commit/tree: `f187fbda83f262c1f98c952cef126e538612831e` / `992d7fca44fbc346e0916380e3139b8518e2b371`
- Manifest/result blobs: `484ec3b8655d5444c8744d8ba88263a5cc1e97b6` / `43959812f93557fe68ce4791cf9b44798fd6d408`
- Evidence: 24/24 payloads, 6,211-byte preimage, root `bfad9f1dcec6e7b4a34486099aba4d66f6fb6e90c3260468f6b3daf1dec50ec6`

The patch iterates raw exact-dict keys and enforces `type(key) is str` before frozenset construction, equality, lookup, or target hashing. C125-SAF-001 and C125-SAF-002 were reproduced for all four required keys each. Supplied evidence: v12 10/10 ×2, v13 12/12 ×2, boundary 8/8 ×2, retained mapping 3,328 executions / 4,014 assertions ×2, retained Safety 339/339 ×2, repository 101/101 ×2, compileall PASS. Post-recovery unsafe/false/untyped/wrong-hash/FD/outcome/classification/output drift counters were zero.

Two initial environment invocations stopped before target execution because the local PR #54 materialization lacked final payload files. The failure was preserved; exact authenticated materialization was restored and one diagnosed recovery per environment passed.

## Independent Metrology review

Verdict: `PASS_BOUNDED_CANONICAL_REPRODUCIBILITY`.

Metrology independently authenticated exact PR #55 head/tree/manifest and all 24/24 identities, recomputed the 6,211-byte path-sorted preimage and root `bfad9f1d...`, and reproduced two clean environments:

- v12 10/10 ×2; v13 12/12 ×2; boundary 8/8 ×2
- retained mapping 3,328 executions + 4,014 assertions ×2
- retained Safety 339/339 ×2; repository 101/101 ×2
- fresh per environment: 240 permutations, four framing/order negatives, eight typed call-order rejects
- arithmetic: `2714 + 19*2 + 260*2 + (71-63)*2 + 20*2 = 3328`
- all mismatch/unsafe/untyped/wrong-hash/hostile-callback/FD/drift/retry counters: zero

Evidence head/tree `7180d167e43900772442a109ee2f067c88db10f6` / `2dbbe054382a63843b57ea0226e77b931ea071ea`; manifest/result blobs `356206b74c915973da9166f22484f6a9fd43be66` / `cd76bcf2bb7d8a9a6e6f8644bef56d6c9c508a9d`.

## Independent Safety review

Verdict: `REJECT_BOUNDED_PORTABLE_AUTHORITY_PATH_FAILURE`.

Safety authenticated exact PR #55 and the same 24/24 identities/root. Replays passed: v13 12/12 ×2, retained Safety 339/339 ×2, repository 101/101 ×2, compileall PASS. The Cycle 125 exact-key/callback defect was fixed.

Fresh initial review preserved 113/114 ×2 with one unsafe `C:/host/path` acceptance per run. One bounded expansion produced 113/133 ×2 with 20 unsafe accepts per run:

- four drive/colon forms
- nine Windows reserved-name forms
- four trailing-dot/space forms
- three DEL/C1/bidirectional-control forms

False rejects, untyped errors, pre-rejection attacker callback failures, wrong-type hashes, FD delta, and outcome/classification/output drift were all zero. Finding C126-SAF-001 is MEDIUM. Required successor: reject portable authority-path aliases and control forms before canonicalization while retaining exact key/callback ordering.

Evidence head/tree `9f8a3f8a3e4cfd89a88bb90bc45b0a508817cded` / `e203f48647f8669404258473604691de90141ebc`; manifest/result blobs `9c6b9099450b485893aab285fff007ccdeb68e99` / `38717bf2d5dbbc5f5e21b806d99938ed14240f77`; evidence root `571694e62cf6c1f861e3c4ce9b73a8a5aeb8b1ef68ce30b5b0ec278764cd27d1` over 27 entries / 7,302 bytes.

## Adjudication and next dependency

PR #55 remains a draft rejected candidate. Metrology PASS cannot override the independent Safety rejection. Institutional mappings, acquisitions, and authenticated source bodies remain 0/4; raw publication and promotions remain zero. Phase 1, Vishnu/freeze, Mahesh physical execution, and Brahma dependency gates remain blocked.

Next ready task: mapping v14 must enforce portable repository-path policy before canonicalization (drive/colon, Windows reserved names, trailing dot/space, DEL/C1 and bidirectional controls), preserve the exact-key/callback-order correction, replay the frozen Safety matrix, and publish a new exact head for fresh independent Safety and Metrology review.
