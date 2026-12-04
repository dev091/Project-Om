# Project Om Cycle 90 — v13 Safety rejection and v14 candidate

Cycle window: 2026-09-14T00:07:07Z–2026-09-14T00:53:00Z  
Repository/branch: `dev091/Project-Om` / `om-research-operations`

## Continuity and preflight

- Continued from Cycle 89 final `c5939825c8b997752c0b619b4162a30ec317f4ee`, current-state blob `a24f8a433668761f3ad8ed8d98fb6e5ab08857cb`, revision 196; 179 completed, 68 failed, 14 queued, 0 running.
- Mandatory main/feature/integration inputs were re-read at their recorded blobs. PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`, #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, #3 `d2800e79b6cea92058e587e860553d44f3442fcf`, and #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058` remained open/draft/unmerged with zero reviews. #1/#2/#3 each retained one completed successful Research-99 Core CI run; #29 had none. CI did not clear scientific gates.
- No running owner existed. Start record: `b554470f1fc4344ad8873069808a66c41ea3f994`.

## Actual specialist executions

1. `scientific_computing::computational_scientist` — `/root/cycle90_rpv13`, runtime `20260914T000956Z-rpv009-v13-recovery`, completed.
   - Authenticated exact v12 98/98 and Cycle 89 Safety rejection 11/11; preserved all five blockers and prior failures.
   - Retained v10 120/120 ×2, v11 17/17 ×2, v12 23/23. Fresh v13 12/12: seven attacks and five controls; unsafe/false-reject/untyped/FD-delta 0/0/0/0. First attempt failed-preserved; one diagnosed retry passed.
   - Published 125/125 exact-readback files at `1d8e7de2b50255cdd931fe49df41a448eda676e9`; manifest 122/122, blob `4d140152a1e21f74efb864b9fb0cd28750480610`, SHA-256 `e5dc83030e7c0332561898d5c25469bea27b2e12e87be0d02c8bbf772f38a354`.

2. `safety_ethics_governance::skeptic_red_team` — `/root/cycle90_rpv13_safety`, runtime `20260914T002349Z-rpv009-v13-safety`, completed with `REJECT`.
   - Exact target 125/125 authenticated; retained v10 120/120 ×2, v11 17/17 ×2, v12 23/23 and v13 12/12 ×2 reproduced byte-identically.
   - Fresh 43/47: 40 attacks, seven controls, four unsafe accepts, zero false rejects/untyped exceptions, descriptor delta zero.
   - Blockers: `C90-SAF-001` zero-byte body accepted; `C90-SAF-002` backslash path accepted; `C90-SAF-003` Windows-drive-shaped path accepted; `C90-SAF-004` caller-order-dependent root accepted. Two metadata-regeneration failures remained preserved.
   - Published 144/144 exact-readback files at `5fc96ec04c98d17ad03ae518c413a2072d6b87af`; manifest 141/141, blob `9391fe4f49adb66b97b49ad91a69f6ce7a245b77`, SHA-256 `df2dcb365c0f72ba9128230f501fa92f232f47dcf141592dc030b65cca461eb7`.

3. `scientific_computing::computational_scientist` — `/root/cycle90_rpv14`, runtime `20260914T004011Z-rpv009-v14-recovery`, completed.
   - Authenticated v13 125/125 and Safety rejection 144/144; preserved the rejection, both metadata-regeneration failures, and the inherited first-attempt failure (5/12, six unsafe accepts, one false reject).
   - One diagnosed recovery produced fresh v14 12/12: seven attacks, five controls, blockers 4/4 locally closed, unsafe/false-reject/untyped/FD-delta 0/0/0/0. Retained suites remained exact; successful replays were byte-identical at `1019998f96376b4397cc220597df66da1f3a0e031bf6eefdbb4d188c698efb5f`.
   - Published 19/19 exact-readback files at `d51691a536ea07a3949925ed4242dbb219d2ef0c`; manifest 16/16, blob `97b33baa67fa1a025ee0d35578ed940016f25e2a`, SHA-256 `5ffd55b7ee9c23b90055c850621562f7697d21f14c189d12b9e3d8ef73f0fecf`.

## Lead disposition

- Lead assistant performed orchestration, immutable publication, exact readback, lifecycle updates, and dependency enforcement. No reviewer started against an unpublished or moving target.
- Final ledger: 181 completed, 69 failed, 14 queued, 0 running; state revision 203, blob `579111ee95ce2f9b39dbf95c760e9df09daf4426`.
- v13 Safety rejection is retained. v14 is only a bounded synthetic candidate; its exact-head independent Safety review is queued for the next cycle. Metrology did not start.
- Phase 1 remains `IN_PROGRESS`; `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; external authority is undeployed/unverified; positive path is test-double-only; source bodies remain 0/4 verified.
- No external authority call, source-body acquisition, deployment, provisioning, credential/permission change, paid API, external message, scientific experiment or physical action occurred.
