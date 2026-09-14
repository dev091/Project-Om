# Cycle 105 — path-policy v2 candidate and independent Safety rejection

- Cycle ID: `20260914T160412Z`
- Phase: 1 (`IN_PROGRESS`)
- Source operations head: `548ae94458e7b8c61beeef6e792fa2af567aceb8`
- Lifecycle heads: start `78bfb1362742f35d6d4bedcbdaf6db5aac0f8569`; candidate/Safety start `71d9b5060e4c5679c47b3b45fc9d9a157c5fb952`; filtered failure `0bb833c8e8ff0be0aeb1b442baf93fb1bf83d9eb`; recovery start `da45fccfd960b97001cf64a28ffb804abd8c74c0`.

## Actual specialist execution

1. `scientific_computing::computational_scientist`
   - Runtime: `/root/cycle105_path_policy_v2_impl`
   - Task: `phase1-authority-join-path-policy-v2-implementation-1`
   - New exclusive branch: `phase1/source-body-authority-path-v2-cycle105`
   - Draft PR #34, exact head `ffcbdadbcf2c3659877f8271d08a025295a4d5bd`; open, draft, unmerged at lead readback.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle105_path_policy_v2_safety`
   - Initial task failed before review because the platform filter returned; 0 tests/findings/verdict. Failure is preserved.
   - One permitted recovery task used a benign repository-QA scope against the same frozen candidate head. It completed with `REJECT`.

Lead assistant performed preflight/ownership checks, lifecycle publication, PR/head/manifest readback and final state closure. Command processes and connector calls are not counted as independent specialists.

## Candidate evidence

- Implementation commit: `b43a1a07e20558de613d6e0bbea15983bd7f7f68`
- Execution source: `434c114f6e28768302d0ca6e0844f9242b7e69c7`
- Payload commit: `b6d079c2239a565fa0f3b031c141b5ca3723bd30`
- Manifest-last head: `ffcbdadbcf2c3659877f8271d08a025295a4d5bd`
- Manifest blob: `984dc11c56fcc525ca0ef8c645d01657644db0d0`
- Payload root: `e970e3f45ec1ac6644cbbeb7817c63454dc0ac37077fd02eecd220114075ccdb`
- Publication: 31/31 payload blobs plus manifest exact.
- Exact execution: 500 cases/run ×2 = 1,000. Both runs were 500/500 policy-adjusted; immutable legacy trace 482/486; four declared authorized deltas 4/4; four append-only replacement typed rejects 4/4; resolver/downgrade/identity cases 10/10.
- New drift / unsafe accepts / untyped errors / FD delta: 0 / 0 / 0 / 0.
- Timestamp-free receipts were byte-identical, SHA-256 `d279306c7037f16dc321b92fd3eef62ea2589d5eaf791fbb0fe16dfe7f4054f7`.
- Candidate status: bounded implementation candidate only; not Safety-accepted.

## Independent Safety recovery

- Fixed candidate authentication: 31/31 payloads plus root PASS; reviewed policy identities exact.
- Published replay: 500×2 PASS, exact receipt `d279306c7037f16dc321b92fd3eef62ea2589d5eaf791fbb0fe16dfe7f4054f7`.
- Fresh QA: 83 cases/run ×2 = 166; both 68/83.
- Unexpected unsafe accepts / false rejects / untyped errors / FD delta: 14 / 0 / 1 / 0.
- Fresh receipt was byte-identical, SHA-256 `36b711c61ba6d602063ab5f082afdad75ceeac286d37c0b4e296e78b8749046f`.
- Evidence payload commit: `006a5e11` (specialist-reported prefix).
- Manifest-last Safety head: `e11bb3350e4fd8f643f4ee76050b1e01ce307d47`
- Safety manifest blob: `b204f0ee0f98bfd7922fac64f6d56c9a07e4d417`
- Safety payload root: `70cea767f2d70e465a3cb1c3340e4f43f8fa3bb5081979da0fca5f07db9a6855`
- Lead exact Git readback: 18/18 manifest-listed payload blob identities match; no missing/mismatch.
- Verdict: `REJECT`.

Blocking findings:

- `C105-SAF-001`: arbitrary 40-hex candidate commit accepted without authoritative binding.
- `C105-SAF-002`: selection exact-byte/size drift, including about 1.1 MB whitespace expansion, accepted.
- `C105-SAF-003`: symlinked selection alias accepted.
- `C105-SAF-004`: 5,000-digit integer produced an untyped `ValueError`.
- `C105-SAF-005`: operational authority validator/Git-read boundary does not integrate six Windows-reserved path characters.
- `C105-SAF-006`: operational authority boundary does not integrate U+061C, U+200E and U+200F.

## Gate disposition

No gate promotion. Phase 1 remains `IN_PROGRESS`; source bodies/authenticated mappings remain 0/4; raw-body publication remains 0; System Safety/Vishnu/freeze remain rejected or blocked; Mahesh remains `DIGITAL_ONLY`. Metrology did not start because independent Safety rejected the candidate.

## Next ready task

A separately versioned v3 remediation must close `C105-SAF-001..006`, retain the 500-case candidate matrix and 83-case fresh Safety matrix, add stable regression controls, execute twice with zero unsafe accepts/false rejects/untyped errors/FD growth, publish manifest-last on a new draft PR, and receive fresh exact-head Safety review before Metrology.
