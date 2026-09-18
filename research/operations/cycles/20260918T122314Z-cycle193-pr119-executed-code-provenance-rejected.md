# Cycle 193 — PR #119 source-closure recovery rejected on executed-code provenance

- Cycle ID: `20260918T122314Z-cycle193-pr119-executed-code-provenance-rejected`
- Operations parent: `5190ec9b9f457ca7b25bed929f5411c1a24be67a`
- Candidate publication: `2026-09-18T12:13:42Z`
- Independent review window: `2026-09-18T12:17:11Z`–`2026-09-18T12:22:25Z`
- Overall verdict: `REJECT`
- Phase 1: `IN_PROGRESS`

## Preflight and ownership

The lead assistant reread the current six-month plan, Phase 1 status, council definition, Research Council skill and operations contract from `main`; the Cycle 192 checkpoint from `om-research-operations`; `AGENTS.md` and the workbench skill from PR #2; and the integration plan from PR #3. Exact heads at dispatch were:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `5190ec9b9f457ca7b25bed929f5411c1a24be67a`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #107: `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- rejected PR #117: `13bcd21528c43c51bc438bac08d60125183bf8f9`

No newer candidate or competing operations writer existed. PRs #1–#3 remained open drafts with no submitted reviews. Cycle 192's pure-Python runtime-closure gap remained the controlling input; no previous rejection was relabelled.

## Actual specialist executions

1. `scientific_computing::computational_scientist`
   - Runtime: `/root/cycle191_parser_lock_impl`
   - Task: `P1-CI-R16`
   - Scope: fresh direct PR #107 successor binding official CPython source evidence and the loaded pure-Python closure.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle191_safety_review`
   - Task: `P1-CI-R17`
   - Review: `2026-09-18T12:17:11Z`–`12:22:25Z`.
   - Verdict: `REJECT_BOUNDED_PURE_PYTHON_EXECUTED_CODE_COLLISION`.
3. `metrology_verification::reproducibility_reviewer`
   - Runtime: `/root/cycle191_metrology_review`
   - Task: `P1-CI-R18`
   - Review: `2026-09-18T12:17:22Z`–`12:22:00Z`.
   - Verdict: `PASS_BOUNDED_REPRODUCIBILITY`, software-only and `NON_AUTHENTICATING`.

The two reviewers were read-only, used the same immutable head and did not share conclusions before review. Their dissent is retained; Safety's concrete integrity collision controls the overall decision.

## Retained failed candidate and single recovery

Draft PR #118 at `5b344b9ef2969d0736997e1b95f84cf6590fc009` was a real failed publication. Dedicated run `35343314042`, job `105593999668`, acquired the exact parser/source inputs but ended with `33 pass / 1 error`: isolated Python ignored the environment-only `PYTHONPYCACHEPREFIX`, so exact-worktree replay rejected `ISOLATED_NO_SITE_NO_BYTECODE_PYTHON_REQUIRED`. Artifact `10546111603` is 22,470,662 bytes with SHA-256 `f393680a155d7aabed937640648f1348c1425d0b70f946b89c59422a3b2e5c2a`.

That run was not rerun or rewritten. The one allowed diagnosed retry used explicit `-X pycache_prefix=...` and produced fresh draft PR #119.

A separate pre-publication lead command mistakenly duplicated a source path and returned `FileNotFoundError`; the corrected command then compiled the intended Python files. This command error was not a published candidate result and is retained rather than hidden.

## Frozen PR #119 candidate

- URL: https://github.com/dev091/Project-Om/pull/119
- branch: `phase1-pr107-sidecar-pure-runtime-cycle193-r1`
- head: `cf1b4db6275db3be2235c0786f534a8e70351214`
- tree: `0f23af89e3d8c374974906b0e160b3324a0be168`
- exact sole parent: PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- lineage: one commit ahead, zero behind; all `640/640` parent blobs unchanged; exactly three additions.

Added blobs and SHA-256:

- workflow: 6,795 bytes, blob `215c1b96d29bbbed5eba2eb84282a9e9f9e4fbff`, SHA-256 `aef6dcf7f5983cdc648aea72126a5b60fe10bea0944cdfbdddcd73a17e955e38`
- tests: 29,428 bytes, blob `502403952aafd013fa20f8ecd01857e06f9432b5`, SHA-256 `673c540c07235786783d46685cae73b461fab3e2d72568616b0fa37811eaa6d4`
- verifier: 55,549 bytes, blob `87d4e9159e4370fd7c07ce1a8eebed23064cafcc`, SHA-256 `e5767ec3d6ca0a66e1e426b96bd07ea506002a751ab1403f7da62ad9723a3dfa`
- normalized verifier self-hash: `99d7ab63bcdb6ff302f0eccf1c8b018cba616a1ca3359fd20bfb49181a620a40`

The candidate remains explicitly `NON_AUTHENTICATING`; it changes no trust loader, product runtime, scientific result or gate.

## Exact CI and artifact evidence

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35343554124, job `105594763630`, was a real success:

