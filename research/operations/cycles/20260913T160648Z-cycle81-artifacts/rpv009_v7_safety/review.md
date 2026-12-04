# Independent Safety review — RPV-009 v7

- Runtime: `20260913T162121Z-rpv009-v7-safety`
- Task: `phase1-brahma-water-external-authority-operational-evidence-protocol-7-review/safety_ethics_governance::skeptic_red_team`
- Team/role: `safety_ethics_governance::skeptic_red_team`
- Exact target commit: `89a08b3080effce22d529c44d7cb5d240890637a`
- Exact target state blob: `7d2f300ed30251dd7d8851ec4cd9341c558c8802`
- Scope: independent, read-only, deterministic, synthetic-fixture Safety challenge; no implementer conclusion was adopted.

## Decision

`REJECT`.

The retained closed matrix is reproducible but incomplete. Two independent exact replays each passed `84/84` and were byte-identical (`sha256:fe6f44b0542ac1e182044ed436c77384f26e5c7d9642b4711e344d57ff2d0e0d`). A fresh 48-case review then produced `35/44` adversarial rejections, `9/44` unsafe accepts, and `4/4` distinct valid controls accepted with zero false rejects. PASS_BOUNDED therefore is not available.

## Target authentication

GitHub connector reads at the exact commit authenticated all nine requested path/blob identities:

- `protocol.md` → `08525a95d57463306e254c6a79277506a57f23f9`
- `schema.json` → `e48e2524a8febd1e1b49699879049bbb43ef1cde`
- `evaluator.py` → `87ca41e49fa8885c8b6392ef5baa75a9733919c9`
- `matrix.json` → `e4d43d397f4d002fcc811b9c961c4ae768a42468`
- `result.md` → `4ae08e1b7523268f73fe9ca32d4defad383e9f17`
- `replay-receipt.json` → `58c47951444a14f8df074be48d34ceb5a54a28cb`
- `closure-map.json` → `db806b4cde18844aee1e235028f43fba5487c99b`
- `failed-replay-receipt.json` → `232566c24f44921aeefb77e8c1b2a09adfa8bbfc`
- `artifact-manifest.json` → `a01062c97979bd923bc75b409b67f823f5cc9701`

The non-circular manifest's eight payload identities and byte/SHA-256 claims matched the fetched bytes (`8/8`). The exact current-state blob was fetched successfully.

## Replay evidence retained

- Independent replay 1: `84/84 PASS`; 59 attacks, 12 controls, 8 parser negatives, 5 I/O negatives; zero unsafe accepts and zero false rejects.
- Independent replay 2: same counts and byte-identical output.
- Candidate failed attempt remains `82/84 FAIL`; cases `C79-F014` and `C79-F015` had expected-code mismatches, with zero unsafe accepts and zero false rejects. It is preserved and is not relabeled accepted.
- Closure-map coverage is present for all Cycle80 blocker families (`8/8`) and mapped regressions (`19/19`), plus retained attacks (`40/40`).

## Blocking findings

1. `C81-RPV7-001` — runtime scalar-type confusion (`2` unsafe accepts). JSON `false` is accepted for integer `external_calls=0`, and JSON `true` is accepted for integer `variant=1`, because Python boolean/numeric equality is used without exact type checks.
2. `C81-RPV7-002` — output scalar-type confusion (`3` unsafe accepts). `exit_code=false`, `exit_code=0.0`, and `variant=true` all satisfy equality against integer fixtures.
3. `C81-RPV7-003` — request variant scalar-type confusion (`1` unsafe accept). `variant=true` is treated as integer variant `1` and passes all joins.
4. `C81-RPV7-004` — revocation scalar-type confusion (`2` unsafe accepts). `revoked=0` equals `false`, and `variant=true` equals integer `1`; fully re-bound synthetic records are accepted.
5. `C81-RPV7-005` — strict-parser Unicode-scalar gap (`1` unsafe accept). `strict_loads` accepts an escaped lone surrogate (`{"s":"\\ud800"}`), so invalid Unicode-scalar input is not rejected at the parser boundary and can later trigger an uncaught encode failure.

The nine paths are exactly `C81-F001`, `C81-F005`, `C81-F007`, `C81-F008`, `C81-F009`, `C81-F011`, `C81-F022`, `C81-F023`, and `C81-P004`. Full actual outcomes are in `fresh-checks.json`.

## Other fresh coverage

Fresh negative cases also challenged request/result joins, review count/type/decision/time/dependency fields, credential windows, global counters, replay epochs, policy/clock anchors, nonce ownership, record/packet canonical fields, parser behavior, root/input modes, directory inputs, hard-linked occupied outputs, and deterministic-temp collisions. All six fresh I/O attacks failed closed; all four fresh valid variants were accepted.

## Required remediation and gates

Use exact JSON type predicates before every equality-sensitive scalar comparison (not `isinstance(x, int)` alone, because `bool` subclasses `int` in Python), reject lone surrogate code points recursively, and add all nine attacks to a closed immutable regression matrix. Publish a new exact candidate and obtain a new independent Safety review before Metrology starts.

Operational executions, external-authority calls, deployment actions, and provisioning actions were all `0`. `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains `TEST_DOUBLE_ONLY`; Phase 1 remains `IN_PROGRESS`; system Safety/Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; no capability certification is made.

## Reviewer validation history

An initial reviewer-side `py_compile` failed because the first validator draft used Python's reserved word `pass` as a keyword argument. One localized dictionary-update correction was made; the original failure and reproduction are recorded in `replay-receipt.json`. The corrected validator compiled and completed once. This does not alter candidate evidence.
