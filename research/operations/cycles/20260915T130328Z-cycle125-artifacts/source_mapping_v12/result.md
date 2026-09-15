# Cycle 125 source mapping v12 candidate result

Verdict: PASS_BOUNDED_MAPPING_ONLY_V12_CANDIDATE_PENDING_FRESH_INDEPENDENT_REVIEWS

- Actual specialist: scientific_computing::computational_scientist; runtime /root/cycle125_mapping_v12.
- Frozen source: rejected PR #53 head 278b843247d524af97f51f78a183d32fe0c81f9b, tree bbc87f2ee96e994276706670c898013a0c3a5544.
- C124-MET-001 is remediated with one executable contract: validate the complete list; reject duplicate, non-string, non-NFC, absolute, aliased, surrogate, or otherwise invalid paths and wrong byte/hash types; sort by exact UTF-8 path bytes; serialize lexical-key compact JSON plus LF; concatenate; SHA-256.
- The regression proves whole-canonical-line sorting differs from path sorting when byte-count order opposes path order. The v12 contract independently recomputes the PR #53 17-entry, 4,440-byte path-sorted root as 5e0c7652e352ac10d50376d07d906ad40b1b6d9dd7406ea3ce0a0122ddca6ace, not the rejected fbe987a4… root.
- PR #53 mapping/accounting behavior is unchanged. The retained runner passed twice: 3,328 component executions and 4,014 observed assertions each. Exact Cycle 124 Safety matrix replay passed 339/339 in two environments; receipts are byte-identical. Repository gate passed 89/89 twice.
- Initial 10-case regression run had one fixture-order failure. It was preserved, diagnosed, and the single permitted corrected retry passed 10/10. Unsafe accepts / false rejects / untyped errors / wrong-type hashes / FD delta / outcome drift / classification drift: 0/0/0/0/0/0/0.
- Evidence payload: a4900fbd4500e165ac1250c183a140895c00e786, tree 294fccc4bc6275574eb1d4abe20f9eea46011bcc; 17 entries, 4,378-byte path-sorted preimage, root 22e8d1c18357d86eceab25ed87facf5fa81c633b7bf6925c29bd87b8e57d6706.

This is a draft mapping-only software candidate. PR #53 remains rejected. Fresh independent Safety and Metrology reviews of the final v12 head are required. Publisher-authenticated acquisitions and authenticated bodies remain 0/4; raw publication and promotions remain 0; Phase 1 remains IN_PROGRESS.
