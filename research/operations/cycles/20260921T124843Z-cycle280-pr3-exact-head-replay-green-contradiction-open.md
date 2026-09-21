# Cycle 280 — PR #3 exact-head replay green, contradiction open

- **Lifecycle state:** `REPLAY_GREEN / CONTRADICTION_OPEN / NOT_ACCEPTED / NOT_REVIEW_READY`
- **Task:** `P1-I01` exact-head replay only
- **Actual specialist:** `software_engineering::integration_engineer`
- **Runtime identity:** `/root/cycle280_exact_head_replay`
- **Observed window:** 2026-09-21T12:42:55Z through 2026-09-21T12:48:43Z
- **Frozen source:** PR #3 `27249bfe69c0f2e876c04b75625c238ac8ae678e`, tree `5bd54d40c3b75a301d113c11375b3a063d04cf23`
- **Starting operations head:** `ec8842ace0c546ca508c1b2c491c62cd2e79f9ec`
- **Accepted inputs unchanged:** PR #229 `bb177013ba9488a53ceeb086f535fc6b1593618c`; PR #235 `a760e8bcfea06c56db2925655dfc29d2bffa04f1`

## Preflight and immutable authority read-back

No later cycle or exclusive owner was present at start. PR #1 remained `934fc0194b014b65588191f61ec698ffe1d864d0`, PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, and PR #3 remained the frozen head above. Required main, operations, feature-branch, AGENTS and skill records were read from their actual refs.

The corrected chain was read directly from repository objects:

- Readiness at operations commit `a760da4f39f5c1d7bb485004a3e447028ad55844`: `research/operations/readiness/by-revision/27249bfe69c0f2e876c04b75625c238ac8ae678e.json`, blob `c537b6831d897df77bbc7c2bb0ff529b2d68fa80`, 519 bytes, SHA-256 `97b8ef0bdb05ff1f169151adc31407e140d60dd73856fbd0d61ae3c09d93962c`.
- It binds exact candidate tree and `records_revision=7d06931982415dda74f40a1c4958175ca391a951`.
- Revision index blob `1384ccea44b40d3c6a593b40c9d81d0b4de888c7`, 411 bytes, SHA-256 `610a0d434ce604e197070481ce68b0029cff19ed02264e35e47d8a0762b43c6d`.
- Authority blob `c513d16ff2decfa8d0dfd0579e65c8411ca1348d`, 8,412 bytes, SHA-256 `15dbc5c1e6b2c0e77fec7ceb0742788586976911c38c731deafac56e05c520c2`.
- All three records were canonical one-line JSON. The authority had 38 unique required paths, included its manifest exactly once, and all 38 path/blob/size identities matched tree `5bd54d40c3b75a301d113c11375b3a063d04cf23` with zero mismatches.

## One fresh replay attempt

All six failed-job reruns were issued once at 2026-09-21T12:42:55Z. No second rerun occurred.

| Workflow | Run / latest job | Exact result |
| --- | --- | --- |
| Cycle 279 | `35599609336` / `106337276841` | trust `34/34`; workbench `113/113`; PNA/evidence/water `78/78`; parallel/integration `23/23`; full `321/321`, 3 remote-only skips; PASS |
| Research-99 | `35599609337` / `106337283870` | full `321/321`, 3 remote-only skips; PASS |
| Cycle 277 | `35599609413` / `106337279073` | `34/34`, `113/113`, `78/78`, `23/23`, full `321/321`; PASS |
| Cycle 275 | `35599609343` / `106337283741` | `34/34`, `113/113`, `78/78`, `23/23`, full `321/321`; PASS |
| Cycle 274 | `35599609402` / `106337288910` | `34/34`, `113/113`, `78/78`, `23/23`, full `321/321`; PASS |
| Cycle 276 | `35599609433` / `106337291821` | `34/34`, `113/113`, `78/78`, `23/23`, full `321/321`; PASS |

Raw logs show the frozen checkout SHA on every job. Each retained integration artifact contains the exact source head/tree, empty pre/post status, golden-water byte proof, and no traceback or `workbench package failed internal verification` occurrence.

## Retained artifact verification

| Artifact | Bytes | Independently computed ZIP SHA-256 |
| --- | ---: | --- |
| `10638887474` | 19,160 | `cac3f483fc6f0ed28a3f78fd6a927b547dc1f6ea6329c23b3e6413c0139efc4e` |
| `10639146828` | 19,164 | `27fcac28cd2d59d8ff2f871c8e4ded5b94b50b1e3efc322bc9a9642c47ef9eaf` |
| `10638214167` | 19,167 | `9d608023300e46925871304b5c03b48df544e76ddd73938345d1834a8e24004e` |
| `10639465582` | 19,165 | `07148ab28b7d602c81f27d73bdb2e6ce3ff77ae4382969b3ee7220ccb609724a` |
| `10638527667` | 19,168 | `a40121eae17da03be7c83e6351974f8ef5078ca7300da1556eb1e73115216f8a` |

All five ZIP integrity checks passed; each archive contained 14 files and its internal `checksums.sha256` verified `13/13`.

## Gate truth

This is useful positive replay evidence, not acceptance. The earlier Cycle 277/278 package-verifier failure remains retained and its exact clause is still unidentified; one green replay cannot erase or falsify intermittent behavior. No independent review was started, no source/workflow/authority/index/readiness bytes changed, and no merge occurred.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4` verified; Vishnu is `NOT_GRANTED`; Mahesh is `DIGITAL_ONLY`.

Next ready task: use the existing private test-only diagnostic in a bounded exact Cycle278 seed/order reliability matrix to capture the first original production mismatch clause, without changing source or repeatedly re-running unchanged acceptance workflows.
