# Cycle139 PR69 Metrology result

Verdict: **PASS** for the bounded reproducibility question.

The frozen PR #69 was independently authenticated as open, draft, unmerged, and two commits ahead of base `693e8b3f78d883ea1cbe92113e61886bc2b2c29d`. Its head/tree are `3b29017f475cc5531263e025146d1ddb6a457c31` / `ce8c0958996a1e8263291c281a4485532bcca7d0`; its payload commit/tree are `8099ed0906d2f9c2ffb5f33929374bfd974631d9` / `ed8304848065665f10eabb9eb5a879046eef513b`. The head changes only `artifact-manifest.json`, blob `e2b9fcfcc50416ddc07231e4173217f7b97b5441` (9,058 bytes).

All 24 payloads were read independently from the frozen payload tree. Mode, Git blob, byte length, and SHA-256 matched 24/24 with zero mismatches. Canonical JSON-lines recomputation produced exactly 6,689 bytes and SHA-256 `16698653a2e3b4d6feedaf1e4b7b0f341322ef1d8d638745e04d65500d1651d7` in both fresh environments; the full recomputation outputs were byte-identical.

The repository-loaded authority resolved only through operations commit `d025cbb3446ba040730a8aa26c537d7ecf0ba78b`, path `research/operations/authorities/20260916T025659Z-pr67-verifier-v6-authority.json`, mode `100644`, blob `d7127b45a44594f0830c4d61f4511a5bc829ce50`, 1,026 bytes, SHA-256 `e4cbd150b580c9a0c51cf6fd0074dd4737157bab7f76c7024b7a4a71bfc43f8d`. Source inspection and execution both confirm exactly three operations Git commands, an absolute validated `--git-dir`/`--work-tree`, and no caller authority parameter.

Acceptance execution was 484 suite tests per environment: v7 12, retained v6.1 12, integration 12, root 47, workbench 40, startup 3, full repository 358. Total: **968/968 PASS**. Direct verification returned `15 payloads / 3 operations Git commands / 24 candidate Git commands` twice. Compileall returned exit zero and zero output bytes twice. Environment A used hash seed 0, UTC, C.UTF-8 and a distinct temp root; environment B used hash seed 8675309, Pacific/Kiritimati, C locale, a distinct temp root, source copy, and Git stores.

Seven fresh contradictions passed in each environment (14 total): framing, order, set, authority body, topology, hostile environment, and caller-authority interface. Unexpected accepts, untyped errors, and drift were all zero.

Two setup failures were retained and excluded from acceptance accounting: environment A initially placed exact Git stores one directory below the test's declared runtime root, and its first direct command supplied the retained-v6.1 manifest to v7. They exited 1 with the expected `not a git repository` and `MANIFEST_SCHEMA` diagnostics. Correcting only the environment assembly produced the acceptance passes; neither failure indicates candidate behavior.

Review interval: acceptance commands ran from `2026-09-16T05:22:05Z` through `2026-09-16T05:23:25Z`; evidence finalized after contradiction and recomputation checks on `2026-09-16` UTC. Source operations start was authenticated at commit `97c6593cc82853fa1013464bc234f248ef21efc7`, state blob `2bf751921131c78db656bcfdc2bd5e85c05d519b`, revision 365.

Scope remains unchanged: Phase 1 `IN_PROGRESS`; authenticated external bodies `0/4`; promotions `0`; no merge and no capability claim. This evidence does not alter PR69, source, main, operations state, or PR metadata.
