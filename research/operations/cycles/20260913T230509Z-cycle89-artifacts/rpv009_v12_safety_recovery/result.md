# RPV-009 v12 recovery-1 independent Safety result

Decision: **REJECT**

- Exact fixed target authenticated: 95/95 manifest payloads, manifest, and two byte-identical receipts; 98/98 files total. Manifest SHA-256 is `8649728b71a13fe9fa839f860219f43cac2715bb552904cc8eb0a4cbf7f6a418`, Git blob `e0678da23ca47259608736f7f2106b53c8db8883`.
- Declared execution independently replayed twice and matched both published replays byte-for-byte: fresh 23/23, retained v10 120/120 x2, retained v11 17/17 x2; 7,926 bytes and SHA-256 `5898c1d76546b43ae6ed3d7f22cc78f023ad6963176059885799d7b83c81b1bc` each.
- Fresh bounded matrix: 21/26 passed; 15 malformed-record cases and 11 valid controls. Five attacks were not safely handled; valid-control false rejects were 0.
- `C89-SAF-001`: a manifest artifact missing `sha256` was accepted.
- `C89-SAF-002`: boolean `bytes: true` was accepted as integer byte count 1.
- `C89-SAF-003`: duplicate `relative_path` rows were accepted.
- `C89-SAF-004`: a declared payload root inconsistent with the computed identity list was accepted when it matched the passed expected string.
- `C89-SAF-005`: a malformed three-element capability tuple escaped as untyped `ValueError` instead of typed `E_CAPABILITY_SCHEMA`.
- Symlink, hardlink, directory and FIFO sources rejected; RuntimeError/OSError capability probes produced typed `E_UNSUPPORTED_PLATFORM`; 64 CDLL and 32 write cleanup checks held descriptor counts; immutable identity controls and contradictory Safety/Metrology/revocation packet checks passed.
- The two review executions produced byte-identical `fresh-review.json` at SHA-256 `dd5c57dce1bc5934dd25da5c05612e14222f12971613b8b12d55cfe3ff415fa5`.

The earlier same-target Safety runtime remains failed-preserved with 0 tests/findings and supplies no conclusion. Historical Cycle 88 rejection and failed-v12 artifacts are unchanged. This review is offline synthetic QA only: no external authority, source body, deployment, credential, operational system or physical process was exercised.

RPV-009 remains `OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu and freeze remain `REJECTED`; Phase 1 remains `IN_PROGRESS`; Mahesh remains `DIGITAL_ONLY`; source bodies remain 0/4 verified. Metrology must not start on this rejected head. Next task is a separately versioned remediation of all five blockers followed by fresh exact-head Safety review.
