# Cycle92 publication-integrity recovery result

Decision: **FAIL_CLOSED_MISSING_REQUIRED_GIT_OBJECTS**.

The v14 manifest and Cycle91 failure manifest were fetched by their frozen Git blob
identities and parsed as strict JSON. All 16 manifest payload identities were
enumerated. Fourteen are corroborated by exact path/mode/blob/byte-size entries in the
frozen v14 Git tree. The two required archive objects are absent from the repository's
Git Blobs API (404): `68fc2d7...` at 209,929 bytes and `c799acb...` at 188,903 bytes.

The old v14 tree is rejected at exactly 2/16 identities. The proposed direct-reference
mapping matches 16/16 structurally and includes manifest blob `97b33ba...` as a 17th
tree element, but it is not executable while only 14/16 required objects exist. No
GitHub write, candidate publication, Safety authorization, Metrology authorization,
or gate change occurred.

Raw bytes for the missing archives were unavailable, so their declared SHA-256 values
were not independently recomputed. Next remediation: authenticated raw-byte recovery
and binary-safe Git object creation, then exact readback before any independent Safety
review.
