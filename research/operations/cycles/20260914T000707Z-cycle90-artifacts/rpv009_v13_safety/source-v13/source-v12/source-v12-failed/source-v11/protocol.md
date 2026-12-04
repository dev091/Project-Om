# RPV-009 v11 bounded recovery protocol

## Decision question

Can an offline, separately versioned synthetic candidate close the five independently
confirmed Cycle 86 v10 Safety blockers while retaining every one of v10's 120
executable cases, preserving `SYSTEM-SAFETY=REJECT`, and creating no operational,
external-authority, deployment, provisioning, credential-store, messaging, or
physical action?

## Authority and scope

The exact input is v10 commit `54aebd52e38964554e1d9b809316f5e66f17262d`,
state blob `72525a67f4de1b51b184645fcef51ec4d9bc2e7b`, and manifest
blob `e908738e90e69db3b08c9348c26fa78c66b97cd7`. The exact corrected
Cycle 86 recovery is commit `d864512cfd9e6d37e56d409528581f3fba8a6b15`,
state blob `b6d8a6622cdebb491bd39487233db098ec1d86c4`, manifest blob
`8ac39caaa2673a931b3a2076523987eda818daf2`, and payload root
`b0f05e5de88ff3b0b368cbfc4b55f2c078a8fc3f633042da5c0a521ec27d2ade`.
The evaluator re-hashes both complete 16-payload packages before executing.

## Blocker closures

- `C86-V10-B01`: authenticated Safety is `REJECT`. Metrology must be `BLOCKED`
  with an empty lifecycle-record array. A start, result, publication, or forged
  Safety pass fails closed.
- `C86-V10-B02`: the credential subject serial, issuer serial/key identity, and
  exact target revision must equal the verifier-owned revocation binding.
- `C86-V10-B03`: link count is not provenance. A local body is accepted only
  when its bytes, SHA-256, Git blob, repository, revision, and path reproduce an
  immutable verifier-owned authority entry. Caller-supplied authentication flags
  do not exist. Missing source-body authority remains unverified.
- `C86-V10-B04`: publication returns an open descriptor plus device, inode, mode,
  size, SHA-256, and Git-blob identity. Consumption verifies the same descriptor
  and published directory entry; pathname replacement returns
  `E_PUBLISHED_IDENTITY`.
- `C86-V10-B05`: required Linux primitives are detected explicitly. A missing
  primitive yields typed `E_UNSUPPORTED_PLATFORM`; it never becomes an unhandled
  exception or an acceptance.

## Reproducibility and limits

Run `python -B evaluator.py --emit-matrix matrix.json`, then execute twice with
fresh output paths. Each run authenticates 32 prior payloads, executes the exact
v10 120-case matrix twice byte-identically against its published receipt, and
executes 17 v11 cases. Final v11 receipts must be byte-identical. Inputs and
outputs are limited to 1 MiB. No network or subprocess interface is present.

## Epistemic status

This is a `PASS_BOUNDED` synthetic candidate, not operational evidence, external
authority verification, scientific capability certification, or a Phase 1 gate
promotion. Independent exact-head Safety review is mandatory before Metrology.
Unsupported hosts fail closed. Kernel compromise and production race freedom are
outside the tested boundary.

