# PR #2 bounded trust and validation recovery

## Lifecycle and ownership

- Task: `phase1-workbench-remediation-1/ai_for_science::computational_scientist`
- Run: `20260912T045811Z-pr2-workbench-remediation`
- Runtime: `/root/c45_pr2_remediation`
- Durable start commit/blob: `21f62716c593c441534d6b0ed8ee45eb181cbd88` / `378f63e0a5667011735e1978d4c20b6d58cced30`
- Exact predecessor: PR #2 `c978898184b815655597715882f09d2bb0cb0c9c`
- Published candidate: `a6c9e07e0612852c67dfa97e5f89821c19ef9e69`
- Branch: `feat/measured-self-improvement-20260911`
- Publication: non-forced compare-and-swap from the exact predecessor; branch head was re-read as the candidate after CI.
- Scope respected: PR #2 source/tests only. No PR #1/#3/#4, `main`, deployment, permission, credential, billing, equipment or operations-branch write was made by this specialist.

## Result

The Cycle 44 rejection remains an immutable predecessor finding. This recovery closes its nine demonstrated software gaps on the bounded candidate and retains the five passing controls. It does **not** approve scientific promotion, Vishnu freeze, Mahesh physical execution, model-weight training or institutional capability.

The candidate now derives trust from a committed `research/operations/evaluation-authority.json` record and exact Git revision. The loader authenticates the manifest, each listed Git blob, SHA-256, byte count and current checkout bytes; candidate identity additionally binds source path/callable, config and dependency digests. Caller-supplied authentication or source-revision declarations cannot mint this authority.

Validation history is mandatory and append-only with an externally authenticated expected head. Missing, truncated, wrong-head and reused validation history fail closed. Failed/regressing candidates remain recorded and the baseline remains champion. The public Euler/Heun fixture always reports `development_candidate_only`; its measured `0.9844323662347033` relative error reduction is only a public development workload result.

Replay tolerance is constrained to `[0, 1e-12]` by committed policy. Workbench reports bind the authenticated revision and authority, hash report/checkpoint/receipts/logs, require all artifacts for verification and re-authenticate current source bytes. The command runner remains trusted-code process control, not a security sandbox or an independent model-agent backend.

## Changed paths

1. `examples/run_workbench.py`
2. `examples/self_improvement_cycle.py`
3. `research/operations/WORKBENCH.md`
4. `research/operations/evaluation-authority.json`
5. `skills/self-improvement/SKILL.md`
6. `skills/workbench/SKILL.md`
7. `src/council/improvement_ledger.py`
8. `src/council/orchestrator.py`
9. `src/council/repository_trust.py`
10. `src/council/self_improvement.py`
11. `src/council/workbench.py`
12. `tests/test_repository_trust.py`
13. `tests/test_self_improvement.py`
14. `tests/test_workbench.py`

Authority manifest: Git blob `921ab7f5f15b197bb23313182f149beed031156a`, SHA-256 `5fc477f393720768ad411499019603fb361650fe890e79cfc97c5acab9abb998`.

## Executed verification

- `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v` — **125/125 PASS**, zero failure/error, local candidate bytes.
- `python -m examples.self_improvement_cycle --output /tmp/om-c45-example-final --source-revision HEAD --ledger /tmp/om-c45-ledger-final.jsonl --expected-ledger-head 000…000` — successful first-ledger append; decision `development_candidate_only`, 168 calls, no scientific certification.
- `python -m examples.run_workbench --output /tmp/om-c45-workbench-final --source-revision HEAD` — three dependency-ordered commands succeeded; artifact verification true; independent model agents `0`.
- `python artifacts/remediation_attack_runner.py` — **14/14 PASS**: all **9/9** Cycle 44 vulnerabilities rejected and all **5/5** controls retained. Receipt SHA-256 `ccad27af3db8562bd5fe228fd93f855bb96a71d160b426fe2c553619b9bf90db`.
- GitHub Actions `Research-99 Core CI` run **34675089403**, job **103503408447** — **success**. It checked out synthetic PR merge `cb87d241239b003ad4cbbc6961a2b1c5b838c951`, whose message pins candidate `a6c9e07…` into unchanged main `9a6265a…`; **125/125 PASS**, zero failure/error (`Ran 125 tests in 3.830s`, `OK`).

Attack mapping is preserved in `remediation-attacks.json`: `ATK-SI-01..08`, `ATK-LL-01`, and `ATK-WB-01..05`. Command processes and the CI runner are not counted as research agents.

## Gate, dissent and falsification

- This is the implementing specialist's tested candidate, **not independent acceptance**. P1-W01 remains rejected historically until a new independent skeptic review of this exact head; Phase 1 remains `IN_PROGRESS`.
- Repository hashes establish identity/integrity, not scientific truth. The trust boundary includes Git repository integrity and the operations system that supplies the expected ledger head.
- A malicious trusted callback may still use filesystem/network/process behavior beyond this utility's process-group and output/time controls; host isolation remains required for untrusted code.
- The public numerical fixture is unsuitable as protected scientific validation because its cases and implementation are repository-visible.
- Falsifiers: any one of the nine attacks obtains acceptance; a required receipt/checkpoint/report/log can be removed or mutated while verification still passes; current source bytes can change while re-authentication passes; a reused/truncated ledger is accepted against the stored head; exact-head CI regresses; or the PR #2 branch no longer points to the reviewed commit.

Next dependency: independent exact-head AI/Safety adversarial review and Metrology replay of `a6c9e07…`. Only after those pass should the integration candidate be refreshed; no auto-promotion or merge is warranted here.
