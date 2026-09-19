# Workbench indirect-import closure recovery (Cycle 161)

This separately versioned candidate descends from the rejected PR #91 exact
head `fea66de3bedf74352c2022ae8ba07b7658994c19`, tree
`d0c180172b4e795ca59020efaebf9bb1ffeb8049`. It does not amend or relabel
that rejection.

## Reproduced defect

Before repair, the committed worker form
`from importlib import import_module as load; load("examples.helper")`
allowed `examples/helper.py` to be omitted from the authenticated execution
manifest. After the omitted helper was mutated, reauthentication still passed
and execution printed `TAMPERED_UNLISTED_HELPER`. The retained Cycle 160 log has
SHA-256 `93b14f0a8876df1cc210b8cf43e72a06119f4862e632d49458dd79480f27ba70`;
the fresh Cycle 161 reproduction log has SHA-256
`c923b118d6c2a955e6c66c5b370cc1c0847dd6674d79b7493c09bee6cca48116`.

## Bounded repair

Protected execution now admits ordinary static imports for recursive exact-byte
closure derivation, but rejects reflective import mechanisms before authority
mint. The rejection profile covers `importlib` and `builtins` imports under any
alias, aliases assigned from import attributes, direct `__import__`, reflective
aliases, computed/called `getattr` dispatch and uncertain alias propagation.
Both the execution-source and evaluation authority manifests bind the repaired
source blob.

Implementation commit `d438f6af40a77c7c53ecf6cde00d3df8eab57a83`
has tree `3a295cdf68de6e76b085ba0ce0b8a0992331ab1c`. Its changed blobs are:

| Path | Git blob |
| --- | --- |
| `src/council/execution_authority.py` | `e06a4126a1af9c229ac85d874b818113ff1f2c31` |
| `tests/test_cycle161_dynamic_import_closure.py` | `12f1bc6187bf2a01a10cbe16774767070716971c` |
| `research/operations/execution-source-authority.json` | `57828573411c6a71de302eb49bd3009b430140ab` |
| `research/operations/evaluation-authority.json` | `8296b6b6bd00e5ba88192ac6514426f0b57c7931` |
| `.github/workflows/pr2-workbench-recovery-ci.yml` | `85eb4fc0c11a783f35f330993b66ea7d07d15c75` |

## Verification

- new plus retained focused controls: 72/72 PASS under seed 17 and 72/72
  PASS under seed 8675309;
- full repository discovery: 158/158 PASS under seed 17 and 158/158 PASS
  under seed 8675309;
- `python -m compileall -q src examples tests`: PASS;
- every alias/computed regression rejects before protected execution and has
  zero marker output;
- benign static-import closure and execution remain positive controls.

One pre-commit full-suite attempt failed closed because authenticated source
bytes had changed without a matching committed repository authority. The
authority was regenerated and the two clean full runs above passed. No test was
removed, skipped or weakened. Exact final-head CI remains mandatory and is
reported on the draft PR after decoded-log inspection.

## Limits

This is a conservative trusted-code AST/dependency profile and logical process
separation, not an untrusted-code sandbox. It does not certify scientific or
institutional capability, promote a candidate, merge `main`, complete Phase 1,
approve Vishnu/Mahesh, deploy anything, update model weights or perform physical
execution. Fresh independent Safety and Metrology review are still required.
