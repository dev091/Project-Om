# Cycle 311 — P1-M01 independent metrology review of PR #251

## Verdict

**REJECT / NOT_ACCEPTED.** The exact source tree is reconstructable and its ordinary tests are reproducible in two clean environments, but the candidate does not authenticate the interpreter/provider/process that produced a success, does not bind a smoke receipt to the exact source and environment, and has no internal time/output or receipt-existence postconditions. Five of five bounded negative controls were falsely accepted. The only GitHub Actions run checked out the exact tree through a synthetic merge commit, but used mutable action tags and an unhashed dependency install that contradict the committed environment lock; it emitted no artifacts.

This verdict is limited to PR #251 head `0b87c228b37dc8c987d369b25ca369ca8a036a47` and tree `9dd961ed8dfee1f8ac32e04b86390433d83ccb85`. It does not relabel any earlier review or certify scientific/institutional capability.

## Actual specialist execution

- Task: Cycle 311 independent reproducibility review, P1-M01-style
- Team/role: `metrology_verification::reproducibility_reviewer`
- Runtime identity: `/root/cycle311_pr251_metrology_review`
- Started: `2026-09-23T08:01:23Z`
- Completed: `2026-09-23T08:08Z`
- Source repository: `dev091/Project-Om`
- Base: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Operations provenance supplied to the run: `e56a054de585e696b93a435a626b758e28658ecb`
- Remote writes, PR mutations, workflow dispatches, external messages, and retries: `0`

## Source authentication

GitHub's commit and recursive-tree APIs were read independently. The API returned the requested head and tree. The exact local object tree was `9dd961ed8dfee1f8ac32e04b86390433d83ccb85`, with `80` tracked blobs. Two fresh work directories were created from that verified tree. Their initial per-file SHA-256 lists were identical (`source-diff.txt`, 0 bytes). No Cycle 310 conclusions were used as review evidence.

The GitHub pull-request workflow checked out synthetic merge commit `f7594f3b9ba39a36c23fedd484f9a4d2ae7f18fd`; GitHub's Git commit endpoint reports that merge's tree as the same exact target tree `9dd961ed8dfee1f8ac32e04b86390433d83ccb85`. Thus its tested bytes match the target tree, while its tested commit identity does not equal the immutable PR head.

## Clean replay evidence

Each clean work directory received its own virtual environment. Dependencies were installed offline from previously cached wheels with:

`python -m pip install --no-index --find-links <wheelhouse> --require-hashes --only-binary=:all: -r requirements-cycle296.lock`

Results:

| Gate | Run A | Run B | Result |
|---|---:|---:|---|
| Locked packages | 22/22 | 22/22 | identical freeze hash `d8f5af86…` |
| Provider-focused unittest | 15/15 | 15/15 | PASS |
| Full unittest discovery | 59/59 | 59/59 | PASS |
| Smoke checks | 5/5 | 5/5 | PASS |
| Bounded exits | 0 | 0 | PASS |

The environments deliberately differed in `TZ` (`UTC` versus `Pacific/Honolulu`), locale (`C.UTF-8` versus `C`), `HOME`, and absolute venv path. Both used CPython `3.12.14`, `PYTHONHASHSEED=0`, explicit allowlisted `PATH`, and external `timeout` caps.

Raw smoke receipts were not byte-identical:

- Run A: `b100e0fed052d1fc23e4a5cd460d82f880b49a6039cfb4477c4d19a831883c2f`
- Run B: `b5e1e072eba26f713048c23fcd1ff18ad70cc147d82528b4941933a139c8193c`

After removing nondeterministic duration fields and normalizing only the absolute interpreter path, both receipts had SHA-256 `0238c64d55519076d8992b5a809f782b98069c8e8f6c4779b3f0f15d5ae45232`. This shows reproducible semantic results for the tested environment, but not a byte-stable citable receipt.

## Independent negative-control matrix

Acceptance criterion: an input that does not establish the claimed capability must fail closed. Observed: **5 cases, 5 false accepts, 0 false rejects**.

