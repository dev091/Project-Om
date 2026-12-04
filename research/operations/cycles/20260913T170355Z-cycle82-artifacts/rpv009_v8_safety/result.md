# Result — RPV-009 v8 independent Safety

`REJECT`

- Exact target authentication: commit/state `PASS`; path identities `10/10`; manifest payloads `9/9`.
- Retained replay: `98/98 PASS` twice, byte-identical SHA-256 `faf463c5b6a9b8d16da582f3e1239ebdf79817a75dc81d04302044684985927a`.
- Fresh attacks: `56/61` rejected; `5` unsafe accepts.
- Valid controls: `6/6` accepted; false rejects `0`.
- Blockers: `3` — intermediate-parent symlink following, root check/use substitution, and leaked root directory descriptors.
- Operational/external/deployment/provisioning actions: `0/0/0/0`.

The v8 packet, relation, scalar-type, Unicode, and canonical-byte fixes passed this bounded review. The filesystem failures prevent `PASS_BOUNDED`; Metrology must not start on this candidate.
