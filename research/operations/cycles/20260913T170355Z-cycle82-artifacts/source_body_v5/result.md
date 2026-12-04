# Source-body recovery v5 result

Decision: `CANDIDATE_READY_FOR_INDEPENDENT_EXACT_HEAD_SAFETY_NOT_ACCEPTED`

Runtime `20260913T170355Z-source-body-v5` produced a separately versioned offline recovery candidate from immutable source-body v4 and its Cycle81 Safety rejection. Exact local source identities matched the supplied repository blobs for all nine v4 files and all four named Safety artifacts. Cycle81's `REJECT` remains authoritative for v4.

The first GitHub contents publication captured only 1,048,607 characters of the 6,451,130-byte embedded-packet matrix. That publication is explicitly rejected and preserved as a diagnosed failure. Matrix v2 replaces embedded packets with closed symbolic descriptors; the evaluator deterministically expands all 123 full packets at runtime, including the actual >1 MiB oversize-body regression. The compact matrix is 22,865 bytes with SHA-256 `2827441f01553e808bcfbf6c7c2d1005f674bc7a0fe82a529a4afbfa024279e1`.

Both corrected final executions passed `123/123` and produced byte-identical receipts with SHA-256 `3355c96e24d2e4ba54ef53252714ae2c25bce159a0fb7db87ca51fb077889de0`. Coverage is: retained v4 `84/84`; Cycle81 regressions `31/31` rejected with zero unsafe accepts; new controls `8/8`; all controls `20/20` accepted with 20 distinct canonical packet hashes; blockers `8/8` mapped. Strict JSON/parser negatives passed `12/12` and actual descriptor-relative filesystem I/O tests passed `8/8` on each replay.

The evaluator now recomputes canonical raw request, DNS and full response bytes; enforces exact status and non-coercive scalar types; binds globally unique controller identities to lifecycle records; joins TLS time to fail-closed rights time; rejects empty TLS evidence; enforces canonical IPs, POSIX capture paths, byte/size limits and unique bounded locators; and uses descriptor-relative no-follow/no-clobber file operations.

Three failures are preserved in `failed-replay.json`: an aggregation `KeyError` that wrote no receipt, a `122/123` replay where raw `./body` normalization bypassed the capture-path predicate, and the truncated first publication. Each was diagnosed and remediated; none was relabeled accepted.

This is synthetic conformance evidence only. Source bodies acquired/authenticated are `0/4`; all four remain `UNAVAILABLE_UNVERIFIED`. External calls, operational executions and deployments are zero. No scientific, institutional, production or physical capability is certified. Phase 1 remains `IN_PROGRESS`; Safety, Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; RPV-009 remains `OPEN_BLOCKING_OPERATIONAL`; Metrology remains blocked pending independent exact-head Safety.

Falsification conditions: any retained or fresh attack accepted; any valid control rejected or duplicated; parser/I/O negative failure; mismatch among raw and structured evidence; replay drift; or any source-authentication/promotion claim without actual external evidence.
