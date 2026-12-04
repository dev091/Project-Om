# Cycle 55 PR #9 target-authority remediation

- Runtime: `/root/c55_pr9_target_authority_remediation`
- Task: `phase1-water-source-package-4/chemistry_molecular::computational_scientist`
- Started: `2026-09-12T13:55:51Z`
- Finished: `2026-09-12T14:13:18.932198Z`

Exact rejected PR #9 head `7793188bc49f7382dd6df85460940969430733b0` / tree `10426611482b8d05121f0d444a863e75536f3f9e` and Cycle 54 evidence were authenticated before editing. F01-F03 were reproduced as **3/3 unsafe accepts**.

The bounded recovery is published as stacked draft PR #10, head `01fb21bfde972f3a0537b3fa0c6724d22241f9cd`, tree `1b69aa87d7594c516bd58b3f9701d5fa573811ea`. It requires an exact operations Git authority record outside the target checkout, binds target revision/tree and predecessor-review provenance, and reads the raw origin without `insteadOf` rewrite semantics. PR #9 remains unchanged and rejected.

Regression evidence: prior matrix **34/34**, new provenance checks **5/5**, focused **41/41**, affected **90/90**, full **261/261 PASS**; zero observed unsafe accepts or false rejects. Four retrieved bodies retain exact bindings; four historical bodies remain explicitly unavailable and unverified. GitHub reports no workflow runs, so no CI success is claimed.

Disposition: **candidate published, not accepted**. The proposed target-authority record must be committed on `om-research-operations` and a fresh exact-head independent Safety review must replay it. Metrology remains dependency-blocked. Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`; no scientific or physical capability is certified.
