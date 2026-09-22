# Cycle 295 P1-M01 reproducibility replay log

- Run identity: `cycle295-p1m01-metrology-retry-1adb7518`
- Runtime: `/root/cycle295_p1m01_metrology_retry`
- Started: `2026-09-22T16:01:55Z`
- Completed: `2026-09-22T16:07:49Z`
- Exact PR #241 head/tree: `1adb7518cd963da0e93ea95528848370144257a1` / `3654344a7ed0dbaa0bd4051edd82a647e562762a`
- Parent: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`

## Repository-backed identities

| Path | Git blob | SHA-256 | Bytes |
|---|---|---|---:|
| `.github/workflows/cycle293-exact-revision-dispatch.yml` | `0601ac474077f9b65ca5606c3d956c5d42a222e6` | `0c1608b2b05a4fa51c41db8c7a542f5de0f374282d0dd1823e5b52bd6c689f10` | 11,480 |
| `scripts/cycle293_authority.py` | `7cd8970c98fe7ef48e3904eb782cb6b1a3ebe679` | `7566651204daed67a3959af7a6dccd6500b49ab6fcc6c2c1912a2a6d48ea4ce6` | 21,657 |
| `scripts/cycle293_finalize.py` | `5401a6cf9b01baa6735c2e6f7fd1be6c079b655a` | `fd5edfecaa8fa6857c40742098c992b216e78c3970dbd8ae28f8d70163f4b8ca` | 5,172 |
| `scripts/validate_cycle293_dispatcher.py` | `fc99a3d4831c099901fca496b4658700bfa1b8db` | `5e36d0baf2f9822749852b16e1f64482704e34f1b4d495010389ea1b6ba0d447` | 10,684 |
| `tests/test_cycle293_immutable_dispatcher.py` | `c61dd8e27ada956774407c22ee43018fe30c0ef9` | `d873b38336eeebde180278917c04770cbdc30d7821d2dcb771ee08a458cdc2f8` | 19,055 |
| `validation/cycle293-dispatcher-attack-ledger.json` | `1cc5548acaf6c5cdefeac921b31b9f824e257c7e` | `c6e700153634d8bb9d47b9e42d9413cef1a6bc5b76f91ca6f08716a4209344fe` | 863 |
| `validation/cycle293-dispatcher-attack-matrix.json` | `3a1a089466030f1a820567c9c3f595ad0dc728f8` | `d18c069e60236fe184ad0c309dbe1e029acbe6417af35d5328245d68563f8094` | 6,209 |

The exact main tree reconstructed to `c5dfc94d4eff8e145ec966430955600da6da55ee`; adding only these seven blobs reconstructed candidate tree `3654344a7ed0dbaa0bd4051edd82a647e562762a`. Two non-overlay copies contained 74 files each and shared relative-content manifest digest `d925e9830814ba74926ed70c5c7ccb4b89bba0a9b0ada2bad8f1f22104751604`.

## Executed replay

1. Python compile of authority, finalizer, validator and candidate test module: PASS.
2. Parsed YAML + AST validator: PASS, output `cycle293 immutable staged dispatcher contract PASS`.
3. Targeted suite with external pycache A: `14/14 PASS`, 0.816 s test time, 1.436 s command wall time.
4. Retained matrix: `72/72 REJECT`, 0 false accepts, 0 false rejects, 72 unique nonblank case IDs.
5. First full discovery was retained as a failed environmental control: 53 executed with 1 import error because host lacked `fastapi`; it was not relabelled green.
6. One bounded dependency materialization to an external directory installed the declared ranges. The diagnosed replay then passed `55/55`, 1.486 s test time, 3.528 s wall time. A Starlette/httpx deprecation warning remained.
7. Targeted suite in a second non-overlay copy with external pycache B: `14/14 PASS`, 0.854 s test time, 1.830 s wall time.
8. Pre/post directory comparison: byte-identical; no source or tracked-output residue.
9. PR final read-back: open, draft, unmerged, seven changed files, head/base unchanged.

## Generic CI classification

Run `35677527127`, job `106587054047`, passed `55/55`. Raw checkout logs prove it fetched and checked out synthetic merge `1b99118aa581fbc3945cd752a99c9af47bf746d8`, whose raw Git object has parents main `9a6265...` and candidate `1adb7518...`. Its tree is exactly `3654344a7ed0dbaa0bd4051edd82a647e562762a`, equal to the candidate tree. It is therefore byte/tree-equivalent compatibility evidence, but not an exact-head commit-identity run and not dispatcher-authority evidence. No workflow artifacts were attached.

## Bounds and retained negative findings

- Time: workflow has one job-level `timeout-minutes: 20`; local commands completed in bounded wall time.
- Output: no explicit per-command or aggregate evidence-byte cap exists. All verbose test and install output is tee'd into artifact files. Platform failure can stop growth, but the repository contract does not prove a bounded artifact or complete retained output.
- Environment: `ubuntu-latest`, action major tags (`@v4`, `@v5`), and ranged Python requirements are mutable. No required, checksummed environment manifest or hashed lock resolves exact action/runtime/dependency identities. The first local failure before dependency materialization demonstrates host-state dependence.
- Path/cache: both non-overlay paths and two external pycache roots passed; sources stayed byte-identical.
- Execution boundary: no exact-head dispatcher workflow was run and no authority/readiness record was published.
