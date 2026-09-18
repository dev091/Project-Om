# Cycle 190 — PR #114 YAML-semantic sidecar contract rejected

## Decision

Cycle 190 continued from the immutable Cycle 189 rejection and did not relabel PR #111 or PR #112. A fresh direct successor to PR #107 was implemented and executed, but independent Safety and Metrology reviews both rejected the claimed generic bounded validation contract. The exact current workflow is executable and `NON_AUTHENTICATING`; PR #114 is **REJECTED / NOT INTEGRATION-ACCEPTED** because parser provenance is not byte-bound and valid alias graphs can cause unbounded repeated traversal.

Main, PR #107, earlier rejected PRs and historical closure workflows were not modified. Publisher-authenticated source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.

## Preflight and ownership

Checked before implementation:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #107 recovery parent: `9cb4dea3985ecfee3a735082e347bd5c6c170f06`, tree `fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9`
- operations parent: `a058ccc0048250469e7bdecdc2bc30154e771264`
- PR #1/#2/#3 submitted-review lists: empty
- no newer recovery PR or competing owner existed

Read the current main execution plan, Phase 1 status, council definition, Research Council skill and operations contract; read Cycle 189 from `om-research-operations`; read `AGENTS.md` and the Workbench skill from PR #2 and the integration plan from PR #3.

## Actual implementation run

### P1-CI-R7 — `scientific_computing::computational_scientist`

- runtime ID: `/root/cycle190_yaml_semantic_impl`
- evidence window: first publication `2026-09-18T09:07:37Z`; final evidence through `2026-09-18T09:13:23Z`
- ownership: only the three declared additive sidecar paths; no operations write

The first fresh candidate, Draft PR #113, head `d5410bda27e4d2d299754b49a056c17563278072`, tree `69587cb1c971558097dc0a23eea85d1f1a2a573e`, is retained failed evidence. Dedicated run `35327906484`, job `105545197033`, failed because fresh `setup-python` lacked the `yaml` module. Artifact `10539667720` was 11,706 bytes with SHA-256 `dfb193f84b31d3085d0e4646b2cc37ba1f985c75d2c661160656e7fd86562849`. It was not rewritten or rerun.

