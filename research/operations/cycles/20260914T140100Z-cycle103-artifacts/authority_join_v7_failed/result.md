# Authority Join v7 — Failed Acceptance Evidence

**Verdict:** `FAIL_PRESERVED_POLICY_CONTRADICTION_NO_CANDIDATE`

The eight Cycle101 implementation surfaces close locally, but the unchanged 486-case acceptance contract cannot pass without weakening either historical expectations or the newer Cycle102 portability policy. No branch, draft PR, independent Safety review, Metrology review, source-body publication, or gate promotion was created.

## Exact execution

- Aggregate: 486 cases × 2 = 972 executions.
- Both runs: 482/486 matched; unsafe accepts / false rejects / untyped errors / FD delta = 0 / 4 / 0 / 0.
- Receipts byte-identical: yes; SHA-256 `bb653ab857f2cb4b898b9a4867dc54c4c1f2c91e07c23c22a6be8dccc3c5e0bb`; 145,479 stdout bytes and 0 stderr bytes per run; both within 30 s / 262,144 / 65,536 limits.
- Components per run: core 220/220; prior92 92/92; retained fresh67 65/67; retained fresh31 29/31; Cycle101 fresh52 52/52; new v7 regressions 24/24.

## Immutable policy contradictions

- `C103-MATRIX-POLICY-001`: `cycle99_fresh_v4_retained::FRESH-CTRL-006-NONDRIVE-COLON` — retained PASS for `dir:part/fixture.json`; v7 requires colon rejection.
- `C103-MATRIX-POLICY-002`: `cycle99_fresh_v4_retained::FRESH-CTRL-007-DIGIT-COLON` — retained PASS for `1:/fixture.json`; v7 requires colon rejection.
- `C103-MATRIX-POLICY-003`: `cycle100_fresh_v5_retained::FRESH-PATH-CTRL-003-C1-NEL` — retained PASS for C1 NEL; v7 requires Unicode-unsafe rejection.
- `C103-MATRIX-POLICY-004`: `cycle100_fresh_v5_retained::FRESH-PATH-CTRL-004-BIDI-RLO` — retained PASS for bidi RLO; v7 requires Unicode-unsafe rejection.
- Immutable matrix blobs: fresh67 `daf968ff8d725c94827ee531412b91887c48fb6b`; fresh31 `0aa5601ac7642006c45158361e37cf0c063d237e`.

## Next remediation

Create a separately versioned matrix-policy migration. Preserve historical matrices verbatim; do not silently rewrite them. Record an explicit supersession decision and replacement expectations, then require fresh independent Safety review before rebuilding v7. Metrology remains blocked.

Phase 1 remains `IN_PROGRESS`; accepted mappings/authenticated bodies/publishable bodies are 0/4; raw publication and gate promotions are 0.
