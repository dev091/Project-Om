# Cycle 59 PR #15 authority/dependency recovery

Decision: **REJECT / FAILED-PRESERVED** for current draft PR #17 head `987cd76e55fdbae16c134f8979c9ebef8e9c1640`, deterministic content tree `d07b971f943e8ac5e920def90fea1cb43c9e7837`.

The initial single-commit head `895b468ab7247f10d7e891a9a15a7235a528ea74` passed focused 12/12, affected 46/46, full 232/232, startup 3/3, water byte equality, and the requested replay matrices. Final integrity inspection then found that B02 was incomplete because the authority checkout origin was not re-authenticated. The missing origin check and a regression test were added. Publishing those three files through sequential contents-API commits moved PR #17 to a multi-commit head whose immediate parent is not the rejected PR #15 head. The current exact head therefore fails all 12 focused tests at the explicit direct-remediation-child gate. Earlier passes target a superseded head and cannot accept the current PR.

Cycle 58 rejection remains authoritative. The PR #17 authority proposal is withdrawn and must not be written as an authorization. No independent Safety or Metrology acceptance, CI success, deployment, physical execution, scientific capability, Vishnu clearance, Mahesh clearance, or Phase 1 completion is claimed. No force push, replacement PR, operations write, main change, or modification of rejected PR #15 was performed.
