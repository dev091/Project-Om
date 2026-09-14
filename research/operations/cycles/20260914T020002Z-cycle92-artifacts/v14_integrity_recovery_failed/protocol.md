# Cycle92 binary-safe republication protocol

Decision boundary: no GitHub write is permitted unless every manifest-declared Git
blob object exists and its byte size is independently available from GitHub metadata.
The Git Data tree must reference existing blob SHAs directly; binary content must
never pass through UTF-8 text or the Contents API.

The frozen v14 tree authenticates 14 of 16 payload identities. Its two archive paths
contain different blobs and sizes than the signed manifest. Direct Git Blobs API
lookups for the two manifest-declared archive SHAs returned 404. Therefore the plan
is structurally complete but deliberately non-executable.

Recovery requires obtaining the exact original archive bytes from an authenticated,
immutable source; recomputing their SHA-256 and Git blob IDs locally; creating the
objects through a binary-safe API; rechecking server-reported object sizes; and only
then flipping the all-object precondition in a separately versioned plan. Substituting
the larger blobs currently in v14 would change the declared identities and is not a
repair of this manifest.

This package does not authenticate the scientific contents of the archives, does not
close RPV-009, does not authorize Safety or Metrology, and does not change any Phase 1
gate.
