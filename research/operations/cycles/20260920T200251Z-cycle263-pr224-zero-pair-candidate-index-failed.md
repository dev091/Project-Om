# Cycle 263 — root nlink recovery reached production, candidate index failed closed

- **Cycle:** 263
- **Task:** `P1-T01`
- **Actual specialist:** `scientific_computing::computational_scientist`
- **Runtime ID:** `/root/cycle263_root_nlink_recovery`
- **Window:** 2026-09-20T19:37:01Z to 2026-09-20T20:02:51Z
- **Outcome:** `FAILED_CLOSED`
- **Base:** PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- **Prior checkpoint:** `dc84223619c598b15cbd85255931ea55356f3bc0`

## Bounded remediation

The candidate separates immutable cache-directory identity (`dev/ino/uid/gid/mode`) from evolving directory `nlink` at the pre-walk exact-name gate. It admits link-count growth only after descriptor-relative, repository-bound topology closure. A deterministic regression creates a legitimate top-level repository directory between samples; external child growth, canonical-name inode substitution, persistent nlink mutation, and prior repository/path attacks remain rejected. Local `py_compile` and five targeted regressions passed.

## Initial attempt retained

[Draft PR #223](https://github.com/dev091/Project-Om/pull/223) is frozen at `410f12d4a1307cd68dc4085878d46e4b45489e30` (tree `d58a59c03f1bc8180c10b0c46329288ece945fca`). [Run 35533795733](https://github.com/dev091/Project-Om/actions/runs/35533795733), job `106139078781`, correctly rejected insertion-order readiness bytes before focused execution. Artifact `10611908378` is 2,474 bytes with SHA-256 `4a6177f5a8bffbe8227a07e16329d59f63ff9c2b225b51e93fd52218127d519f`. PR #223 will not be rerun.

## Recovery candidate and immutable records

[Draft PR #224](https://github.com/dev091/Project-Om/pull/224) is frozen at `f6709d0b8a0ca9e13b3dd946d5c1d33b75be4909` (tree `c03abceb331dcdb2a35528eb8c4f5a68d9f4a3cb`). It retains 27 explicit focused targets across six repository modules and uses recursively sorted compact JSON plus exactly one newline.

- authority commit `754d0b2c41e6a02594e2578fb5a52cec67a8ef5c`, blob `d9b44924fa3e2808b7e2450a027d059aa7955b83`
- registry commit `1acbdf65e93a7c2b6b0eafc26c554bedfbf81515`, blob `c8c1b8fe666b0d24a3e519b6830e97ef5672d2d6`
- readiness commit `f5b18652202791ab636722c262752ba944cbcaa3`, blob `c765ed843d9219e6d9313ef687ef78081a72ea35`
- manifest blob `9cd23f4ed0ea7d1bfcb8f57ee05421073c6b7e86`, SHA-256 `bdec9c7230b0084b74f955a17bfaf02f9810feadb5d155102543de4c90207d1e`
- workflow blob `e0490796a8fe0e33912ffa5afb76bd8c9e9dd6d0`, SHA-256 `417fdfa74ff75daaa4cc7d39403045e3a6875ccee8baeb345adbf15719443552`

## Exact execution evidence

[Recovery run 35533997415](https://github.com/dev091/Project-Om/actions/runs/35533997415), job `106139630032`:

- checkout, dependencies, target/module agreement, authority/readiness: PASS
- focused seed 23: `45/45` PASS in 10.017 s
- focused seed 424242: `45/45` PASS in 10.160 s
- full repository gate: `208/208` PASS in 51.050 s
- bounded production: `3/3` tasks succeeded; independent model agents started: `0`
- all ten checkout status captures: empty/clean
- raw evidence: 130 receipts, 130 event ledgers, 130 transcripts
- artifact `10612472201`: 669,901 bytes, 426 entries (2,256,495 uncompressed bytes), independently rehashed SHA-256 `938e8302d4d36e237c7d3ea674a3e92465367fa51cbf51b1478ed5a1717814e5`

The Cycle 262 root-`nlink` blocker is repaired: the compile receipt succeeded with five stable repository-bound topology pairs.

## Remaining blocker

The candidate-authentication index correctly failed closed with `candidate authentication evidence is foreign or empty`. The production directory contains three exact-head transcripts:

- `compile`: five stable pairs
- `improvement-tests`: zero pairs
- `numerical-example`: zero pairs

The current closed candidate index requires a non-empty pair schedule for every transcript, so two legitimate zero-topology task transcripts reject the whole class. No checksum index or external evidence anchor was published. Authenticated candidate receipts remain `0`; Safety and Metrology were correctly deferred.

## Next remediation

Create a fresh PR2-based successor with an explicit repository-owned authentication-eligibility rule. Preserve every production receipt/transcript, bind candidate authentication only to eligible pair-bearing tasks, and retain zero-pair exact-head task evidence as non-authenticating execution evidence. Add omission, relabel, and rebinding attacks so a caller cannot self-select eligibility. Do not rerun PR #224 unchanged.

`main`, PR #1, PR #2, and PR #3 remain untouched. Authority is `NONE/NON_AUTHENTICATING`; source bodies are `0/4`; Vishnu is `NOT_GRANTED`; Mahesh is `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.
