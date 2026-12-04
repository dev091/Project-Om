# Cycle 72 readiness-v2 review publication

## Independent results

- Safety runtime `20260913T090421Z-readiness-v2-safety`: **REJECT**. Exact target blobs 5/5 and source manifest 4/4 authenticated; 28/28 requirements and 11/11 mappings challenged through 78 adversarial cases plus 28 controls. Blocker `C72-SAF-001` produced one unsafe accept, one false-positive evidence claim and three contradictions, affecting `EAV2-022` and `B-11`. The packet named an earlier source tuple but not its actual publication commit/tree/state while claiming complete immutable-object evidence.
- Metrology runtime `20260913T090421Z-readiness-v2-metrology`: **PASS_BOUNDED** only for integrity/reproducibility. Exact target 5/5, source manifest 4/4, strict parses 6/6, IDs 28/28, blockers 11/11, negative controls 21/21, real-authority gates 0/28. This cannot override Safety.

Both returned manifests verify 3/3. All artifacts are preserved below distinct paths. A recovery task is queued for a non-self-referential post-publication envelope; the controlling Safety disposition remains REJECT.
