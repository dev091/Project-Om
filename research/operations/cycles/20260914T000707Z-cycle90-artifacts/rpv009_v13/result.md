# RPV-009 v13 recovery result

Decision: **PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY**

- Exact Cycle 89 checkpoint retained: commit `c5939825c8b997752c0b619b4162a30ec317f4ee`, state blob `a24f8a433668761f3ad8ed8d98fb6e5ab08857cb`, revision 196.
- Exact v12 package authenticated: 95/95 manifest payloads plus manifest and two byte-identical receipts, 98/98 files total. Manifest SHA-256 `8649728b71a13fe9fa839f860219f43cac2715bb552904cc8eb0a4cbf7f6a418`; payload root independently recomputed as `6980d42dc73a7cd54d5eff8d739d1ad152d0ddfb1836890a37407f8eee0f4793`.
- Exact independent Safety rejection authenticated: 8/8 manifest payloads plus manifest and two byte-identical receipts, 11/11 files total. Decision remains `REJECT`; all five `C89-SAF-001..005` blockers are retained, not relabeled.
- Retained v12 execution replayed twice and matched both published v12 replays byte-for-byte: v10 120/120 ×2, v11 17/17 ×2, v12 fresh 23/23.
- v13 fresh matrix passed 12/12: seven malformed attacks rejected, five distinct valid controls accepted, zero unsafe accepts, false rejects, or untyped exceptions. All five Safety blockers are locally closed pending independent review.
- Strict record contract now requires complete exact fields, `type(bytes) is int` so bool is rejected, nonblank lowercase SHA-256, unique safe paths, exact body identities, and an internally recomputed canonical payload root. Caller expectations cannot make a false root authoritative.
- Capability rows are shape-checked before unpacking; malformed one- or three-element tuples return typed `E_CAPABILITY_SCHEMA`.
- Two successful executions were byte-identical at SHA-256 `78f7934478696b090fb268024dd86ec1e1b103aa8fbd13fd1c5958229e0a669b`; descriptor delta was zero. The first failed execution is preserved separately; one bounded retry was used after diagnosis.

This is offline synthetic QA only. No external authority, source body, deployment, credential, permission, message, paid API, operational system, scientific experiment, or physical process was exercised. It does not certify production portability, scientific capability, Vishnu, Mahesh, or Phase 1. RPV-009 remains operationally blocking; system Safety, Vishnu and freeze remain rejected; source bodies remain 0/4 verified; Metrology remains blocked until an exact published v13 head passes independent Safety.
