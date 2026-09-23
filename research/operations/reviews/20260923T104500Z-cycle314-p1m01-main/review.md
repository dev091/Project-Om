# Cycle 314 P1-M01 independent metrology review — merged main

## Verdict

REJECT / NOT_ACCEPTED / OPERATIONAL_AUTHORITY_UNVERIFIED

The exact source tree is reproducible and its ordinary unit tests pass, but merged
main does not meet the requested acceptance contract. It has consequential false
accepts, stale or unaddressable status evidence, a canonical workflow whose validator
accepts an incomplete repository test closure, and no exact operational artifact chain.

## Assignment and independence

- Runtime ID: /root/cycle314_main_metrology
- Role: metrology_verification::reproducibility_reviewer
- Review window: 2026-09-23T10:34:17Z–2026-09-23T10:45:00Z
- Repository: dev091/Project-Om
- Frozen source commit: 4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f
- Frozen source tree: bd037f045aeb15a4f8eac90a6b9b1aeb5581000d
- Operations provenance: 192f461536bbbf24273c677b78cf57dff3a6a2a2
- GitHub/source/operations/workflow/ref mutations: 0
- Other Cycle 314 conclusions read or shared: 0

## Source and authority authentication

The target was independently reconstructed from the authenticated PR #251 tree plus
the four current-main blobs introduced or changed by PR #250/#252. Git produced tree
bd037f045aeb15a4f8eac90a6b9b1aeb5581000d, exactly matching the frozen target.
There were zero tracked changes before and after execution. Local commit 9d049cb4 is
only a transparent tree container and is not repository authority.

GitHub authenticated the source and operations commits through separate read-only
calls. The local environment could not import the original commit object or complete
origin/om-research-operations graph because direct private Git fetch had no credentials.
Both origin/main and origin/om-research-operations local refs fail rev-parse with exit
128. No synthetic ref was substituted. This is a failed precondition for operational
authority replay, not a source-test failure; it prevents the Cycle 308 missing-ref
condition from being mislabeled green.

## Locked replay

The dependency lock SHA-256 was
4b00c4adec661a4916fe212121dbb4013ed439a30c5d06be2052a67f83475913.
All 22 cached wheel identities matched the environment manifest. A fresh CPython
3.12.14 environment installed 22/22 packages offline with require-hashes and
only-binary. Pip itself is not lock-bound. Required GitHub runner-image variables were
absent on this host, so no runner equivalence is claimed.

Results:

- compile: exit 0
- dispatcher static validator: exit 0 and reports PASS
- full bounded suite: 59/59; failures 0; errors 0; skips 0
- focused runtime + water: 28/28; failures 0; errors 0; skips 0
- exact tree before/after: unchanged

These reproduce source behavior only.

## Consequential negative controls

The executable matrix has 13 cases: 3 positive controls passed, 10 adversarial cases
were falsely accepted, and false rejects were 0.

1. Checked “latest Phase 1 CI” cites old commit 2d6fa10e and run 35800960689.
2. That cited run has one job and zero artifacts, yet supports a checked gate.
3. Merged status still says PR #250 “is not merged.”
4. Checked schema gate lacks full revision, blob, run, and artifact identities.
5. Checked decomposition gate uses a path and unaddressable audit label.
6. Checked provenance gate uses a path and unaddressable audit label.
7. Checked latest-main import/schema claim cites old main and an unaddressable label.
8. Dispatcher validator passes although its workflow names 17 test modules and 14 are
   absent from the exact tree.
9. Arbitrary strings in the Jev environment variables make the external provider
   resolve AVAILABLE without authenticating provider, endpoint, or capability.
10. A passing smoke receipt omits source revision/tree, operations revision,
    requirements-lock hash, and command identity.

Conservative controls remain correct: Phase 1 is IN PROGRESS, Vishnu is NOT_GRANTED,
and Mahesh is DIGITAL_ONLY.

## GitHub Actions evidence

Current-main run 35846430628, job 107133606867, checked out exact commit
4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f and reported 59/59 plus smoke
5/5. It has one job and zero artifacts. It uses mutable checkout@v4 and
setup-python@v5, retains checkout credentials, and installs requirements.txt without
hashes. Its resolver installed Starlette 1.7.0 while the committed hash lock pins 1.6.0.
This is exact-head ordinary CI, not the staged three-job operational evidence contract.

Older cited run 35800960689, job 106990951722, checked out exact
2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6 and ran 44/44; it also has one
job and zero artifacts. It cannot authenticate current main.

## Acceptance decision and remediation

Acceptance needs a complete green bounded replay and authenticated evidence closure
with no consequential false acceptance. Replay is green; closure is not. Therefore
main and its Phase 1 status are not accepted.

Next remediation:

1. Correct status so every checked claim binds a full revision, path, blob SHA,
   command, environment, log bytes, and immutable artifact identity.
2. Make dispatcher validation fail if any canonical test module is absent.
3. Authenticate provider identity/locality and bind smoke receipts to source,
   operations, lock, command, time/output bounds, and result bytes.
4. Run the exact staged workflow from an authenticated checkout containing both main
   and the complete operations object/ref graphs.
5. Require fresh independent Safety and Metrology review of that exact head.

Phase 1 remains IN_PROGRESS; no Vishnu authority or physical capability is granted.
