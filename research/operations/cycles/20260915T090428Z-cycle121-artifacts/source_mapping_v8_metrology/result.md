# Cycle 121 — PR #50 source-mapping v8 independent Metrology review

- Task: `P1-M01 / phase1-source-body-shared-key-mapping-v8-metrology-1`
- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle121_pr50_metrology`
- Frozen target: PR #50 head `32bbc0e28ea7977024e43f6324a7e59f74da9ae1`, tree `65b96e2bb4095557a7de2ba283d265ec56324b0b`
- Execution commit / tree: `a43eafd7123816e5dd9349097c48d302f6d581c6` / `5db8abe265cf5705b46937c61e40bb5aef4b250c`
- Payload commit / tree: `2c1af53da74a1eb53be6aaf79e447660e889b601` / `d4e68c28f98b8f01268b6de8106b3d92ccf4eba6`
- Target manifest blob: `369d1c17a2fe19ff09dfc39c2e683277d99eea98`

## Verdict

`REJECT_BOUNDED_REPRODUCIBILITY_ACCOUNTING`

The exact frozen target and its 62-file eligible set authenticated without mismatch. Two independent canonical recomputations produced the same 16,165-byte preimage and root `07bbd7a396c188a52143d0b494913a2a6f02b15114684df73dfa93f80eafecb0`.

Four full acceptance replays across two roots, interpreter aliases, hash seeds, locales and timezones produced the same passing outcomes. The current repository gate is `65/65 x2` per replay. A fresh 41-case Metrology probe passed in four environment combinations (`41/41 x4`) with 1,000 repeated canonical validations; receipt SHA-256 was byte-identical at `14996aac9a99ad3a59d56ffb41f84bdb297a831cccfb4dc0cd1875d8e6a24a6a`. Unsafe accepts, false rejects, untyped errors, wrong-type hash calls, FD delta, outcome/classification drift and host-path leakage were all zero.

## Finding `C121-MET-001`

The target's aggregate is not exact. It declares `3,272`, but the corrected PR #49 total (`2,714`) plus Unicode focus (`19 x2`), frozen Cycle 120 Safety (`260 x2`) and the two newly added repository tests in each gate run (`(65-63) x2`) equals **3,276**. The four-execution shortfall is hardcoded in root-covered `run_acceptance.py` and `test-results.json`, and repeated in non-root-covered result files.

Because this review's acceptance contract requires exact counts with zero unexplained variance, PR #50 does not pass Metrology even though all observed test outcomes and receipts are deterministic. A separately versioned candidate must derive the aggregate mechanically as `3,276` and add an arithmetic self-check; historical PR #50 evidence must remain immutable.

## Boundary

This is a reproducibility decision for the frozen mapping-only software candidate. It does not authenticate or publish a source body and cannot promote Safety, Vishnu, Mahesh, freeze or Phase 1 gates. First acquisitions, independent second acquisitions and authenticated bodies remain `0/4`; raw publication and promotions remain `0`.
