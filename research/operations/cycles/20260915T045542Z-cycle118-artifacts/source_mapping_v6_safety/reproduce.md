# Reproduce Cycle 118 PR #47 Safety review

Use the frozen PR #47 payload checkout at commit `1ed9b91d313d7e0f122c1f1261ee1d551707de64`. Authenticate that the manifest-last head is `a75e8809c87788fbcb05ad65433a87091552e98f`, its parent is the payload commit, and the trees and manifest blob match `root-authentication.json`.

With supported Python 3.12.14 and `PYTHONHASHSEED=0`, `TZ=UTC`, `LC_ALL=C.UTF-8`:

1. Run `research/operations/cycles/20260915T035727Z-cycle117-artifacts/source_mapping_v6/run_acceptance.py`.
2. Run `fresh_safety.py fresh-safety-1.json`.
3. Run `fresh_safety.py fresh-safety-2.json`.
4. Compare each fresh row's name, expected class, actual class, detail and wrong-type hash list; elapsed time is observational only.

Expected preserved result: supplied aggregate `2180/2180` passes. Each fresh run is `217/235`, with exactly nine unexpected accepts and nine untyped errors, all isolated to direct calls of `_enforce_json_depth`. No wrong-type value reaches SHA-1/SHA-256, there are no false rejects or FD growth, and normalized outcomes are identical.
