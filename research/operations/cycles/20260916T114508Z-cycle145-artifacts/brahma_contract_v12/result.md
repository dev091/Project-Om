# Cycle145 Brahma contract-v12 recovery candidate

## Result

**CANDIDATE READY FOR INDEPENDENT REVIEW.** This bounded digital recovery fixes
the exact validation gaps found by Cycle144 Safety review. It does not clear that
rejection, authorize merge, or certify scientific or physical capability.

## Reproduction and remediation

- The exact frozen PR #73 base was authenticated at head
  `c3a2fe7577bd9b1f9c0b5cabfe5a58b4eb154ad3`, tree
  `70e54a628c3bfe0884978b8105c9f13ee3f5577e`, manifest blob
  `50e88a758e6646091ea80a7351306f342baf25da`.
- The external Cycle144 fresh 29-case program reproduced 19 unexpected accepts
  and 19 downstream callbacks twice before remediation, with zero false rejects.
- Original path strings are now checked before hashing: empty/dot/parent
  components, controls, trailing dots/spaces, reserved portable names and `.git`
  metadata components are rejected. NFC is mandatory and portable case-folded
  Unicode collision keys must be unique within every path inventory.
- Manifest counts and preimage lengths, and payload byte lengths, must be exact
  built-in non-boolean integers. Invalid manifest-level types fail before entry
  validation; invalid identity paths fail before blob hashing.
- The same fresh program passed 29/29 twice after remediation with zero unexpected
  accepts, false rejects or callbacks after invalid input.

## Execution evidence

- Historical 54/54 with 6/6 controls, implementation 15/15 with 6/6 controls,
  and independent 52/52 with 5/5 controls replayed twice with zero drift.
- Final source tree: focused 18/18, affected 75/75, startup 3/3, full 259/259,
  and compileall zero errors, each twice.
- Safe-water output remained byte-identical at 7,424 bytes with SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

## Boundary

Phase 1 remains `IN_PROGRESS`; authenticated external bodies remain `0/4`.
Vishnu remains `REJECTED`, Mahesh remains `DIGITAL_ONLY`, promotions remain `0`,
and no merge, authority issue, physical execution or capability claim is made.
Fresh exact-head Safety and Metrology reviews are still required.
