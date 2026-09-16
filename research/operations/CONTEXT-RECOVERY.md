# Project OM context recovery

## Follow-up: executable repair and complete-body verification

Start with [lookup/README.md](lookup/README.md) and [lookup/index.json](lookup/index.json).
The earlier partial-body limitation documented below has now been resolved for
source snapshot `f911a2ec7468a6021c3f7189a9ef25769708c984`: all three complete
state files (9,259,328 bytes total) passed Git-hash, SHA-256 and strict-JSON checks.
The new reader has 33 passing unit tests; final isolated validation and Core CI
both passed. See [lookup/VALIDATION.md](lookup/VALIDATION.md).

The index is snapshot-bound, not an automatically refreshed live-status record.
Compare source blob IDs before using it for current status. The code is a
standalone operational helper; main and the scientific trust path are unchanged.
The original connector limitation remains; the executable Git-backed path avoids
it. The original diagnostic below is retained as history, not a new test result.

Verified lookup diagnostic: 2026-09-15, America/New_York.
Scope: context retrieval and navigation only; not a scientific acceptance or runtime-health certificate.

## Project identity — read this first

Canonical repository: `dev091/Project-Om`.
Project OM investigates how quantum physics, AI and the physical sciences can translate human intent into scientifically grounded pathways for creating actual physical things. It is not merely an app/code generator. Brahma handles creation reasoning, multiscale decomposition, candidate pathways and resource/feasibility analysis. Vishnu handles verification, stability and recovery. Mahesh handles safety, containment, shutdown and fail-safe behavior. Biology is activated when the target requires it.

The long-term physical goal is distinct from the current computational research foundation. A plan, research contract, simulation or passing software test does not demonstrate physical creation. 104 defined Council roles do not establish 104 running model processes. An enabled schedule is not evidence of execution.

## Small entry points and freshness

Read this file and `research/operations/README.md` on `om-research-operations` before attempting multi-megabyte ledgers. Read `README.md`, `research/SIX-MONTH-EXECUTION-PLAN.md` and `validation/phase1-status.md` on `main` for the accepted baseline. Resolve both branch refs on every current-status request; pin each subsequent read to the returned commit. Inspect current PR heads and the relevant dated cycle/checkpoint separately. A draft PR is not accepted main; a checkpoint is not a live worker heartbeat.

This recovery file is a navigation aid, not a replacement for task ledgers. It does not select a new authoritative ledger or overwrite scientific decisions. Multiple files named `state.json`, `current-state.json` and `execution-state.json` exist; do not assume the first readable filename is the newest authority. Follow dated checkpoint/ownership records and disclose conflicts.

Snapshot checked during this diagnostic:
- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- operations, before adding this recovery note: `23690a59a71eb7e4f64f43ad526217e3787f8bf0`.
- main Phase 1 file states `IN PROGRESS`. This is a document read, not a fresh test-suite certification.
- Current agent uptime and scheduler enabled/disabled state were not audited in this diagnostic.

## Reproduced retrieval problem

At the pinned operations commit, directory metadata reported:
- `execution-state.json`: 2,515,521 bytes; Git blob `61f760bc9b16e8c52e7258d3f323425055825dfd`.
- `current-state.json`: 3,234,561 bytes.
- `state.json`: 3,499,731 bytes.
- operations `README.md`: 4,146 bytes before the recovery link.

`GitHub.fetch_file` for `execution-state.json`, including lines 1–8, returned `content=""` with the nonempty file's blob SHA. The same tool returned the small README successfully, including a line-range read. A distinct `GitHub.fetch` Contents-URL route returned actual execution-state text for the same path and commit. Its initial display was truncated; retrieving an excerpt does not verify the entire JSON or establish the newest task state.

A direct personal-context search also returned Project OM identity and context. The broad repeated earlier phrase “lookup failed” is not, by itself, an identified service error. This test establishes a file-read problem, not that every earlier voice/chat failure had that cause.

GitHub documents that Contents requests for 1–100 MB files have restricted media-type support and can expose empty content in object responses. The observed size-dependent behavior is consistent with that limitation. The connector's internal implementation and the earlier voice-session logs were not inspected, so an internal root cause or historical causal chain is not certified.

Official reference: https://docs.github.com/en/rest/repos/contents#get-repository-content

## Recovery procedure

1. Use the already-known project identity and visible conversation to answer purpose questions. Do not declare all context lost because one retrieval failed.
2. Test personal-context search and repository access separately. Record which tool/path/ref failed and the actual response; never substitute a generic claim for a tool result.
3. Start with this compact recovery note and the small source documents above. For current work, retrieve the specific dated checkpoint/result needed rather than loading the full ledger into every chat.
4. A blank body for a metadata-confirmed nonempty file is `BODY_UNAVAILABLE_FROM_READER`, not an empty project and not an authentication verdict. Inspect size/path/SHA first.
5. Use an available supported alternate reader for that exact pinned path: the connected `GitHub.fetch` Contents-URL route returned content in this diagnostic. If it returns a response resource, search/read bounded relevant sections. Raw/blob routes are candidates only when exposed and permitted; do not claim they worked without testing. Do not repeat an unchanged failed read indefinitely.
6. Keep partial reads labelled partial. Full-ledger parsing, byte-count checks and integrity verification require the complete body. A returned SHA is provenance metadata, not independent validation of unreceived bytes.
7. If the service requests authorization/reconnection, stop at that barrier. Do not bypass it, expose temporary download tokens, change permissions, or request a GPU to solve an unproven access problem.
8. If all authorized paths fail, retain the verified project identity and last-known checkpoint with an explicit freshness limit. Report the exact outstanding blocker rather than inventing new progress.

## Limits of this repair

This is a durable repository-level recovery entry point and a tested alternate retrieval procedure. It does not modify ChatGPT's internal memory service or voice runtime, deploy an agent host, restart research schedules, change model capacity, alter production code, or guarantee future service uptime. No Phase 1 acceptance, scientific capability or physical execution is granted here.
