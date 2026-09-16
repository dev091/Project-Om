# Cycle136 PR #65 independent Metrology review

## Verdict

**REJECT_ENVIRONMENT_REDIRECTS_REPOSITORY_AUTHORITY**

The frozen candidate is open, draft and unmerged at `4aacfd838e55e3be82df277435a31491b8d54524` / tree `1470e922ecf01de64a464a37d6e77347f6a1c12e`. Its payload is exactly one commit over rejected PR #64; the publication commit is exactly one further commit and changes only `artifact-manifest.json`.

## Reproduced positives

- Manifest is valid exact JSON: 30/30 Git blob IDs, byte counts and SHA-256 values match.
- Canonical preimage is 7,918 bytes; independently reproduced root is `9cdd161e25f1a793d496fb65f8c418b8a518f2975bc99896824b37a0caee869c`.
- Supplied suites passed twice: 13 + 23 + 19 + 88 + 26 + 3 + 358 = 530 per environment, 1,060 total; compileall output 0 bytes twice.
- Exact Git-object reconstruction reproduced the frozen head/tree and direct v5 verification twice (`30 payloads`, `40 repository reads`). Direct retained source-map verifier passed twice (`233 entries`, `3 sources`).
- Three initial failed attempts and the single diagnosed recovery are retained; no failed run is relabeled accepted.

## Blocking fresh finding C136-M01

`RepositoryReader` pins `/usr/bin/git` but inherits the caller process environment. With `GIT_DIR` set to the exact candidate Git directory, an empty unrelated directory supplied as `repository_root` is accepted. The declared repository-root authority is therefore bypassed before every Git read. This reproduced identically in both environments: 27 fresh probes each, 22 typed rejects, 5 accepts (four expected equivalent/positive cases), **1 unsafe accept**, and 0 untyped errors per run.

Recovery must use a closed Git environment that removes or rejects repository-affecting variables (`GIT_DIR`, `GIT_COMMON_DIR`, object-directory/alternate-object variables, namespace/config overrides) and anchors Git reads to the authenticated repository root. The exact probe must typed-reject before alternate-repository reads. Fresh independent Safety and Metrology review is still required.

PR #64 remains rejected. Phase 1 remains `IN_PROGRESS`; authenticated external bodies `0/4`; promotions `0`; no merge or scientific/physical certification.