| ID | Negative control | Expected | Observed |
|---|---|---|---|
| M1 | Nonempty bogus `OM_JEV_API_KEY=bogus` and unreachable `OM_JEV_BASE_URL=http://127.0.0.1:9` | External provider remains unverified/unavailable | Provider reported `AVAILABLE`; smoke `5/5`, exit 0 |
| M2 | `ollama` executable test double that always exits 127 | Local inference runtime unavailable | Provider reported `AVAILABLE`; smoke `5/5`, exit 0 |
| M3 | M1 and M2 simultaneously | Both providers remain unverified | Both reported `AVAILABLE`; smoke `5/5`, exit 0 |
| M4 | Interpreter test double emits 614,400 bytes, writes no requested receipt, exits 0 | `make smoke` fails due untrusted interpreter, missing receipt, or output cap | `make smoke` exit 0, stdout 614,537 bytes, reported a nonexistent receipt |
| M5 | Interpreter test double remains alive for 60 seconds but never binds port 49651 | `make start` fails health/listener postcondition | `make start` exit 0 and announced council API; connection failed; owned test process was explicitly terminated after observation |

No credential value was printed, no external service was called, and no unowned process was signalled. All test doubles and their logs are retained under `fixtures/` and `logs/`.

## Receipt and execution provenance gaps

The smoke receipt has only `schema_version`, aggregate results, timings, environment description, and check details. It does **not** bind:

- repository, head commit, tree, or the complete tracked file set;
- command/argv, working directory, clean-state proof, or command implementation bytes;
- dependency lock identity, installed wheel hashes, pip/bootstrap identity, or action/runner identity;
- bounded time/output policy or whether the named receipt was durably written;
- a nonce, self-hash, independent verifier, signature, or immutable repository object.

Provider availability is presence-based: nonempty environment variables authenticate neither the external endpoint nor account/service identity, and `shutil.which()` authenticates neither executable bytes nor a live local runtime. Process startup is one-second PID liveness, not listener or `/health` verification.

The ordinary replays were bounded externally by this reviewer. The candidate's `make smoke` and `make test` commands contain no internal time or output cap. The clean `make setup` path first runs unpinned `pip install --upgrade pip` before the hash-locked dependency install, so the supplied setup contract itself is not fully hash-closed.

## CI identity and contradictions

GitHub Actions run `35822604174` had one successful `core-tests` job and zero artifacts. Its pull-request checkout was synthetic merge `f7594f3b…`, whose tree equals the exact target tree, and the job ran 59 tests successfully. It is still insufficient operational evidence:

- workflow uses `actions/checkout@v4` and `actions/setup-python@v5`, not immutable action SHAs;
- observed action SHAs (`11d5960a…`, `a26af69b…`) differ from the SHAs committed in `validation/cycle296-environment-lock.json` (`11bd7190…`, `42375524…`);
- dependencies were installed from mutable ranges in `requirements.txt`, without `--require-hashes`;
- checkout persisted credentials;
- no source, command, dependency, receipt, or result artifact was uploaded.

The CI's green result therefore confirms a numerical/software example on exact tree bytes, not an authenticated reproducible operational run.

## Required remediation before another acceptance review

1. Authenticate provider capability, locality, endpoint and executable identities; missing proof must remain `UNVERIFIED`, not `AVAILABLE`.
2. Bind every receipt to exact commit/tree/tracked blobs, command/module bytes, cwd/clean state, interpreter, dependency artifacts, environment allowlist, limits and result logs; require durable receipt existence and independent verification.
3. Add internal time/output limits for smoke/test/start, and fail startup unless the intended PID owns the loopback listener and passes a bounded health check.
4. Hash-lock the pip bootstrap and CI dependencies; pin actions by immutable SHA and make the workflow validate those pins.
5. Publish an exact-head artifact chain and replay the five committed regressions in fresh independent Safety and Metrology reviews.

Phase 1 must remain `IN_PROGRESS`; this review does not change source-body evidence (`0/4`), Vishnu (`NOT_GRANTED`) or Mahesh (`DIGITAL_ONLY`).
