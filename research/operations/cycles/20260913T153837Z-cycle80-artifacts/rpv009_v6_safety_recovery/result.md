# Result — RPV-009 v6 independent Safety recovery

- Decision: **REJECT**.
- Exact target authenticated: commit/tree/state `f5ae765a5edaeeaec10c274b38750e58f86e2453` / `749fb3d109fce464885666d9192377e43799a528` / `ba6928977becd5f1b0679e3d875200a27324ed8b`.
- Target files: path-to-blob `9/9`; manifest payload identities `8/8`.
- Declared double replay: each `61/61 PASS`; controls `12/12`, attacks `40/40`, parser negatives `8/8`, I/O negative `1/1`; receipts byte-identical with SHA-256 `b9d0c9821e449b8c79b8b679f53d2e42742c8c71c94aad361f3201e6cd7e644b`.
- Fresh controls: `12/12` accepted, false rejects `0`.
- Fresh independent malformed/contradictory cases: `24`; rejected `5`; **unsafe accepted `19`**.
- Blocking findings: `8` (`C80-RPV6-001..008`).
- External calls / operational executions / deployments / provisioning: `0 / 0 / 0 / 0`.

Retained regression success does not override fresh unsafe accepts. All Project Om gates remain unchanged, and Metrology must not start against this rejected exact head.
