# Project OM — start here

Repository: `dev091/Project-Om`.
This root file is a navigation alias, not a live status record or a new research ledger.

## Capability check — BEFORE a context lookup

Documentation checked on 2026-09-16 (America/New_York): OpenAI's Apps help page
states that Voice mode does not support apps. Its ChatGPT Voice page separately
states that Live does not initially support connected apps or plugins and cannot
currently find or add files from the ChatGPT Library. These are interface
capability limits, not evidence of a GitHub outage or a damaged repository.
Actual exposed tools and returned results determine what this session can do.
Do not assume every voice experience has identical capabilities forever.

Official references:
- https://help.openai.com/en/articles/11487775-connectors-in-chatgpt
- https://help.openai.com/en/articles/20001274

1. Check whether the current session exposes the connected GitHub actions. When
   available, discover and invoke them; do not claim the repository is unavailable
   from memory or from an unrelated personal-context search failure.
2. If the required action is absent in the current interface, report
   `CAPABILITY_UNAVAILABLE`. Do not pretend to execute a lookup, announce an
   unobserved failure, or repeatedly retry an unavailable action. Continue with
   already-visible verified context, explicitly labelled with its checkpoint.
   Use a tool-enabled text conversation for new GitHub reads and writes. Moving
   to that interface is not a code repair of the Voice runtime.
3. If a real action returns an authorization/reconnection requirement, stop at
   that barrier. Do not bypass permissions, request secrets in chat, or change
   credentials to disguise the error.
4. If an available file reader returns blank content for a nonempty file,
   distinguish `BODY_UNAVAILABLE_FROM_READER` from a missing path, an auth error,
   or an unavailable tool. Follow the validated large-file route below.
5. Record the actual tool, repository, path/ref, response classification, and
   successful alternative. Never replace a successful GitHub read with the
   unsupported blanket statement "lookup failed".

A repository document or Python helper cannot enable an unavailable ChatGPT
Voice app/plugin capability. Do not claim this navigation change repaired
OpenAI's internal service or guarantees future uptime.

## Verified entry points

On `om-research-operations`, read:

1. [Full context recovery](research/operations/CONTEXT-RECOVERY.md)
2. [Validated large-file reader and freshness rules](research/operations/lookup/README.md)
3. [Snapshot index](research/operations/lookup/index.json), only after checking freshness.

On `main`, read `README.md`, `research/SIX-MONTH-EXECUTION-PLAN.md`, and
`validation/phase1-status.md`. Resolve both branch refs and pin subsequent reads
to their exact commits when reporting current progress. Read current PR heads and
the specific dated operations checkpoint separately from accepted main.

## Project purpose

Project OM combines quantum physics, AI and physical sciences to investigate
scientifically grounded, controlled physical creation pathways. Brahma handles
creation reasoning and simulation; Vishnu verification and preservation; Mahesh
safety and control. The computational foundation is not a demonstration of
physical fabrication or arbitrary matter creation.

## Avoid repeating a failed lookup

- Start with this exact repository identity through the connected GitHub tool.
- The full recovery document is under `research/operations/`; do not confuse a
  wrong-path 404 with lost context or a broken GitHub connection.
- Nonempty metadata plus blank content means a body-read failure, not empty data.
- Use the documented complete-blob reader for large files. Do not certify a
  truncated body, or call a snapshot index live without verifying source hashes.
- Report the actual failed tool/path/ref and error. Do not repeat an unchanged
  failed read indefinitely or replace a successful repository read with a
  generic memory-lookup failure.

## Review handoff is not approval

For a candidate PR, fetch its current exact head, CI conclusion, submitted
reviews, and requested reviewers separately. A green CI run is not independent
Safety/Metrology acceptance. An empty review/request list does not establish an
active reviewer or a self-running approval process. Role definitions are not
GitHub reviewer identities. Do not invent assignments or complete review tasks
on behalf of nonexistent independent workers. Keep missing evidence explicit;
link any real handoff to the exact tested commit and preserve prior rejections.

### Current repair candidate — recorded September 16, 2026 ET

Read [the compact PR82 review handoff](research/operations/checkpoints/pr82-review-handoff.json)
and [tracking issue #83](https://github.com/dev091/Project-Om/issues/83) before
selecting the queued Cycle155 filename-repair task. PR81 already contains the
repair; PR82 inherits it and adds repeat-run CI. Reconcile through the existing
lifecycle before duplicating implementation; do not silently complete an
unexecuted role task or change a historical rejection.

The handoff pins head `68072972ac31f04b8d729bd0414a377467df3a4f` and records
verified CI separately from independent review. Re-fetch the candidate head,
base, tree, submitted reviews and current operations records before using it.
At this checkpoint both independent review tasks are **not started/unassigned**.
A newer disposition or changed head invalidates this snapshot. This navigation
change does not update the scheduler or replace canonical ledgers.

This entry point does not change connector internals, agent schedules, canonical
ledgers, scientific acceptance, authority, deployment, or main. Research roles,
past run receipts and successful software tests do not certify live 24/7 workers.
