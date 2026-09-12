# Cycle 63 remote-binding remediation decision

Decision: publish draft PR #24 as a bounded candidate for independent Safety review. Do not merge or promote any scientific, physical, Vishnu, Mahesh, or Phase 1 gate.

The production loader now emits only `LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH`. Its comparison tuple binds repository, exact current revision/tree/parent, and all eight trusted paths by Git mode and blob. The historical local PR-number claim is audit-only and excluded from matching. No local field, bytes, ref, origin, or caller status can produce `PASS` or `REMOTE_AUTHENTICATED`.

A test-only controller harness matched one fresh connector-authenticated observation for the published PR #24 tuple. It fails closed on issuer/state/freshness/replay/repository/revision/tree/parent/path-mode/blob mismatches and is not imported by production code.

Exact-head evidence: focused 20/20, full 240/240, startup 3/3, water contract 17/17, byte-identical water output; Cycle62 targeted 32/32 and Cycle63 fresh 38/38 rejected with clean controls; historical 24/24 rejected; implementation 14 rejected plus one unavailable; independent 44 rejected plus five unavailable. Zero unsafe accepts and zero false rejects in the final sequential runs.

Four external source bodies remain `UNAVAILABLE_UNVERIFIED`. PR #24 has no workflow runs, so no CI success is claimed. Independent Safety and then Metrology remain required.
