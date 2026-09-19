# Cycle 112 PR #38 implementer payload-root contract

## Verdict

`PASS_BOUNDED_EVIDENCE_METADATA_ROOT_REPRODUCIBILITY`

The Cycle 110 implementer package's five payload identities and claimed aggregate
root are now independently reproducible under the explicit versioned algorithm
`project-om.payload-root.compact-json-array-lf.sha256.v1`. The recomputed SHA-256
is exactly `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`.
This closes the Cycle 111 implementer root-documentation gap without changing any
workbench, evaluator, worker, ledger, CAS, holdout, or promotion semantics.

## Bound source and algorithm

- Source PR #38 evidence head: `fbb2e4119f2efa069f09b877cea67347dc172697`.
- Unchanged code candidate/tree: `236a7579f7bafbc3c0a4fa89313c1b289fda78f0` /
  `d44e1a57ee636a13e3743e604af60e1a96c0f350`.
- Cycle 111 review evidence: `a3457e8402ac02c3e0459b4b3850a6ac096a7f14`.
- Original manifest copy is byte-exact: Git blob
  `76c54a7b844e1e1d6fe3f8b7527cd5bf8621e988`, SHA-256
  `2b3102ea6ff0e02ab09f0ae9881278c37bb042a774b33d7452d1befb16b3053b`,
  2,106 bytes.

Eligible entries are exactly `manifest.payloads`; the manifest itself is excluded.
Each entry is strictly typed and emitted with keys `path`, `git_blob_sha`, `sha256`,
and `size_bytes` in that order. Paths must already be canonical relative POSIX paths
and are sorted by UTF-8 bytes. The array uses compact JSON separators, UTF-8, no
ASCII escaping, and one terminal LF. The historical algorithm used an explicitly
declared zero-byte domain tag. The canonical preimage is 1,277 bytes.

## Execution evidence

- Compile: PASS.
- Exact CLI recomputation: 5/5 payloads, claimed root exact.
- Targeted tests: **6/6 twice** (12 executions), including order invariance and
  malformed entry/path/digest/size rejection; unexpected failures/drift **0/0**.
- Full unchanged repository gate: **147/147 PASS**.

Two setup/development failures are retained. The initial run executed zero tests
because the exact code-candidate checkout predates the evidence manifest; the
published manifest was then copied byte-for-byte and its Git blob verified. The
next run was 5/6: its independently guessed preimage-length expectation was 1,166
while the emitted canonical preimage was 1,277. The root digest already matched.
The expectation was corrected to the measured preimage length; the algorithm and
claimed root were not changed.

## Limits

This is evidence metadata and a bounded recomputation utility, not an untrusted-code
sandbox, scientific/institutional capability certification, deployment, model-weight
training, authority consumption, champion promotion, or Phase 1 gate promotion.
