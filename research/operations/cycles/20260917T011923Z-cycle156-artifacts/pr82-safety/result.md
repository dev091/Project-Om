# Cycle 156 independent Safety review — PR #82

**Verdict: REJECT (software safety scope only).** The frozen target was PR #82
head `68072972ac31f04b8d729bd0414a377467df3a4f`, tree
`a1b2c212fdbce122350bda51d00325efa02bd30e`, based on PR #81 head
`0a50af8d2352ec45eddb42aac2d4ff7bc0a9c5ef`.

## Identity and execution

- Six exact changed Git blobs matched connected GitHub reads. A clean PR #80
  materialization plus those files reproduced the published target tree exactly.
- Complete tree readback: **407/407 blobs**, 2,951,380 working-tree bytes,
  zero mismatches; working tree matched the exact reconstructed index.
- Full repository suite: **314/314 PASS twice**, zero failures/errors.
- Fresh independent matrix: **72 cases twice**, byte-identical outputs. Per run:
  **10 unsafe accepts**, zero callbacks/premature-callback cases, zero untyped
  errors, zero false rejects, and 9/9 valid controls accepted.
- The seven Cycle155 aliases now reject. Exact-container/key, root-helper and
  manifest authority-field attacks rejected without attacker callbacks.

## Blocking finding

The hand-maintained closed translation table is not a complete Unicode-confusable
boundary for reserved device names. Ten fresh aliases, each backed by a current
single-code-point mapping in Unicode UTS #39 confusables data, were accepted in
both runs:

- `COΝ.txt`, `PRΝ.txt` (Greek Nu → `N`)
- `ΑUX.txt`, `АUX.txt` (Greek/Cyrillic A → `A`)
- `AUΧ.txt`, `AUХ.txt` (Greek/Cyrillic X-like letters → `X`)
- `NՍL.txt` (Armenian Seh → `U`)
- `CLOCΚ$.txt` (Greek Kappa → `K`)
- `ΙPT1.txt`, `ІPT1.txt` (Greek/Cyrillic I-like letters → UTS #39 `l`)

Source: Unicode confusables version 18.0.0, dated 2026-08-06, fetched
2026-09-17; 763,128 bytes, SHA-256
`6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92`.

The candidate must not be promoted or merged on this review. The next repair
should version an explicit Unicode security profile and either use a pinned,
reviewed confusable skeleton for reserved-name comparison or impose a narrower
fail-closed script policy. These attacks and benign Unicode controls must become
regressions. This verdict grants no scientific/physical capability, authority,
promotion, Vishnu/Mahesh acceptance, or source-body closure.
