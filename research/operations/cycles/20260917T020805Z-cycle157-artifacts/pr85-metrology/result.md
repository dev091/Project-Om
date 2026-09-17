# Cycle 157 independent Metrology review — PR #85

## Verdict

**PASS_BOUNDED_SOFTWARE_REPRODUCIBILITY** for draft PR #85 at exact head
`6ba684a2df59d1587f26b65d0cba9c9103e6d707`, tree
`2237af31547127b531982388deb0857e13f99258`, base
`68072972ac31f04b8d729bd0414a377467df3a4f`.

This accepts only the tested software reproducibility, immutable profile identity,
loader fail-closed behavior, deterministic roots, typed callback boundaries and
safe-water replay. It is not Safety acceptance, Vishnu or Mahesh acceptance,
source-body authority, scientific capability certification, Phase 1 completion,
promotion, merge approval, deployment approval or physical validation. The
concurrent Safety review and its conclusions were not read.

## Exact target and changed bytes

- GitHub reports PR #85 open, draft and unmerged at the frozen head above: one
  commit, four changed files, 2,568 additions and 15 deletions.
- The GitHub Git commit record bound tree `2237af31...`, parent `68072972...`,
  author/committer, exact timestamp/timezone and a message without terminal LF.
  Reconstructing that raw object produced `6ba684a2...`; local `HEAD`, tree and
  raw commit rehash all matched exactly.
- Exact changed blobs: doc `6594e636...`, source `72250df2...`, profile
  `9b96acb6...`, tests `9228d377...`.
- Tracked and index diffs were zero after all runs. `compileall` created only
  untracked `__pycache__` directories; those were recorded, removed, and final
  porcelain status was empty.

## Pinned UTS #39 profile

The official Unicode endpoint independently showed `confusables.txt` date
2026-08-06 and version 18.0.0. The retained exact body was 763,128 bytes with
SHA-256 `6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92`.
An independent parser found 6,712 source rows and selected every unique
single-code-point source whose complete target was ASCII: 2,269 rows in strict
source order. The generated 30,724 bytes matched the committed profile
byte-for-byte, SHA-256 `722d2d268509b77425a95da411696b0a276821a77810bcd57b2e2ce18f5b92`.

Across each of two fresh runs, 11 mutations challenged length, hash, ASCII,
terminal LF, provenance headers, count, grammar, duplicate sources, scalar
validity and ASCII targets. All 11 failed closed with typed `RuntimeError`s. The
loader takes no caller mapping and performs no runtime network request.

## Exact-head execution evidence

- Environment: CPython 3.12.14, Unicode database 15.0.0, Linux x86_64.
- `python -m compileall -q src`: exit 0.
- Full discovery, `PYTHONHASHSEED=271`: **321/321 PASS**, 28.184 s,
  56,937-byte log, SHA-256 `9d081e9f1f6016f507e13b3df48f2c173940e2dfb7afb52912df7967da14ce71`.
- Full discovery, `PYTHONHASHSEED=991`: **321/321 PASS**, 28.451 s,
  56,937-byte log, SHA-256 `f374d880247d726e53711b8a109ea12dabdeef7ef6e56bcb287c26e9fa2130b6`.
  These are two repetitions of the same 321-test suite, not 642 distinct tests.
- Safe-water ran twice with exits 0 and empty stderr. Each output was 7,424
  bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`,
  and byte-identical to the tracked golden output.

## Reviewer-authored perturbations

The independent probe (SHA-256 `0d36acd64953572efcd961d772132cb51843fe5e0948b7a0c2d5feeefbbc3e6c`)
ran in fresh exact-head processes with seeds 271 and 991. Per run:

- 12 fixed plus 6,683 independently generated one-profile-substitution aliases:
  **6,695/6,695 rejected**, zero unsafe accepts or untyped errors.
- 11 valid Unicode/ASCII controls: zero false rejects, identity drifts or root
  drifts.
- Five hostile scalar/container/key cases: zero callbacks before typed rejection.
- Eleven profile mutations: zero false accepts or untyped errors.
- Root replay: stable 380-byte LF-framed preimage, direct and repeated SHA-256
  `555918f6f1a538b4c8de713470b378b838b0e0dcc815adc384fe473cff2f152a`,
  with no input mutation.
- Deterministic result sections were identical across seeds. Runs took 0.225 and
  0.231 seconds with recorded maximum RSS 23,148 KiB.

## Retained failures and limits

One preliminary same-tree seed-991 suite was interrupted by the command wrapper.
It was retried once and passed. A reviewer path error then truncated that partial
raw log; the exact observed interruption and this evidence defect are explicitly
retained in `pre-exact-seed991-interruption.json`. The final acceptance runs were
subsequently executed twice on the reconstructed exact commit without retry.
An optional `/usr/bin/time` command also failed to start because that binary is
absent; its exit/stderr remain retained. Neither failure changed candidate code.

The host UCD is 15.0.0, so this cannot prove every Unicode-18 runtime interaction.
The official endpoint corroborated the source header, while the exact retained
body was an earlier cycle artifact rather than a second local-network download.
The perturbation matrix is bounded and not exhaustive across multi-code-point
combinations, filesystems, operating systems or Python implementations. Safe-water
remains analytical model output, not a physical experiment.
