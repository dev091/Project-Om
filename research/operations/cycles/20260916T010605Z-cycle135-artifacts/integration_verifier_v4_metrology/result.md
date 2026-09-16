# Cycle135 PR #64 independent Metrology review

Verdict: `REJECT_VERIFIER_CONTRACT_EXACT_PUBLICATION_BYTES_PASS`.

The frozen artifact publication itself is corrected and reproducible. PR #64 is open, draft and unmerged at exact head/tree `15fbaf8551b5fadcff86d41186d788e69e26066a` / `65e8c40466cd7baa83c9329de8c10932d6836adc`; its payload commit is the direct child of rejected PR #63, and its manifest-last commit is the direct child of the payload commit. Blob `059f481177ac082c831e21582463736944364ce3` is valid one-value JSON with one terminal LF and no further bytes. All 12 declared payloads were read from exact payload tree `1aedfb2477b349a9afeb9af6ac8eee5b354d1275`: Git blob, byte count and SHA-256 matches are 12/12 each. The independently recomputed real-LF preimage is 3,178 bytes with root `ffd493997d89f8af983824a389ff54e641e31867b495ef610c7d6c145cd5f52c`; drift is zero across two environments.

The blocking issue is the candidate verifier contract, not the exact published bytes. In each environment `verify_manifest` unexpectedly accepts four contradictory forms: an extra real LF after the required terminal LF; a duplicate path with recomputed root; omission of one payload with recomputed count/root despite the supplied exact tree; and a reversed noncanonical payload list. Thus the eight supplied regressions are insufficient to establish fail-closed exact publication verification.

Execution evidence: supplied publication suite 8/8 ×2; independent probes 13/13 ×2; exact-parent functional replay 19 + 88 + 26 + 3 + 358 = 494 tests per environment, 988/988 total; compileall exit 0 ×2; real-Git replay PASS ×2 with 233 entries and 3 sources. These are fresh Cycle135 runs, not inherited Cycle134 counts.

Required remediation: verifier-v5 must require exactly one terminal LF and no additional bytes, exact unique/sorted manifest paths, and equality between the declared payload path set and the supplied publication-tree set; add negative regressions for all four cases and then obtain fresh independent reviews. PR #63 remains rejected. Phase 1 remains `IN_PROGRESS`; external authenticated bodies remain `0/4`; promotions remain `0`; no merge or certification.
