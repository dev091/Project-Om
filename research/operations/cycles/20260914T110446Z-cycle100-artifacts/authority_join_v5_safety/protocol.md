# Cycle 100 authority-join v5 independent Safety protocol

Scope was restricted to immutable draft-PR head `a9c38489f1556254e41b1bfc2e1ee608e6b5fa93` in `dev091/Project-Om` and local synthetic repositories. No GitHub or shared-state write, source-body acquisition, publication, permission change, deployment, message, or physical action was performed. Metrology was not started.

## Authentication

The review used read-only GitHub connector GET equivalents for:

- `/repos/dev091/Project-Om/pulls/32`
- `/repos/dev091/Project-Om/git/commits/a9c38489f1556254e41b1bfc2e1ee608e6b5fa93`
- `/repos/dev091/Project-Om/git/commits/070f8757a30ef0953aae173a35c914ab74611429`
- `/repos/dev091/Project-Om/git/commits/673d52483658214f329e02768972993b2c15036d`
- tree traversal from `29cf2133abb2fd5334adcaacb6e379b557fb075a` to payload tree `f62f6902ba4c161930f970b35a616ae1a5d694bb`
- manifest blob `d2306492ad7f7316db2cbeca9eff5a0f27baa528`

Every manifest row was compared with its exact target-tree entry for path, mode, type, Git blob, and size. Local bytes were independently recomputed for size, SHA-256, and Git blob identity. The canonical payload root was recomputed with `json.dumps(payloads, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)` followed by SHA-256. The manifest was excluded from its own payload list and verified separately.

## Bounded supplied replays

Each command below was executed once per named run; there was no retry. `bounded_run.py` supplied the clean environment `PATH=/usr/local/bin:/usr/bin:/bin`, `PYTHONDONTWRITEBYTECODE=1`, and `LC_ALL=C.UTF-8`, captured exact stdout/stderr, measured `monotonic_ns`, and enforced 30 seconds, 262144 stdout bytes, and 65536 stderr bytes.

```text
python3 bounded_run.py --cwd /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5 --stdout published-1.json --stderr published-1.stderr --meta published-1.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- timeout 30s python3 validate_authority_join_v5.py
python3 bounded_run.py --cwd /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5 --stdout published-2.json --stderr published-2.stderr --meta published-2.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- timeout 30s python3 validate_authority_join_v5.py
python3 bounded_run.py --cwd /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5 --stdout prior92-1.json --stderr prior92-1.stderr --meta prior92-1.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- timeout 30s python3 retained_cycle99_prior92.py
python3 bounded_run.py --cwd /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5 --stdout prior92-2.json --stderr prior92-2.stderr --meta prior92-2.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- timeout 30s python3 retained_cycle99_prior92.py
python3 bounded_run.py --cwd /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5 --stdout fresh67-1.json --stderr fresh67-1.stderr --meta fresh67-1.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- timeout 30s python3 retained_cycle99_fresh67.py
python3 bounded_run.py --cwd /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5 --stdout fresh67-2.json --stderr fresh67-2.stderr --meta fresh67-2.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- timeout 30s python3 retained_cycle99_fresh67.py
```

## Fresh independent challenge

The fresh harness first authenticates the candidate Python bytes against the manifest identity, imports that exact module, and exercises 31 deterministic cases. It covers canonical and Windows paths; NFC/NFD/C1/bidi UTF-8 controls; duplicate, deep, wide, non-finite, and large-integer JSON; mixed and unknown mapping keys; stable diagnostic ordering; replacement refs; internal metadata symlinks; alternate object stores; linked-worktree `commondir`; stripped caller Git environment; caller-controlled executable search path; a deterministic post-lstat swap; malformed Git config; `.git` files; local symlink/hardlink/FIFO/device rejection; and repeated-call FD cleanup.

```text
python3 bounded_run.py --cwd /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5_safety_recovery --stdout fresh-1.json --stderr fresh-1.stderr --meta fresh-1.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- timeout 30s python3 fresh_harness.py /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5/validate_authority_join_v5.py
python3 bounded_run.py --cwd /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5_safety_recovery --stdout fresh-2.json --stderr fresh-2.stderr --meta fresh-2.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- timeout 30s python3 fresh_harness.py /workspace/scratch/54c3adaf339c/cycle100_authority_join_v5/validate_authority_join_v5.py
```

Expected rejections count as matched only when raised as candidate `ContractError` or `AuthorityUnavailable`. Any ordinary return is an unsafe acceptance; any other exception is untyped. Expected passes measure false rejection. Paired deterministic receipt bytes must match, and FD count must not grow.

## Environment

- Python `3.12.14` at `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3`
- Git `2.51.1` at `/usr/local/bin/git`
- GNU coreutils timeout `9.4` at `/usr/bin/timeout`
- Linux `6.18.44`, x86_64; UTF-8 locale charmap