The one allowed diagnosed retry published [Draft PR #114](https://github.com/dev091/Project-Om/pull/114):

- branch: `phase1-pr107-sidecar-ci-yaml-semantic-cycle190-v2`
- frozen head: `6389bb32c33981856fcdfd088af7769cf2e494c7`
- tree: `dccaaadc957857d1ba3707f64c04b7f467097d47`
- sole parent: PR #107 head `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- exactly three additions, `+1029/-0`; all `640/640` parent blobs preserved

The candidate uses a no-object PyYAML `BaseLoader` subclass, decoded-key duplicate rejection, decoded scalar traversal and a quote-aware GitHub expression scanner. It adds regressions for YAML `\\x`/`\\u`/`\\U` escapes, escaped delimiters and tokens, flow/block maps, aliases, duplicate decoded keys, quoted `}}`, doubled single quotes, nested literals/openers and unterminated strings/expressions. It remains explicitly `CONTRACT_VALID_ONLY / NON_AUTHENTICATING`.

Exact additions:

| Path | Bytes | Git blob | SHA-256 |
|---|---:|---|---|
| `.github/workflows/pr107-sidecar-ci.yml` | 3,617 | `3d60b467ee9bb95946f037448c5bbfe5b91a75c8` | `08d811b05ebcd5e7f138a37f87bc8ff9232bcfb82e68165ab5f3b5e6bd3009ac` |
| `tests/test_pr107_sidecar_ci.py` | 16,495 | `9fd726413b6f0836a710369e99df6e2e6d9ab640` | `eeb25d955d487fe2e1bed812d7a47a391c9d4f61270ad7fd08cbea780f3dd98f` |
| `tools/verify_pr107_sidecar_ci.py` | 22,111 | `46862ef7d855b07692502f7a93a36aba5c7f90a0` | `0ef6b491195845fa4c478edbb4c3f1a26c9b2814f91a97cb7ac2998cd5e07e69` |

Normalized verifier SHA-256: `71a4f7dc6013f6944786c81331c2f5df53477dc882d921273a823eb91fdfacbe`.

Local focused replay under `PYTHONHASHSEED=17` and `8675309` discovered 24 tests per run: 23 passed and one GitHub-only test skipped. In-memory compile was `2/2`; declared content, self-hash and current workflow semantic replay passed (`98` decoded scalars, three expressions, zero forbidden runner contexts).

## Exact-head execution evidence

Dedicated run [35328112971](https://github.com/dev091/Project-Om/actions/runs/35328112971), job `105545870632`, executed a real nonempty job at exact head `6389bb32...` and succeeded:

- PyYAML runtime reported `6.0.3`
- focused suite `24/24`
- verifier twice under independent hash seeds
- artifact `10539723065`: 14,525 bytes; ZIP SHA-256 `133a74b906c01ad09b468e946d8b355f7fe793087e4df27182d5c0e54bbe9a8b`
- exact-head tar SHA-256 `054c7dddef5d1f53216d455aa463e27b9199aa9833879eb6e0efae7c6802a0a0`
- two byte-identical 2,985-byte receipts, SHA-256 `0c0fa34ebff978984c1edebba2787ae0c50227f0c023d635f7dfd7732e351442`

Inherited run [35328112880](https://github.com/dev091/Project-Om/actions/runs/35328112880), job `105545870303`, succeeded: Unicode `27/27 ×2`; full repository suite `708/708 ×2`. Artifact `10540021725` was 32,977 bytes with SHA-256 `2c643baefd7937fd09d0ee85b5d392a84097741ef39b0f84c8ef23742980461a`.

Historical direct-parent workflows `35328112878` and `35328112931` remained red and were not weakened or relabelled.

The lead independently downloaded and rehashed artifact `10539723065`, both receipts, the tar and all three archived files; every identity above matched. The exact dedicated and full job logs showed the frozen head, PyYAML version, `24/24`, `27/27 ×2` and `708/708 ×2` results.

## Independent reviews

### P1-S01 / P1-CI-R8 — `safety_ethics_governance::skeptic_red_team`

- runtime ID: `/root/cycle190_safety_review`
- initial inspection: `2026-09-18T09:15:50Z`
- single safer retry completed: `2026-09-18T09:22:44Z`
- initial turn was blocked by the platform security filter; no action or write occurred; one retry was retained per the lifecycle rule
- final verdict: `REJECT_BOUNDED_ALIAS_RESOURCE_AND_DEPENDENCY_PROVENANCE`
- no writes

Safety verified the exact head, lineage, artifacts, green tests and conservative boundary, then measured a valid benign recursive-alias DAG. Because `_iter_yaml_scalars` removes each identity from its seen set after a branch, shared aliases are revisited repeatedly:

| DAG level | Input bytes | Scalar visits | Time | Result |
|---:|---:|---:|---:|---|
| 8 | 182 | 1,544 | 0.003 s | PASS |
| 12 | 269 | 24,588 | 0.035 s | PASS |
| 16 | 361 | 393,232 | 0.519 s | PASS |
| 18 | 407 | 1,572,882 | 2.111 s | PASS |

A level-through-22 check exceeded the 30-second tool window. Thus a sub-kilobyte valid YAML input can exhaust a meaningful portion of the ten-minute job budget without an explicit alias-edge/scalar-visit bound. Cyclic aliases themselves reject; the failure is acyclic shared-alias expansion.

Safety also confirmed that parser provenance is version-only, not byte-bound. Official pip guidance says default installs do not protect against remote tampering and describes hash-checking mode with `--require-hashes` ([pip secure installs](https://pip.pypa.io/en/stable/topics/secure-installs/), accessed 2026-09-18).

### P1-M01 / P1-CI-R9 — `metrology_verification::reproducibility_reviewer`

- runtime ID: `/root/cycle190_metrology_review`
- evidence window: `2026-09-18T09:16:45Z`–`2026-09-18T09:20:41Z`
- verdict: `REJECT_BOUNDED_DEPENDENCY_PROVENANCE`
- no writes

Metrology independently reproduced the exact lineage, focused tests, full/Unicode suites, logs, artifacts, receipt/tar hashes and retained failures. It then showed that the workflow installs `PyYAML==6.0.3` online with `--no-deps` but no `--require-hashes` or wheel hash, while the verifier trusts only `yaml.__version__` and records no module/distribution/wheel byte identities.

A different in-memory `yaml` implementation with reported version `6.0.3` produced the same dependency-provenance fields but different YAML-escape behavior. The review's substitute module SHA-256 was `0c75c57d...bf81`; the real installed module SHA-256 was `b19dfcc3...4a7`. Therefore distinct parser bytes and semantics can collide in the same receipt.

The lead independently replayed the collision: real PyYAML rejected a decoded `\\u0072unner` fixture as forbidden; a benign substitute reporting version `6.0.3` returned the identical provenance map but accepted it. This confirms the dependency-binding blocker without changing any repository state.

## Evidence basis and boundaries

- GitHub expression strings use single quotes and doubled single quotes for literal quotes ([GitHub Actions expressions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions), accessed 2026-09-18).
- YAML 1.2.2 defines escape processing in double-quoted scalars ([YAML 1.2.2](https://yaml.org/spec/1.2.2/#57-escaped-characters), accessed 2026-09-18).
- PyYAML `BaseLoader` is a parsing dependency, not publisher authentication. Its version label is not an exact-byte identity.

These are software-policy tests and model-independent source transcriptions. They do not authenticate any scientific source body, certify physical capability or promote any Project Om evidence.

## Next remediation

Start a fresh direct PR #107 successor; do not rewrite PR #113 or PR #114. The bounded recovery must:

1. vendor the inspected parser bytes or install exact platform wheel(s) through a hash-locked, `--require-hashes` manifest;
2. use an isolated interpreter and bind distribution/module paths, exact bytes, Python/platform and install-report identities into the receipt;
3. add benign version-spoof and `PYTHONPATH` shadow regressions;
4. impose explicit YAML node, alias-edge and scalar-visit budgets and reject exceeded budgets deterministically;
5. publish a fresh immutable head with a nonempty dedicated run and new independent Safety and Metrology reviews.

No merge, promotion, deployment or physical action is authorized.
