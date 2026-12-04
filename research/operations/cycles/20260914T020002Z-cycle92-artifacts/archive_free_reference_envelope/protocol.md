# RPV-009 v14 archive-free immutable reference-envelope protocol

This recovery replaces the impossible binary-republication path with a closed UTF-8 reference inventory. Every entry binds repository, frozen commit, full path, mode, Git blob, byte count, and SHA-256. The verifier sorts internally and rejects caller-order roots, path aliases, substitutions, duplicates, missing/unbound objects, and archive reintroduction.

The two manifest-declared archives are explicitly excluded because their desired Git objects return 404 and the old v14 tree contains different bytes. No archive is copied, reconstructed, or treated as authenticated. All four external source bodies remain `UNAVAILABLE_UNVERIFIED`. Cycle90's invalidated publication claim, Cycle91's Safety rejection and source-authentication failure, and Cycle92's missing-object failure remain failures.

Acceptance here is limited to an immutable repository-evidence reference candidate. It does not certify the v14 evaluator, external authority, scientific capability, deployment, or physical execution. Independent exact-head Safety is required before Metrology.
