# Project OM — validated context reader

Operational entry point: `research/operations/lookup/index.json` on `om-research-operations`.
Read the index first, then the named small `*.summary.json` file. These are derived
navigation records, not replacement research ledgers and not liveness certificates.

## What is fixed

The normal connector reader returned an empty body for nonempty multi-megabyte
JSON. The executable reader avoids that Contents API route: it reads complete,
immutable Git blobs and verifies byte count, Git blob identity, UTF-8 and strict
JSON before providing bounded output. It rejects duplicate keys, invalid suffixes,
NaN/infinite values, truncation, stale indexes and missing paths. A failed read is
reported as a specific error rather than "project context lost".

`reader.py` is a byte-identical operational copy of `tools/om_context_reader.py`
from PR #66, code commit `5d8b95deee3e54fe684188f0650a82f352781fda`.
Git blob: `8187a061968e0ab8b1e96a1bc5559185fdda00af`.
The code has no model/API dependency and never writes canonical ledgers.

## Freshness before a current-status answer

1. Resolve current `main` and `om-research-operations` commit refs.
2. Compare the three canonical file blob IDs at that operations commit with this
   index. An unrelated commit with identical blobs does not invalidate the data;
   any changed blob requires rebuilding the affected snapshot. Use `assert_fresh`
   with the current, Git-derived map. Never use missing metadata as independence
   or proof that an index is current.
3. The index records the exact source commit. It is not automatically refreshed
   by this publication. Rebuild from an authenticated Git checkout using the
   commands below whenever the canonical sources change. No schedule was changed.
4. These ledgers contain different histories. At the validated snapshot their
   `updated_at` values are Sept 12, Sept 15 and Sept 16 UTC respectively. Do not
   report the first readable `execution-state.json` as the newest research.
   Follow governed dated checkpoints for task authority; this repair does not
   reassign canonical write authority or declare older histories invalid.
5. Use `main/README.md` for purpose, `validation/phase1-status.md` for the recorded
   accepted-baseline status, and current PR/CI evidence for unmerged build work.

## Full read and bounded queries

From a Git checkout with the required exact source commit available:

```sh
python3 research/operations/lookup/reader.py --repo . --ref <40-character-source-commit> --output /tmp/om-context-audit
python3 research/operations/lookup/reader.py --repo . --ref <40-character-source-commit> --path research/operations/state.json --pointer /roster --offset 0 --limit 1
```

Fetch the exact commit through the already-authorized Git remote if necessary.
The reader itself does not provision credentials or download through private
links. A chat-only session can read the compact index and summaries directly;
for full bodies, use the attached validated artifact or the read-only CI path in
PR #66. Its current workflow deliberately audits a pinned snapshot, not a silently
moving branch. Future code/CI changes require their own validation.

Queries use JSON Pointers and explicit pagination. Responses are capped at 16 KiB;
oversize selections return a typed error requiring a deeper pointer or smaller
page. A partial page is labelled partial, with total count and next offset.
The complete input must pass integrity validation before even one page is served.
The supported source-size bound is 16 MiB per file, not unlimited size.

## Boundaries

See `VALIDATION.md`. This repairs Project OM's reading path, not ChatGPT/GitHub
connector internals. It does not finish Phase 1, prove live agents, upgrade a
model, or authorize physical execution. PR #66 remains separate from scientific
verifier PR #64. No main merge, scientific-record rewrite or schedule change.
