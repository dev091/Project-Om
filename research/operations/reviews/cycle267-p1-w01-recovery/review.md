# Cycle 267 independent P1-W01 recovery review

- Task: `P1-W01-recovery-review-1`
- Specialist: `ai_for_science::reproducibility_reviewer`
- Runtime ID: `/root/cycle267_p1w01_recovery_review`
- Started: `2026-09-21T00:29:04Z`
- Completed: `2026-09-21T00:35:54Z`
- Exact candidate: draft PR #230, head `dec80b32a355307c1e35fa56ce68d261e603076a`, tree `45d4024d9fe658314275d906967c9de16f41a596`
- Exact base: PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Verdict: **REJECT**

## Scope and independence

This review independently reconstructed the exact Git tree, ran the candidate tests from a clean checkout, downloaded and rehashed the exact CI artifact, replayed its checksum and ledger evidence, and exercised fresh variants. No source branch was changed. The candidate implementer's conclusion was not reused as a review conclusion.

The initial head `f4adb843790dd6f8c54541e518e45dfb53cc7213`, run `35546889482`, artifact `10616833662` remains a rejected negative result. This review does not relabel it.

## Reproducibility evidence

- PR #230 remained open, draft, unmerged and frozen at the expected head; native reviews remained zero.
- Fresh checkout matched exact head/tree. Pre- and post-test Git status were empty.
- Independent focused replay: `10/10` PASS, log SHA-256 `b3187eefc8e2ca730bdd07529c456c4bfb0a66cc6e21343a9219d94dff0fcae2`.
- Independent full replay: `149/149` PASS, log SHA-256 `f48f64fe291085f1b8bf51fd68755ec0aa6c61d7c27a314f5cbd838b130f0613`.
- Exact CI run `35547276535`, job `106175329873`, artifact `10617430142`.
- Independent artifact download: 27,617 bytes, 22 files, ZIP SHA-256 `7af97624a67f3f20b48eca0b13611c8f7a1fd2b3197b1d0ee85afa0616a06f95`; ZIP integrity PASS; outer checksums `21/21`; inner checksums `14/14`.
- Artifact source head, anchor, allocation, ledger parent/head, package fields and immutable anchor agreed.
- Anchor: commit `506deb0aca4c4837125fc37a4223d164e7ae7f48`, blob `8834b346655c70e63a37a889d03ab9cc0a89f51e`.

These green checks establish reproducibility of the submitted package, not correctness of all trust boundaries.

## Challenge matrix

Nineteen independent checks were executed: 15 behaved as required and four produced false accepts.

Passing boundaries included allocation reorder/subset/superset/shift identity behavior, supplied case-history overlap rejection, exact ledger-seed acceptance, zero-head and changed-seed rejection, config mutation rejection, reference-field exclusion from the candidate JSON payload, subprocess timeout, checksum integrity/omission/relabel checks, and exact repository-authority loading.

### FA-267-01 — caller-selected allocation is accepted

The full CLI accepted an allocation stored outside the repository when the caller supplied its matching digest. It produced a checksum-verified 14-entry evidence package under the authenticated source revision. The external allocation SHA-256 was `6ad1e7a59a95d75fba5f3a186eee3f24712e5678f142b7526d266aa24f0d16ab`.

Cause: `--allocation` and `--allocation-sha256` are checked against each other, but not against the repository authority's fixed path and authenticated file identity. F1 is therefore not repository-bound at the evaluator boundary.

### FA-267-02 — incomplete dependency closure is accepted

`observed_runtime_identity([])` followed by `freeze_candidate` with the real exact-head authority was accepted and minted identity `22f5a7b470ca198a6249be40f0441347e5b414a1763c7d3924c2dcea01c2dce2`.

Cause: the frozen candidate records an arbitrary runtime identity but does not bind the observed module set to `candidate_specs.dependencies_sha256`. F3/F5 do not enforce a complete repository-owned dependency closure.

### FA-267-03 — caller-supplied verified flag is accepted

A `SimpleNamespace` carrying `verified=True`, caller-created `candidate_specs`, and caller-created `files` minted a frozen identity for a nonexistent callable.

Cause: `freeze_candidate` checks a public `verified` attribute instead of requiring the actual repository authority type and its unforgeable verifier proof. This reintroduces a caller-mintable authentication boundary.

### FA-267-04 — cross-run validation replay/fork is accepted

Two exact-head evaluator runs started from separate copies of the same repository genesis ledger. Both produced checksum-verified packages. Both consumed the same `30/30` validation identities, shared parent `3f519c337801911e063c2169f1de661cf77cb2495ab0fde9e7ce8c3bd9a192b5`, and produced different sequence-2 heads:

- `5f4c91baa241eb200bf8d6edcdc6f3dc6aad229e42ffe6fa37818beecd455714`
- `0c7179ea24cff32b1d380eb713437edcfaef30e59410546f9abe7d37ff371a89`

Cause: each CI invocation copies the immutable genesis seed into a fresh temporary ledger. The evaluator does not authenticate the latest externally anchored ledger head/history before consuming validation. F1/F2 therefore reject altered seed bytes locally but do not prevent durable replay or sibling forks across runs.

## Gate decision

The bounded recovery is **REJECTED**. Green tests and a valid evidence ZIP cannot clear four trust false accepts. In particular, source identity does not make a caller-selected allocation repository-owned, and a nonzero ledger parent does not establish an external single-writer history.

The numerical result remains a public synthetic development fixture only. This review grants no production promotion, scientific/institutional capability certification, Vishnu authority, Mahesh physical authority, or Phase 1 completion.

## Required remediation

1. Resolve allocation path and exact bytes only from the verified repository authority; remove caller authority over allocation identity.
2. Require the concrete verifier-minted `RepositoryAuthority` in `freeze_candidate`; bind and verify the actual callable plus a repository-owned complete dependency/module set against observed interpreter/module artifacts.
3. Publish and read back a repository/operations-owned latest ledger pointer and full case-level history before dispatch. Require one current parent, reject already-consumed case identities, and reject sibling sequence forks.
4. Add regressions for external allocation self-authentication, empty dependency closure, fake `verified=True`, and two fresh-ledger runs sharing one parent.
5. Publish a fresh PR #2-based successor and repeat exact-head independent review. Do not rerun PR #230 unchanged.

## Limitations

The subprocess is reviewed trusted code, not an untrusted-code sandbox. Absence of `expected` in its JSON input is verified; general filesystem secrecy or model isolation is not claimed. Passing the repository software suite is necessary but does not certify scientific validity.
