# Project Om Cycle 92 — publication-integrity recovery, archive-free candidate, and Safety rejection

Cycle ID: `20260914T020002Z-cycle92`

## Preflight and ownership

- Sole GitHub writer: lead assistant. Specialists wrote only disjoint local scratch artifacts.
- Operations branch checkpoint at start: `1326fc0a1d7bc45d7bf542a65388de94875f2242`; start note `eca4816c6aacc7c8f31a1024a3cc20338e15f950`.
- Required unchanged source blobs were re-read: plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`; Phase 1 status `fbfc86a584516c73e4651127fc6fae650c4a107e`; council `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`; research-council skill `a21d362b720a01311fe179d68e4fab57f81f2873`; operations README `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`.
- Branch-specific files were read from their actual branches: PR29 `AGENTS.md` blob `e58f6677f778f58f0df16ad537729c3da39879e1`; PR2 workbench skill blob `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`; PR3 integration plan blob `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`.
- PR heads unchanged and unmerged: #1 `934fc0194b014b65588191f61ec698ffe1d864d0`; #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; #3 `d2800e79b6cea92058e587e860553d44f3442fcf`; #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`. Reviews observed: zero on all four.
- All writes were scoped to `dev091/Project-Om` branch `om-research-operations`, sequential, non-forced, and fast-forward. `main`, PR feature heads, deployments, credentials, permissions, billing, external messages, source acquisition, paid APIs, and physical actions were untouched.

## Actual specialist executions

1. `scientific_computing::computational_scientist`, runtime `/root/cycle92_integrity_recovery`, task `...publication-integrity-recovery-1`.
   - Decision: `FAIL_CLOSED_MISSING_REQUIRED_GIT_OBJECTS`.
   - Frozen v14 tree matched 14/16 payload identities. The two manifest-declared archive Git objects (`c799acb...`, 188,903 bytes; `68fc2d7...`, 209,929 bytes) returned 404.
   - A structural 16/16 plus manifest 1/1 tree plan was correctly `executable=false`; verifier 2/2 byte-identical.
   - Failed-result package payloads 11/11 and manifest 1/1 exact-published at `38b6db28fc53a4ee8183846fdccfa291a0a61b4e`; manifest blob `83cc9d241b91b52cef96bdea292af8afc218d426`; lead readback 12/12; receipts `d9acb5eb65c3e0f8f51525c0290d558cfbed2e97`, `e5002a3510a53107b1c8d98e5b6ef1b4de2dd04c`.

2. `scientific_computing::computational_scientist`, runtime `20260914T021007Z-rpv009-v14-archive-free-recovery` / `/root/cycle92_archive_free_recovery`, task `...publication-integrity-recovery-2`.
   - Decision: `PASS_BOUNDED_REFERENCE_ENVELOPE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY`.
   - Authenticated 56/56 existing UTF-8 repository objects across four frozen evidence groups; both absent archives reconfirmed 2/2 `NOT_FOUND_404`, archives included 0, source bodies 0/4 `UNAVAILABLE_UNVERIFIED`, four prior failures retained.
   - Verifier 18/18: attacks 15/15 rejected, controls 3/3 accepted, unsafe accepts/false rejects/untyped exceptions/FD delta 0/0/0/0; 256 descriptor-stress calls; two byte-identical runs SHA-256 `f3bc4226fc85e472376620ed23958c5bcf2da55347e8790e044aba9d7b64a57a`.
   - Candidate payloads 9/9 and manifest 1/1 exact-published at `b5e289df89d8939cf9e97f4556c69d9e8e3709d0`; manifest blob `2becec6584c4863f722602b5e7121c3454e12130`; source inventory root `1ed4a3c26444c57958dafaca02628940666cef5455e88edf3086dcc89d7ac33d`; payload root `3d207cf481867d00ecb5b301d1027d18ea5e9b5f4385c59b99af82d7aef8d06d`; lead readback 10/10; exact review head after receipts `5bf652d22b69d5d5423412fcb6c77b57b3d8f804`.

3. `safety_ethics_governance::skeptic_red_team`, runtime `20260914T023540Z-rpv009-v14-archive-free-safety` / `/root/cycle92_archive_free_safety`, task `...archive-free-review-1`.
   - Exact target package 12/12 and frozen referenced objects 56/56 authenticated. Supplied replay 18/18 x2 byte-identical.
   - Independent fresh review: 13/36 x2; 32 attacks and 4 controls; 20 unsafe accepts, 0 false rejects, 3 untyped exceptions. Descriptor stress 512 calls, FD delta 0, stress exceptions 0.
   - Decision: `REJECT`. Five blockers `C92-SAF-001..005`: lifecycle/scope/failure metadata unbound; caller-supplied observed identities treated as repository authority; observed duplicate/extra/order/semantic collapse; source/archive metadata not closed; malformed nested input can crash untyped.
   - Safety payloads 11/11 and manifest 1/1 exact-published at `a60622fdf2a4e497e119f427cd82db8ae0c3784b`; manifest blob `2a31a3843a5b8a721e8e632ecd30daf154ab6619`; payload root `bf3af5a100cee41dc92b84a82eaf7be1d58df49141d58a0111abba89dc65105f`; lead readback 12/12; receipts `a65a1dbfac3e118fbde674b9bab684592cd4c45a`, `7e3c72104e527eea25397502e15cf1b02372582e`.

## Lead verification and state

- Lead independently recomputed every local payload byte count, SHA-256, and Git blob identity before publication; re-fetched every published payload and manifest at its frozen commit; both receipt chains were read back exactly.
- Final state commit `33fb8a56e206e249f74199f2df0cc5cb87d21933`, blob `f37d278b80668498a26a650c463f3b2870753e64`, revision 214.
- Ledger: 182 completed, 74 failed, 14 queued, 0 running.
- Cycle90/Cycle91 failures remain failures. The archive-free candidate is not accepted because independent Safety rejected it. Metrology did not start.

## Gates and next task

- Phase 1: `IN_PROGRESS`.
- RPV-009: `OPEN_BLOCKING_OPERATIONAL`; Safety and freeze: `REJECTED`; Vishnu: `REJECTED`; Mahesh: `DIGITAL_ONLY`; source bodies: 0/4 `UNAVAILABLE_UNVERIFIED`.
- No scientific, external-authority, deployment, institutional, or physical capability certification is implied.
- Next queued task: `...archive-free-remediation-1/scientific_computing::computational_scientist`, closing `C92-SAF-001..005` one-to-one, then a new exact-head independent Safety review. Metrology remains dependency-blocked.
