# Context snapshot-coherence repair and PR87 evidence recheck

Scope: derived lookup metadata and lead-assistant verification, not research authority.

## Reproduced defect and repair

At operations 90a242a77a324f2aa6253903db90da240037bdca (and its next documentation-only
successor 5f7a3f305b3ee2d3b2d15a3f00cca099230e0884), lookup/index.json declared root
source_commit e55892fca72ef05af8b3af2147afdf084d7796f2, but two source entries retained
574b024a72882ec08d78363d9345898c49fbebfe. The existing preflight correctly classified
this internally inconsistent index as INVALID_INDEX. Valid individual file hashes
did not make the mixed snapshot a valid index. This is a data-publication defect,
not evidence that all GitHub access or Project OM context is unavailable.

The corrected index and all three summaries are the exact generated outputs from
PR87 CI artifact 10479256110, audited against complete source bodies. They all
reference the same verified e55892fca72ef05af8b3af2147afdf084d7796f2 snapshot. Source
hashes were rechecked against the then-current operations tree; canonical ledgers
were not modified. The four derived files are published in one Git tree/commit.

The executable preflight module is unchanged. Offline replay reproduced the exact
published bad index hash, then produced INVALID_INDEX before and READABLE/CURRENT
after. A subsequent simulated source-hash change still gives
READABLE_STALE_INDEX_EXCLUDED. The non-index transport responses in that replay
are explicitly synthetic fixtures; this is NOT a live gh/API preflight run.

Reproduce with a materialized PR87 tree and the corrected index from this receipt:

```
python replay_context_coherence.py /path/to/pr87 /tmp/coherence-output /path/to/corrected/index.json
```

Use the exact preflight Git blob 619a13cef1f69a58f2ab0ea4d476fc3363467861.
The provided script has been executed in this pass. It is a regression replay,
not a security sandbox or production lookup replacement. Future index refreshes
must regenerate and validate the complete index/summary set at one snapshot, then
publish atomically after source-head checks. Never hand-edit only one source
entry while leaving old snapshot identities elsewhere.

## Integration recheck actually performed in this pass

PR87 concurrently supplied the 108-file integration, so its branch was not
replaced and no competing integration PR was opened. Tested code:
294235acce6b89907b4dbf605a4e5ea5b94d7a9f; tree
32747d5d704b9204dc548ef53234b74d1370afbb.

- Downloaded GitHub CI artifact 10479256110. ZIP SHA256 matched
  7826ed6545bef3cc787643798703d8eb72227cc0a178da5f3c53c587c137a0e0.
- Reconstructed candidate tree locally and matched that exact tree hash. This is
  a complete working-tree reconstruction, not a full historical clone.
- A second lead-authored layout check confirmed all 417 PR86 blobs unchanged,
  all 108 selected entries byte/hash/mode exact, and only four declared support
  additions. Selected payload is 521,919 bytes.
- Read both full CI logs: 532 unique tests per run; unqualified OK, matching log
  hashes d5b33cc95b85a6ba12f88bae659162c16c21437f22af151ad78860997034c54e
  and f31a3ed0bec1f7a40fcad4bf2d5aa22ded7867425c30d0a1ccaecce009aac198.
- Actual local targeted execution: 81/81 source-mapping and context tests passed
  on Python 3.13.5. This does not substitute for the full Python 3.12.14 CI run.
- All three complete context source files passed size/Git hash/SHA256/strict JSON
  checks; summaries regenerated consistently.
- CI water outputs are byte-identical to the 7,424-byte tracked golden. Mapping
  readiness is 4 accepted identity mappings, 0 authenticated external bodies,
  0 promotions. These are not physical water production or scientific acceptance.

Automated checks and a second lead-authored algorithm are not independent
Safety/Metrology reviews. Those new exact-head reviews remain required. No main
merge, permission change, schedule change, physical actuation or ledger rewrite.
