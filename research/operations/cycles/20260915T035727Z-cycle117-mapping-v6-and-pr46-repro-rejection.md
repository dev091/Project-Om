# Cycle 117 — mapping v6 candidate and PR46 reproducibility rejection

- Cycle: `20260915T035727Z`
- Source operations head/state: `30f454a427ca0cca28b9e7429583e50a1d766b33` / `68393a1aa48d749d2e5622e575389a0fd2308497` revision 297
- Preflight: main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; PR1 `934fc0194b014b65588191f61ec698ffe1d864d0`; PR2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; PR3 `d2800e79b6cea92058e587e860553d44f3442fcf`
- Ownership check: no running task at source revision; three distinct branches/artifact paths.

## Actual specialist execution

1. `scientific_computing::computational_scientist` runtime `/root/cycle117_mapping_v6` — completed.
   - Draft PR47 exact head/tree: `a75e8809c87788fbcb05ad65433a87091552e98f` / `feff7f487311e7faf930ea2c7b162293c4821110`.
   - Payload commit/tree `1ed9b91d313d7e0f122c1f1261ee1d551707de64` / `a3821976da3c59347710afac86257410f7d6f7c0`; manifest blob `e24261fcf55daaea45bc87e150a1b81972190a4b`.
   - 43/43 payload identities exact. Lexicographically sorted complete-line preimage 9,032 bytes; SHA-256 `9a52fa6c9b90fba5f3385f5809efbe52537afbb558956761d87414ab9147b204`.
   - Focused 121/121×2; retained17 17/17×2; frozen217 217/217×2; frozen295 295/295×2; frozen252 252/252×2; prehash 18/18; Cycle116 Safety 117/117×2; repository 62/62×2. Aggregate 2,180/2,180.
   - Unsafe accepts, false rejects, untyped errors, wrong-type hashes, FD delta, outcome/classification drift: 0. Root-covered absolute host paths: 0.
   - Initial runner CLI-arity failure retained; one corrected run used. Verdict: bounded candidate only; fresh exact-head Safety and Metrology required.

2. `safety_ethics_governance::skeptic_red_team` runtime `/root/cycle117_pr46_safety` — failed.
   - Initial task and one permitted benign QA recovery were platform-filtered before execution.
   - Tests/findings/artifacts: 0/0/0. No Safety verdict inferred.

3. `metrology_verification::reproducibility_reviewer` runtime `/root/cycle117_pr46_repro` — completed independently.
   - Frozen PR46 `27abfeff7af256c45e72dec8f6d1e432662186ff`; exact manifest and 10/10 payloads authenticated.
   - Supplied 453/453 reproduced; second repository environment 147/147. Historical 1,277-byte root `bf474cfb…` and package root `498a7470…` exact; matrix receipts stable across three environments.
   - Verdict `REJECT_BOUNDED_REPRODUCIBILITY_CONTRACT`: `C117-REP-001` embedded-NUL repository path yields untyped `ValueError`; `C117-REP-002` Git stdout materializes 2,097,152 bytes (128× documented 16,384-byte bound) before typed rejection.
   - Evidence head `c078a0eed77e0e75bc337b07a2075289c0710f08`; manifest `6426f06871145989f9d3228ac7e50b9103363ce3`; 31-payload root `9989cdb49b3b338117f9548d612126b2750f117ac02510386d0147e4e2d50767`.

## Gate state

Phase 1 remains `IN_PROGRESS`. Institutional mapping/authenticated bodies remain `0/4`; raw publication and promotions remain 0. PR46 is rejected by independent Reproducibility and lacks an executed Safety review. PR47 is a bounded candidate requiring fresh exact-head Safety and Metrology.

Next ready dependency: independent Safety and Metrology reviews of frozen PR47. Separately, root-contract v4 should type-reject embedded-NUL paths before subprocess/file use and enforce streaming/bounded Git stdout before a new PR46 successor.
