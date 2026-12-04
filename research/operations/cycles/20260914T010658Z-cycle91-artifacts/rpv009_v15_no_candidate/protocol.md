# RPV-009 v15 recovery protocol (blocked)

The mandatory first step is repository-native authentication of both frozen inputs at their exact publication commits. A manifest declaration is compared with the exact Git tree entry for every payload by relative path, byte count, and Git blob identity. Any mismatch fails closed before source execution or candidate construction.

The v14 candidate failed this precondition because both embedded source archives differ from the identities in its immutable manifest. Consequently, retained replay claims are not re-executed or promoted, the six Cycle91 Safety findings are not marked closed, and no v15 candidate exists.

A valid recovery must republish an immutable binary-safe envelope whose manifest and exact Git tree agree. Only a new task/run identity may then authenticate that envelope, replay retained suites, implement `C91-SAF-001..006`, and request independent exact-head Safety. Metrology remains blocked.
