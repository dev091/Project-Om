# Project OM — validated context reader

Operational entry point: `research/operations/lookup/index.json` on `om-research-operations`.
Read the index first, then the named small `*.summary.json` file. These are derived
navigation records, not replacement research ledgers and not liveness certificates.

## Capability-first and executable preflight

Start with root `CONTEXT-RECOVERY.md`: discover and invoke the connected GitHub
tools when available. An unavailable Voice app capability is not a repository
outage, and a successful GitHub read must not be replaced with a generic memory
lookup failure. This repository cannot enable missing ChatGPT capabilities.

The executable `tools/om_context_preflight.py` is on PR #66's code branch,
`fix/context-reader-20260915`; verified code head
`91181cfbdc9415b8f9611ee98123b4eebc8a13f0`. It is not yet merged into main or
copied to this operations directory. From that authorized checkout, run:

```sh
python3 tools/om_context_preflight.py --pr 81
```

It pins refs, verifies small-document bytes, compares current ledger metadata to
the index without downloading ledger bodies, and reads exact-head PR/CI state.
It reports specific capability/auth/read errors and caps transient retries.
`READABLE_STALE_INDEX_EXCLUDED` means the repository is readable but the old index
must not be treated as current; use the full reader below. CI success never
implies independent Safety/Metrology acceptance.

[Executed live preflight, test results and boundaries](PREFLIGHT-VALIDATION-20260916.md).
This is an executable CI/manual check, not a continuously hosted service or an
automatic hook into every ChatGPT conversation.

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
   by publication. Rebuild from an authenticated Git checkout using the commands
   below whenever canonical sources change. No recurring schedule was added.
4. These ledgers contain different histories. Do not report the first readable
   `execution-state.json` as the newest research. Follow governed dated checkpoints
   for task authority; this repair does not reassign canonical write authority or
   declare older histories invalid.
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
for full bodies, use the validated artifact or the read-only CI path in PR #66.
The upgraded CI resolves the operations branch once, pins its immutable commit,
checks that the live preflight agrees, then validates complete source bodies.
Its original fixed-snapshot validation remains historical evidence, not current
state. See the preflight receipt above for the exact tested workflow version.

Queries use JSON Pointers and explicit pagination. Responses are capped at 16 KiB;
oversize selections return a typed error requiring a deeper pointer or smaller
page. A partial page is labelled partial, with total count and next offset.
The complete input must pass integrity validation before even one page is served.
The supported source-size bound is 16 MiB per file, not unlimited size.

## Boundaries

See `VALIDATION.md` for the original reader verification and the dated preflight
receipt for its later extension. This repairs Project OM's reading path, not
ChatGPT/GitHub connector internals. It does not finish Phase 1, prove live agents,
upgrade a model, or authorize physical execution. PR #66 remains separate from
scientific-verifier acceptance. No main merge, scientific-record rewrite or new
recurring schedule occurred as part of this extension.