- focused suite: `34/34 ×2` in 4.929 and 4.140 seconds
- exact verifier: PASS twice at the exact commit/tree
- strict plain `OK`; no skips or errors
- artifact `10546426348`: 22,497,831 bytes; independently downloaded ZIP SHA-256 `490d6ab4eaf56d9ec8ffe9ccb0f9d493efee08a8f3dccf013832ab0121eee774`
- byte-identical receipt SHA-256: `9b6e0c8144914df507bf9feeebda36cb7848dc5379c44a0b39e8ca842d64947c`
- exact-head tar SHA-256: `edb7e5c3935de0cadd1c69c1c84de8aaca92c517c5ce71c01337980d4d9341b8`

Inherited run https://github.com/dev091/Project-Om/actions/runs/35343554083, job `105594763092`, was also successful:

- Unicode: `27/27 ×2`
- full discovery: `718/718 ×2`
- four strict plain `OK` trailers; no skips/errors
- artifact `10546062413`: independently downloaded ZIP SHA-256 `5f10acb6d478da0be08d2db60b3b10e8eb0f04ba4ce0019a5cf7d524ae85fbf5`

Historical closure workflows stayed red on their unchanged exact-parent assertions. No historical failure was treated as a product pass.

## External runtime evidence and closure

The candidate acquired `Python-3.12.14.tar.xz` directly from the official Python Software Foundation host:

- official release page, accessed `2026-09-18`: https://www.python.org/downloads/release/python-31214/
- exact archive: https://www.python.org/ftp/python/3.12.14/Python-3.12.14.tar.xz
- bytes: `20,820,300`
- SHA-256: `5c8462af5790baf43a321a1559dbe0db06d1be4300fb85fb53c40060668e548a`

The artifact independently matched the PSF-published size and hash. GPG/Sigstore signatures were not validated, so this is publisher-origin byte evidence, not authenticated supply-chain evidence; the receipt correctly records external authentication as false.

Independent archive replay recorded:

- 4,934 archive members
- 101,653,268 expanded bytes
- 1,807 `Lib/*.py` files
- source aggregate SHA-256 `e4d0b6c12652af41728c60faa05f956cd7eccce17ed442a49341802d5b8f5a51`

The runtime receipt recorded:

- 117 loaded pure-Python modules / 2,539,189 bytes, aggregate `507ccbbb6f4f4df2a90ce2e9978ba99085931fd1d8261fc426347c6b722a1fc2`
- mapping: 99 CPython source files, 17 locked PyYAML files and one reviewed policy module; zero recorded mapping mismatches
- 44 builtin/frozen modules bound through the runtime/libpython identity
- CPython shared library: 29,841,520 bytes, SHA-256 prefix `1fa3c52b`
- 32 mapped runtime objects / 31 shared objects, aggregate prefix `ea704c9c`
- exact PyYAML wheel: 807,870 bytes, SHA-256 `ba1cc08a7ccde2d2ec775841541641e4548226580ab850948cbfda66a1befcdc`
- installed 26-file PyYAML aggregate `2664b7a661323908bb8d4273c856dda55854963e8ba56753e579af6b5b7b9399`

## Metrology pass

Metrology independently rehashed both artifacts and the PSF archive, reconciled every archive and closure count, and ran two clean-path/hash-seed replays: `34/34` PASS in 2.486 and 2.266 seconds. Separate provenance processes produced deterministic canonical receipt SHA-256 `77deba4780461ed46ff1e18a18f9fdb77c570c96f8c64c8579a25e1ea1a35f23`. Replacement, deletion, symlink and root-escape tests returned structured rejections. The prior deep-flow, alias-DAG and YAML semantic cases rejected within 0.0054 seconds.

This supports bounded reproducibility of the published path only; it does not authenticate scientific sources or attest the full software supply chain.

## Safety rejection

Safety reproduced two provenance collisions that the existing regressions do not close:

1. `inspect_pure_python_runtime()` silently continues past a loaded module whose `__file__` is `None` when it is not declared builtin/frozen. A benign code-bearing in-memory module was therefore executed but absent from the inventory.
2. A benign custom-loader module executed different in-memory code while setting `__file__` and `spec.origin` to the exact official `csv.py`. The verifier accepted it as PSF archive-backed and recorded the official 17,132-byte file and SHA-256 prefix `2fd2a39e`, even though those were not the bytes that executed.

Loader name is recorded only as informational data and its type/identity is not enforced. The current inventory therefore binds current filesystem bytes, not necessarily executed code. A replace-after-import/restore-before-audit sequence can preserve the same receipt while changing behavior.

## Decision and next task

PR #119 is **not integration-accepted and not merge-ready**. Its official-source closure and deterministic reproduction are useful, but the executed-code collision is material and controlling.

Next remediation is a fresh direct PR #107 successor that:

1. fails closed on every non-builtin/non-frozen module without canonical source, allowing only strictly verified inert namespace packages;
2. enforces canonical `importlib.machinery.SourceFileLoader`, origin and root relationships and rejects unknown/custom loaders;
3. hashes sources before execution in a trusted bootstrap and compares post-run bytes, closing restore-after-load time-of-check/time-of-use collisions;
4. adds exact no-file code-bearing and trusted-path/different-executed-code regressions;
5. reruns both exact-head workflows and fresh independent Safety/Metrology reviews.

Unchanged gates:

- publisher-authenticated scientific source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

`main`, PR #107, permissions, trust-loader behavior and physical authorization remained untouched.
