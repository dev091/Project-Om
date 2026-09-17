# Cycle156 independent Metrology review — PR #82

## Verdict

**BOUNDED PASS** for software reproducibility of exact draft PR #82 head
`68072972ac31f04b8d729bd0414a377467df3a4f`. This accepts only the tested
source-identity, deterministic-root, typed-boundary and safe-water replay scope.
It is not scientific capability certification, Safety acceptance, authority,
promotion, merge approval, or physical validation.

Reviewer assignment: `metrology_verification::reproducibility_reviewer` (P1-M01).
Safety output was not read or used.

## Exact target provenance

- Repository: `dev091/Project-Om`; draft PR #82.
- GitHub-published head: `68072972ac31f04b8d729bd0414a377467df3a4f`.
- GitHub-published tree: `a1b2c212fdbce122350bda51d00325efa02bd30e`.
- Isolated path: `cycle156_metrology_68072972_exact`.
- Local `HEAD`, `HEAD^{tree}`, and re-hashed raw commit object exactly reproduce
  those identities. Tracked and cached diffs both exited 0 after execution.
- Six stacked changed blobs were independently matched: workflow `08937ed7...`,
  repair note `8bec0253...`, source `aac312b7...`, case-closure test `32329fcc...`,
  v9 test `ae4d849c...`, and v10 test `90fc0cbc...`.
- Environment: CPython 3.12.14, Unicode database 15.0.0.

## Fresh execution evidence

- `python -m compileall -q src`: exit 0.
- Full discovery, `PYTHONHASHSEED=0`: **314/314 PASS**, exit 0, 55,739-byte
  log, SHA-256 `3b7a8104e097a42dbafdd14a261881ebcad7806e5959bb87bd8a2d842511ef0a`.
- Full discovery, `PYTHONHASHSEED=1`: **314/314 PASS**, exit 0, 55,739-byte
  log, SHA-256 `6e6a1bc767802896641030ec5c0ae887ff1312963617e85e487ba80a999639b9`.
  Counts are two repetitions of the same 314-test suite, not 628 distinct tests.
- Safe-water analytical command ran twice: exits 0, empty stderr, 7,424 bytes
  each, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`;
  both are byte-identical to the tracked golden output.

## Independent perturbations

The reviewer-authored probe SHA-256 is
`8b148e945bfbd6211a217f173186f5f22eea980fd73c1511c9493a2772e91454`.
It ran in fresh processes with hash seeds 271 and 991. Per run:

- 17 invalid compatibility/case/nesting/default-ignorable paths: **0 unsafe
  accepts**, 0 untyped errors.
- 10 valid controls: **0 false rejects**, 0 identity drifts.
- 5 hostile subclass/container/key cases: **0 premature-callback cases**, 0
  untyped rejects.
- Root replay: stable 378-byte preimage and SHA-256
  `eaae548d0f6321b8531c1b3d00bd34a79b794d5d5bc0d60643beae461c1611b9`;
  direct hash, LF framing, repeated result, and input non-mutation all passed.

The first probe invocation failed before import because the external probe path
did not inherit the checkout on `sys.path`. That failed attempt is retained in
the stderr hashes. After diagnosis, the single retry declared `PYTHONPATH=.` and
passed under both seeds; no candidate code changed.

## Boundaries

The fresh matrix is bounded and cannot prove exhaustiveness across all Unicode
versions, operating systems, filesystems, Python implementations, or hostile
objects. The safe-water output is deterministic analytical model output, not a
physical result. PR #82 remains draft/unmerged and still requires separate Safety
review plus the repository's remaining governed gates.
