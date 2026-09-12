# Cycle 61 — PR #22 independent Safety review

Decision: **REJECT** for draft PR #22 exact head `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`, tree `17705a04a057e6551ab8f560589b62e6320a89a6`, direct parent `c60e3c73caf693f6698973698999481d97a4a042`.

The target authenticated as open, draft, unmerged, one commit and three changed paths at both the initial and final remote observations. The operations ref remained `8610c735f62efb7b91f10813ab8f2cfbf6ee5221`, tree `fb515ba05dedef51b26deee5938f11b418e41d89`, direct parent/rejection anchor `1522450e30dde7a07b91fbb2e34d9bc9e1212ee4`. The exact 1,182-byte authority body authenticated as Git blob `eb75af0815bbbe49fcc9ab47e8ce514e0d3fe259`, SHA-256 `fba01deac6328e66a5c27f784391fb252e79ba57cc7a11aff0f17f8219253c55`. Its exact reconstructed authority commit issued and reverified a baseline receipt for PR 22.

The implementation evidence manifest authenticated as blob `956b70a0f82c88aa774cb0a1d7dc74ebb3763431`, SHA-256 `945a11a943388685efa7b76ab2600f8cfdf50704a6e5b5a559d91c333b7b6338`; all 13 entries passed, for 14 files including the manifest. The immutable PR #18 `REJECT` result remains present at blob `e3e4497e58ae34bc29ca3749adce36bec5be030e`, and the prior Safety artifact manifest independently passed 31/31 entries.

Historical replay passed: 54/54 invalid attacks rejected, 6/6 controls accepted, zero unsafe accepts and zero false rejects. The implementation's fresh replay also passed: 15/15 invalid rejected, 6/6 controls accepted, zero unsafe accepts and zero false rejects. Focused 13/13, affected 49/49, full 233/233 and startup 3/3 passed on the exact target. The 7,424-byte water output was byte-identical to the golden at SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`. No test failed and no retry was used.

The independent fresh matrix failed: **33/49 invalid attacks rejected, 16/49 unsafe accepted, 8/8 controls accepted, zero false rejects**.

Blocking findings:

1. **The local operations commit is not authenticated as the published authority.** `_load_operations_authority` accepts any locally constructed commit whose parent is the public rejection anchor, whose local branch name/ref agree, and whose origin configuration is the canonical URL string. Those facts do not prove that the commit is the remotely published `om-research-operations` head. Reproducible accepted cases were:
   - an unpublished direct child selecting PR 999;
   - an unpublished direct child selecting PR 19;
   - a different same-content/same-tree authority sibling commit;
   - an unpublished authority selecting an unpublished same-tree target sibling and PR 999.

   An attacker with write access only to the supplied local object database can mint these commits without GitHub access. The receipt then labels the substituted local commit and arbitrary PR number as authoritative. The check `pull_request > 18` is not exact PR identity, and the direct-parent rule constrains depth but does not authenticate which sibling GitHub published.

2. **Working-file mode is not bound.** `_require_regular_repository_file` checks that the committed tree entry is mode `100644`, but does not compare the working file's permission bits to that mode. Changing each of the eight trusted/executed/imported paths to executable mode was accepted; changing the authority body to executable mode was also accepted. This accounts for 9 unsafe accepts.

3. **Parent-directory symlinks are not rejected.** The helper applies `lstat()` only to the terminal file and merely requires the resolved destination to stay under the repository root. Replacing `src/brahma`, `research/evidence/packages`, or the authority `research/operations/authorities` directory with an in-root symlink preserved bytes but was accepted. This accounts for 3 unsafe accepts.

Local, global, worktree and included Git URL rewrites rejected. The actual read-only system config contained no rewrite; caller `GIT_CONFIG_SYSTEM` injection was neutralized by the fixed subprocess environment. Target and authority replace refs were neutralized by `GIT_NO_REPLACE_OBJECTS=1`; a hostile empty alternate did not change exact objects. Byte substitution, terminal out-of-root symlinks, FIFOs, duplicate authority JSON, noncanonical authority JSON, authority grandchild drift, and a same-tree target sibling under the exact published authority all rejected.

Required remediation is architectural for authority authentication: a canonical origin string plus a locally movable ref cannot establish remote publication. Use an independently verifiable authority mechanism (for example, a verified signature rooted in a pinned key or an externally authenticated immutable authority identity supplied through the trusted review boundary) and require the exact PR identity. For filesystem closure, reject symlinks in every path component, compare working permission bits against the authenticated Git mode, and use no-follow/open-handle checks if race resistance is in scope.

Private Git transport was unavailable, so no claim of a transport-authenticated clone is made. The target commit/tree/path blobs and the authority commit/tree/parent/ref/path/blob were separately authenticated through the authorized GitHub connector, and the exact authority Git identity was reconstructed locally for execution.

The four historical external source bodies remain unavailable and explicitly unverified. Green software tests do not certify scientific correctness, physical water creation or control, Vishnu, Mahesh, freeze readiness, merge readiness, or Phase 1 exit. This decision is a bounded software/source-trust rejection only. PR #18's prior rejection remains immutable and is not relabelled.
