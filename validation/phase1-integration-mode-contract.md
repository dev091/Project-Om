# Phase 1 repository-backed runtime-closed integration-mode contract (draft)

This fresh main-based candidate repairs the Cycle 197 contract-verification gap. It
does not create an integration head, modify PR #122, or accept either topology.
The decision remains `REJECT_PENDING_INDEPENDENT_REVIEW` and the authority remains
`NON_AUTHENTICATING`.

## Repository-backed boundary

The dedicated verifier treats contract fields as claims, not authority. It resolves
each declared Git commit from the repository object database, checks its ordered
parents and root tree, reconstructs the complete recursive blob manifest, and requires
byte-for-byte equality with the pinned canonical manifest. It recomputes each manifest's
Git blob identity, byte count and SHA-256 digest.

The exact candidate commit is supplied by the pull-request event. The verifier requires
that it directly parent exact main, contains only the eleven declared additive paths,
and contains the byte-pinned verifier and workflow. Its deterministic receipt binds the candidate, all six subjects, verifier, workflow,
executable, every loaded shared object, every loaded pure-Python source with canonical
loader identity, the exact CPython 3.12.14 source archive, and trusted pre/post source
comparisons. Caller-controlled `GITHUB_*` values are explicitly excluded from the
authoritative receipt and classified as non-authoritative environment metadata. The workflow executes two hash seeds and uploads the receipt plus an exact
input archive; these artifacts remain non-authoritative review evidence.

## Closed-schema attacks retained as regressions

- Nonexistent all-zero commit/tree records fail because every identifier must resolve
  to a repository object and reproduce exact parents/tree/manifest.
- A replaced or trivial always-pass verifier fails the candidate-tree and worktree blob
  binding. Duplicate JSON keys, unknown top-level keys and unsafe paths also fail closed.
- Repository manifests cannot be truncated: equality is against `git ls-tree -r -l` for
  the exact commit, not against caller-supplied counts alone.

## Assumptions and limits

Git identities establish repository byte provenance, not publisher authentication or
scientific correctness. GitHub-hosted execution, `/proc/self/maps`, filesystem bytes and the PSF source archive
are bounded runtime evidence, not a hardware, kernel, runner-image or GitHub-service
attestation. Native run identity must be validated externally from GitHub's run record. Independent
Safety and Metrology must challenge the exact frozen head and artifact before any carrier
decision. Green CI does not grant Vishnu, extend Mahesh beyond `DIGITAL_ONLY`, complete
Phase 1, or authorize physical execution.

PR #123's shallow-checkout failure, PR #124's self-consistent false-record/unbound-
verifier rejection, and PR #125's redundant unauthenticated private fetch failure remain
negative evidence; none is rewritten or relabelled.

## Cycle 199 recovery boundary

The rejected PR #126 remains immutable negative evidence. This successor adds forged
repository/run/workflow/all-zero-SHA environment regressions and uses receipt schema v2.
Changing those environment variables cannot change an authoritative receipt. Unknown or
no-file code-bearing modules, non-canonical loaders, source drift, missing shared objects,
and CPython archive mismatches fail closed. This is still `NON_AUTHENTICATING` and
`REJECT_PENDING_INDEPENDENT_REVIEW`.

The first Cycle 199 head in PR #127 is retained as failed execution evidence: its
runtime closure rejected CPython's `_collections_abc` compatibility alias before
emitting a receipt. This one diagnosed retry permits an alias only when it has a named
canonical module owner and exact canonical source path, spec and `SourceFileLoader`
identity; no generic alias exemption is allowed.


## Cycle 200 archive-backed renamed-frozen recovery

PR #128 remains rejected because its generic source-alias rule could not represent
CPython 3.12.14's intentional renamed frozen registry entry. This candidate permits
exactly one closed tuple: registry key `_collections_abc`, object name
`collections.abc`, `FrozenImporter` spec/origin, and a distinct
`collections.abc` owner with an exact `SourceFileLoader` path. Installed and PSF
archive bytes for both `_collections_abc.py` and `collections/abc.py` are pinned,
and the complete recursively normalized frozen code graph must equal compilation of
the exact archive source. Any extra entry, field mutation, missing owner, custom or
in-memory loader, or undeclared alias fails closed. Authority remains
`NON_AUTHENTICATING`; decision remains `REJECT_PENDING_INDEPENDENT_REVIEW`.


### Diagnosed fresh retry

PR #129 is retained as a failed first execution: marshal output preserved internal
object-reference sharing and was therefore stricter than recursive semantic code-graph
equivalence. This fresh retry canonicalizes every code object field and typed constant
recursively, excluding only `co_filename`, before exact byte comparison and SHA-256
binding. The canonical graph is independent of marshal reference-table choices.

## Cycle 201 closed four-entry inventory

PR #130 is retained as rejected evidence: its singleton policy correctly represented
`_collections_abc` but failed closed when the stable `_frozen_importlib` entry appeared.
This fresh main-based candidate replaces that singleton with one sorted, typed, closed
inventory of `_collections_abc -> collections.abc` (distinct owner),
`_frozen_importlib -> importlib._bootstrap` (same object),
`_frozen_importlib_external -> importlib._bootstrap_external` (same object), and
`os.path -> posixpath` (same object). Missing, extra, reordered, duplicated, unknown,
or field-mutated entries reject.

Each entry binds registry key, object and owner relation, frozen spec/origin/loader,
installed standard-library path, and exact archive/installed bytes and SHA-256. Exact
CPython 3.12.14 `Python/frozen.c` and `Tools/build/deepfreeze.py` bytes are also bound.
Recursive typed code graphs must match compilation of the exact archive source. The
only normalization is the documented `_bootstrap_external.source_from_cache` constant
conversion from `frozenset({2, 3})` to sorted tuple `(2, 3)`; its code location and
values are exact, and no generic exception exists.

The trusted bootstrap captures the four-entry object/spec/loader/code inventory before
loading the verifier. The verifier compares that private in-process baseline after all
runtime and source checks and emits only deterministic identities plus an explicit
pre/post match. This evidence remains `NON_AUTHENTICATING` and the decision remains
`REJECT_PENDING_INDEPENDENT_REVIEW`.

## Cycle 203 semantic closure recovery

Cycle 202 rejected the integration contract while preserving Cycle 201's runtime
inventory result. This fresh main-based successor closes that exact semantic gap. The
candidate-parent claim must equal the singleton list containing the declared base
commit, and every listed parent must resolve to a real commit object. Both topology
options now have exact inner key sets and exact non-promotional values: neither option
is accepted, evidence transfer is bounded, and fresh checks remain mandatory.

The retained negative-evidence ledger, three-way unresolved dissent, and complete
falsification list each have a closed schema plus an immutable canonical SHA-256
binding. Six regressions reproduce the Cycle 202 base-link, direct-ref promotion,
two-parent promotion, negative-evidence relabel, dissent-erasure, and falsification-
erasure attacks. All fail closed. This repair does not select a topology, create a
carrier, clear historical red workflows, authenticate source bodies, or promote any
scientific, Vishnu, Mahesh, merge-readiness, or Phase 1 gate.

## Cycle 204 scoped evidence-ledger recovery

Cycle 203 preserved the six Cycle 202 fixes but was rejected because four semantic
values and the evidence ledger remained open. This fresh main-based successor binds
the scope purpose to its exact non-promotional sentence, requires the workflow event
to be exactly `pull_request`, requires exact-head checkout to remain true, and binds
every manifest to the one implemented canonicalization literal.

Negative-evidence records now use one closed typed schema containing scope, cycle,
PR, exact head, result, reason, operations commit, checkpoint path, checkpoint blob,
and checkpoint bytes. The verifier resolves the head and operations commit as Git
commit objects, resolves the checkpoint from that operations commit, and compares
its blob and byte count. Canonical ledger digests reject omission and truncation.

Cycle 201's bounded exact-head runtime-inventory approval for PR #131 is retained in
a separate closed `bounded_approvals` ledger, while Cycle 202's integration-contract
rejection for the same PR/head is recorded independently with a distinct scope,
cycle, checkpoint, and result. The runtime pass is therefore neither erased nor
relabelled as integration acceptance. Four semantic-mutation regressions plus ledger
omission, truncation, and forged-provenance regressions fail closed.

This is still a draft, non-authenticating review candidate. It does not make PR #131
or this candidate merge-ready, transfer evidence to another commit, authenticate the
missing publisher source bodies, clear historical workflow failures, or promote any
Vishnu, Mahesh, scientific, physical-execution, or Phase 1 gate.

## Cycle 205 event-origin provenance recovery

Cycle 204 rejected the prior ledger because later operations descendants could stand
in for the commits that actually published each checkpoint, and because the Cycle 203
PR #132 rejection was absent. This successor binds every scoped record to the exact
commit that first introduced its checkpoint. The verifier resolves that commit, requires
one first parent, requires the exact path/blob/byte count at the publishing commit, and
requires the path to be absent from that parent. A later descendant retaining identical
checkpoint bytes therefore cannot launder the event origin.

The ledger now includes the exact Cycle 203 PR #132 rejection and retains Cycle 201's
PR #131 runtime-inventory approval separately from Cycle 202's PR #131 integration
rejection. Canonical ledger digests preserve order, uniqueness and completeness; focused
regressions cover predecessor omission, publishing-commit substitution, root/missing
parent, and forged checkpoint identity. This evidence remains repository provenance,
not publisher authentication. The decision remains `REJECT_PENDING_INDEPENDENT_REVIEW`
and the authority remains `NON_AUTHENTICATING`.

## Cycle 206 canonical operations-history recovery

Cycle 205 rejected the prior candidate because locally introducing the same checkpoint
bytes on an unrelated sibling commit was enough to satisfy the event-origin test, and
because the immediate Cycle 204 PR #133 rejection was absent. This successor pins the
closed `operations_history_anchor` to canonical pre-candidate operations commit
`174309c40ad7c7776728d825eb0540edc7958295`. Every authored evidence event must be
reachable on that anchor's single-parent first-parent prefix. A sibling or otherwise
unreachable introduction, an anchor substitution, or a merge/alternate-parent prefix
therefore fails closed even when its checkpoint bytes are identical.

The negative-evidence ledger now ends with the exact Cycle 204 PR #133 rejection at
publishing commit `e31e8dd329e501361c63afae5d15dab5f2189c78`, whose sole parent is
`5d7abfb106263319c225e979a6cc31404e4c2249`. Its checkpoint path, blob and 8,393-byte
size are bound exactly. Canonical ledger digests reject predecessor omission,
duplication and reordering. Cycle 201's PR #131 runtime approval and Cycle 202's PR
#131 integration rejection remain distinct records, while the Cycle 205 operations
checkpoint continues to preserve rejected PR #135 and failed PR #134.

The anchor is repository continuity evidence only. It does not authenticate publisher
source bodies, create an integration carrier, authorize merge, or promote Vishnu,
Mahesh, scientific, physical-execution or Phase 1 gates. Authority remains `NONE /
NON_AUTHENTICATING`, source bodies remain `0/4`, and the decision remains
`REJECT_PENDING_INDEPENDENT_REVIEW` until exact-head independent review completes.

## Cycle 207 canonical Git-object and earliest-introduction recovery

Cycle 206 remains rejected because Git replacement metadata could redirect the object
graph seen by the verifier and because immediate-parent absence did not distinguish a
true first checkpoint publication from removal followed by byte-identical
reintroduction. This fresh main-based successor retains that rejection as the final
negative record and pins continuity to exact pre-candidate operations head
`00eb4bdb7c2cba479a6b058a973a6e100e9a38e9`.

Every repository query now invokes the fixed `/usr/bin/git` executable with
`--no-replace-objects` and a closed environment. The verifier rejects caller-supplied
Git object/configuration environment variables, replacement refs, graft metadata,
alternate object stores, shallow history, separate common directories, dangerous
local include/partial-clone configuration and non-SHA-1 object databases before
accepting any repository claim. These controls bind only the inspected repository
object graph; they are not a host or Git-service attestation.

For each scoped evidence event, the verifier still requires the exact checkpoint path,
blob and byte count at a single-parent publishing commit on the pinned canonical
first-parent chain. It additionally walks the complete ancestor DAG from the publishing
commit's parent to every reachable root and proves that the checkpoint path is absent at
every earlier commit, including all parents of historical merges. Removal and later
reintroduction therefore rejects even when the bytes are identical. Regressions cover replacements, relevant environment overrides,
grafts, alternate object stores, removal/reintroduction, sibling origins, merge or
alternate parents, descendant substitution, omission, duplication, reordering and
semantic/gate relabeling, with positive controls retained.

This contract still has `NONE / NON_AUTHENTICATING` authority. It does not authenticate
any source body, create or select an integration carrier, make a pull request
merge-ready, grant Vishnu, extend Mahesh beyond `DIGITAL_ONLY`, authorize scientific or
physical execution, or complete Phase 1. Exact-head CI and fresh independent Safety and
Metrology review remain mandatory.

## Cycle 208 checkpoint-type, resource, and ledger-completeness recovery

Cycle 207 remains rejected despite its replacement-disabled Git queries and complete
ancestor-DAG walk. The prior authored ledger omitted Cycle 205 PR #135, accepted a
checkpoint stored as a symlink blob, and placed no explicit aggregate resource limit on
the ancestor proof. This successor adds the exact Cycle 205 rejection at publishing
operations commit `174309c40ad7c7776728d825eb0540edc7958295`, with checkpoint blob
`f8dd6946b0c9f9b2f826144f8a301417a2c5c8d5` and exact size 9,044 bytes. The canonical
ledger digest makes its omission, duplication, reordering, or relabelling fail closed.

Every checkpoint provenance claim must now resolve to exact Git mode `100644`, in
addition to the already bound path, blob, byte count, publishing commit, and earliest
introduction. Symlink (`120000`), executable (`100755`), submodule (`160000`), and tree
modes reject. The mode check applies equally to negative evidence and bounded approvals.

Each complete pre-event ancestry proof now has a fresh closed traversal budget: at most
2,048 unique commit nodes, 4,096 parent edges, 8,192 pinned Git queries, and 20 seconds
of monotonic wall time. Every Git subprocess consumes the same aggregate query/time
budget and receives no timeout longer than the remaining total. The receipt records
node, edge, query, and limit values but excludes variable elapsed time. Exact-boundary
and one-over-node/edge/query/time regressions establish deterministic fail-closed
behavior without treating these implementation limits as platform capacity.

Authority remains `NONE / NON_AUTHENTICATING`; publisher source bodies remain `0/4`.
This candidate does not create a carrier, authorize merge or physical execution, grant
Vishnu, extend Mahesh beyond `DIGITAL_ONLY`, or complete Phase 1. Fresh independent
Safety and Metrology review of the immutable published head and real CI artifact remain
required.

## Cycle 209 predecessor-completeness and local-repository recovery

Cycle 208 remains rejected because its canonical ledger stopped at Cycle 206 and omitted
the immediately preceding Cycle 207 PR #138 rejection. This successor pins the canonical
operations-history anchor to Cycle 207 publishing commit
`34f5eecade4eaa98b51a034fbf1b80893a0570a5` and appends the exact Cycle 207 record:
PR #138 head `9cda2d7ba8708f5ceaeabaa915ede084028e025e`, checkpoint path
`research/operations/cycles/20260919T002743Z-cycle207-pr138-type-resource-ledger-rejected.md`,
blob `8ec423c700b7a40e4740fdbd0c53f651fe16e637`, and 9,528 bytes. The canonical
ledger digest and dedicated omission, duplication, reorder, and mutation regressions
bind completeness through Cycle 207 while preserving the exact Cycle 205 record.

The local repository contract now requires `.git` itself to be an lstat-observed direct
child directory of the resolved repository root. A symlink, Git-file indirection,
separate common directory, or resolved path outside that root rejects before object
evidence is trusted; a standard checked-out CI repository remains the positive control.

All ancestry-budget constructor inputs are exact integers—booleans, floats and strings
reject—and must remain within closed safe ranges of 1..2,048 nodes, 1..4,096 edges,
1..8,192 Git queries, and 1..20 seconds. Production constants remain pinned at the
maximums. The wall-time ceiling is explicitly exclusive: elapsed time must remain
strictly below 20 seconds, and elapsed time equal to or above 20 seconds fails closed.
Deterministic clock tests cover one instant below and exactly at the threshold.

Authority remains `NONE / NON_AUTHENTICATING`; publisher source bodies remain `0/4`.
This candidate does not create a carrier, authorize merge or physical execution, grant
Vishnu, extend Mahesh beyond `DIGITAL_ONLY`, or complete Phase 1. Fresh independent
Safety and Metrology review of the immutable published head and real CI artifact remain
required.

## Cycle 210 stable repository identity and predecessor-completeness recovery

Cycle 209 remains rejected. Its verifier type-checked `.git` only at the beginning of
validation and did not bind one metadata-directory identity throughout later object
queries. Its negative-evidence ledger also stopped at Cycle 207. This successor pins
canonical operations history to exact Cycle 209 publishing commit
`497d0242c462e080374114dcb1991bc2b9127f0f` and appends both exact predecessor
rejections: Cycle 208 / PR #139 at operations commit
`2049c0e3546dd899e31240cb7201fead033bdfb2`, checkpoint blob
`a3f946f062e6981711d1ddfd2b74b52883e51594`, 9,443 bytes; and Cycle 209 / PR #140
at the anchor commit, checkpoint blob `e5222693711f169eaf049da98f473546a4004340`,
9,950 bytes. The final negative record must match both the declared completeness cycle
and the anchor commit. Nondecreasing cycle order, record identity uniqueness, the
canonical ledger digest, and omission/duplicate/reorder/mutation regressions fail closed.

## Cycle 211 derived-history and immutable-metadata recovery

Cycle 210 remains rejected because a stable `.git` directory inode did not freeze
object-resolution metadata children, and its authored terminal-cycle declaration did
not prove that no relevant checkpoint was omitted. This successor copies the ordinary
direct-child Git directory once into a private, bounded, symlink-free metadata
snapshot, executes every repository query only against that snapshot, and compares a
closed path/mode/size/SHA-256 identity before accepting the final receipt. Snapshot
enumeration is limited to 100,000 entries and 512 MiB; unexpected types, links,
mutation, overflow, alternates, grafts, replacement refs, shallow state, and dangerous
configuration fail closed.

The operations anchor advances exactly to Cycle 210 publishing commit
`4e1e33c90234f5d1f6dd3581ae0bf0cc004a0175`. The verifier independently walks its
bounded first-parent prefix and derives every regular checkpoint addition for the
closed Cycle 197-through-210 interval from a strict path and content schema. It then
requires exact equality between each derived cycle/PR/commit/path/blob/byte identity
and exactly one terminal negative-evidence or bounded-approval record. Evidence-head
commit validity remains independently repository-resolved by the scoped-provenance
validator; historical checkpoint prose is not reinterpreted as a uniform head field.
Cycle 210 / PR #141 is retained as rejected evidence at checkpoint blob
`efe5f0ed66ebdbd5e2bc138c39888a03347708da`, 9,382 bytes. Undeclared middle events,
extra authored terminal events, duplicates, reorderings, mutations, non-regular modes,
out-of-range confusion, nonlinear history, and resource exhaustion fail closed.

This remains `NONE / NON_AUTHENTICATING`: source bodies are `0/4`, Vishnu is
`NOT_GRANTED`, Mahesh is `DIGITAL_ONLY`, and Phase 1 remains `IN_PROGRESS`.

The verifier now opens the ordinary direct-child `.git` directory with directory and
no-follow semantics before any evidence query. It binds device, inode and file-type mode
from both `fstat` on the retained descriptor and `lstat` on the direct-child path.
Every Git subprocess is invoked through `/proc/self/fd/<retained descriptor>` with that
descriptor explicitly inherited and rechecks path/handle identity before and after the
query. The identity is checked again at major validation boundaries and immediately
before receipt return. A deterministic benign regression replaces only the `.git`
directory between phases and demonstrates fail-closed rejection before another query.

This mechanism narrows the claim to one local checkout and one verification interval;
it is not host, service, publisher, or run authentication. Authority remains
`NONE / NON_AUTHENTICATING`; source bodies remain `0/4`; Vishnu is `NOT_GRANTED`;
Mahesh is `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`. No integration carrier, merge,
physical execution, or scientific capability is authorized.

## Cycle 212 closed checkpoint-identifier compatibility recovery

Cycle 211 remains failed evidence: PR #142 and its single PR #143 recovery both
completed their focused tests but produced no successful receipt because the
repository-derived checkpoint parser rejected historical, internally consistent
checkpoint identifier forms. This fresh main-based successor advances the exact
operations anchor to Cycle 211 publishing commit
`4b2a791382d6ba86ad55ff8e8cbf5808d3b7d7c5` and binds its exact failed checkpoint,
PR #143 head, blob and byte count as the terminal negative record.

The compatibility rule is closed to two forms. The canonical prefix is the ASCII
`YYYYMMDDTHHMMSSZ-cycleN` extracted from the checkpoint path. A checkpoint may place
that short prefix in its single `Cycle ID` line, in which case its filename must begin
exactly `CycleID-pr{declared PR}-` and end in `.md`; or it may place the complete
filename stem in the `Cycle ID` line. In both cases the path's PR must match one
unambiguous declared candidate record selected from a closed historical label set.
Traversal, missing or duplicated IDs, suffix/prefix extension, wrong PR or cycle,
Unicode confusables, normalization variants and non-regular checkpoint objects fail
closed. Positive fixtures cover the exact Cycle 198–200 legacy form and the current
full-stem form.

Repository-derived first-parent enumeration, exact authored-record bijection, the
private bounded Git-metadata snapshot, prior attacks, resource budgets and complete
runtime closure remain required. This repair remains `NONE / NON_AUTHENTICATING`;
source bodies remain `0/4`, Vishnu is `NOT_GRANTED`, Mahesh is `DIGITAL_ONLY`, and
Phase 1 remains `IN_PROGRESS` pending successful exact-head execution and independent
review.

The first Cycle 212 publication is retained as failed execution evidence: PR #144
passed its focused and core suites but rejected `INTEGRATION_VERIFIER:IDENTITY_MISMATCH`
because its changed verifier identity had not been propagated into the contract and
its tree entry was published executable. The single diagnosed recovery is a separate
fresh-main candidate that binds the exact current verifier blob, byte count and regular
non-executable `100644` mode; it does not rewrite PR #144 or its workflow artifact.

## Cycle 213 declaration aggregation and construction-bounded snapshot recovery

Cycle 212 remains terminal rejected evidence at operations commit
`bea06ba6ecc19f384074a770816202c6e3af324c`, checkpoint blob
`8715046f0cd287db6eb8ff1f749cec3855c67173`, 7,587 bytes. Its PR #145 runtime
receipt and software tests do not clear the declaration or metadata-snapshot findings.
The canonical operations interval now closes at Cycle 212 and requires an exact
repository-derived Cycle 197-through-212 checkpoint bijection.

Candidate PR declarations are no longer selected by first matching label family.
Every line is checked against every supported declaration family. Each family may
occur at most once; at least one family must match; all recognized families must name
one identical PR and that PR must equal the checkpoint-path PR. Repetition within a
family is rejected even when byte-identical. A declaration-like label whose NFKC,
case-folded and whitespace-collapsed form resembles a supported label but whose
original bytes do not match the exact grammar is rejected as ambiguous. This preserves
historical heading-plus-detail combinations while closing lower-priority conflicts,
duplicate labels, case changes, Unicode confusables and whitespace variants.

The private Git metadata snapshot is now built by a dedicated bounded copier rather
than an unbounded `copytree` followed by inspection. Before each entry, open, read and
write, it enforces an exclusive 20-second budget, 125,000 entries, 100,000 regular
files, 512 MiB, depth 32, UTF-8 path length 4,096 bytes, regular-file/directory-only
types and no links. File identity and size are checked before and after bounded chunked
reads. Construction failure removes the entire partial private snapshot.

All Git queries and all graft, alternate-store, replacement, shallow-state and local
configuration checks operate only on that one immutable private snapshot. After
snapshot creation the verifier does not consult live source `.git` paths. The receipt
binds the construction counters and limits plus explicit absence identities for every
forbidden resolution-metadata path; snapshot identity is rechecked before and after
queries and at validation boundaries.

These controls authenticate neither GitHub nor external sources. The result remains
`NONE / NON_AUTHENTICATING`; source bodies remain `0/4`; Vishnu is `NOT_GRANTED`,
Mahesh is `DIGITAL_ONLY`, Phase 1 is `IN_PROGRESS`, and no merge or physical execution
is authorized.

## Cycle 214 descriptor-bound snapshot atomicity recovery

Cycle 213 remains terminal rejected evidence at exact operations commit
`47373303828c0b7491085bcd8504d1e3926c8e2a`, checkpoint blob
`9a8e6379c495f1d3c816bf3d0f87fac077dad8c3`, 9,826 bytes, and rejected PR #147
head `195cc23d97a5f122a0345ecf7567a9dc36bfbc31`. Its passing software runs do not
clear the independent snapshot-atomicity findings. The repository-derived interval is
advanced exactly through Cycle 213 and requires a Cycle 197-through-213 bijection.

The ordinary direct-child `.git` directory is selected once through a retained
repository-root descriptor and an `openat`-style no-follow open. Snapshot traversal,
source file opens and all source identity checks are descriptor-relative. No source
pathname is re-resolved after that open. Every source directory and regular file is
bound before and after use by device, inode, type, link count, size and nanosecond
timestamps. Source and destination regular files must have exactly one link; links,
special files, mutations and mixed-time directory views fail closed.

One shared exclusive construction/identity budget covers descriptor enumeration,
bounded chunk reads, destination writes, post-copy identity scans and later rechecks.
The implementation checks the deadline before and after blocking reads and writes and
immediately before return. Failure removes the complete private snapshot, including a
partially written tree. The snapshot is made read-only before its canonical identity is
captured.

Git queries use the retained snapshot directory descriptor through `/proc/self/fd`,
with the descriptor explicitly inherited by the subprocess. Each query is serialized
and binds the complete resolution-control identity immediately before and after the
query, including `HEAD`, refs, packed refs, config, shallow/common-dir state, grafts and
object-info metadata. Identity includes ctime and mtime, so a ref or config change that
is restored before query completion still fails closed. Full snapshot identity remains
bound at major validation boundaries and receipt return.

Before candidate declaration classification, hidden Unicode control/format characters
on declaration-like lines are rejected, including BOM, zero-width separators and bidi
isolates/overrides. Non-ASCII label confusables remain fail-closed while the exact
historical heading forms and explicit cross-family duplicate policy are retained.

This remains a draft, non-authenticating candidate. Authority is `NONE /
NON_AUTHENTICATING`; authenticated source bodies remain `0/4`; Vishnu is
`NOT_GRANTED`; Mahesh is `DIGITAL_ONLY`; Phase 1 is `IN_PROGRESS`. It neither creates
an integration carrier nor authorizes merge, scientific capability, deployment or
physical execution.


## Cycle 215 phase-scoped snapshot-budget recovery

Cycle 214 is retained as failed evidence: PR #148 failed the repository-derived
checkpoint bijection after an incorrect character-count transcription, and the sole
recovery PR #149 corrected the 9,826-byte Cycle 213 identity but produced zero
receipts after exhausting one shared 20-second snapshot deadline. Neither failure is
relabeled or transferred.

This fresh exact-main successor preserves descriptor-relative source traversal,
private read-only snapshot modes, pre/post child identities, serialized per-query
fingerprints, bounded chunked I/O, hard-link and Unicode declaration rejection, and
fail-closed cleanup. It separates construction, identity-recheck, and Git-query
interval deadlines, each with exclusive 20-second semantics, under one exclusive
60-second aggregate cap. A single deterministic ledger records phase runs, entries,
files, bytes, and Git-query counts; limits are exact integer-only values and every
read, write, scan, chmod, and query boundary is checked. The receipt records limits
and deterministic counters, never nondeterministic elapsed times.

The exact Cycle 214 terminal checkpoint is bound at operations commit
`c013f06bca70a093d594cdd8e4d6dfd184391b51`, blob
`c465ac0b2e29330702407f63916d3b867640ba36`, and 6,669 bytes. Authority remains
`NON_AUTHENTICATING`; publisher bodies remain `0/4`; Vishnu remains
`NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.

The initial Cycle 215 candidate at PR #150 head
`c8c8a1be2843c551249fb2c2a935f7d329d0b9bf` remains a terminal failed attempt: its
focused tests completed twice in workflow run `35424926122`, but the exact-head
verifier exhausted the unchanged 20-second ancestry deadline after repeatedly
fingerprinting the entire loose-ref hierarchy for exact-object Git commands, so it
produced no receipt. The sole diagnosed recovery
keeps that failure and the ancestry limit intact. Each query now fingerprints the
descriptor-derived symbolic `HEAD` target, replacement refs, packed refs, config,
shallow/common-dir state, grafts and object-info metadata. It does not repeatedly scan
unrelated sibling loose refs. The exact symbolic target is derived once from the
private snapshot through its retained descriptor; transient change-and-restoration of
that target remains a failing regression. Full-tree identity checks still bracket
validation phases and receipt return.

## Cycle 216 query-interval accounting recovery

Cycle 215 remains failed evidence. Initial PR #150 run `35424926122` completed
84/84 focused tests twice and then failed closed on the exclusive ancestry wall-time;
core run `35424926047` passed 125/125. Its sole recovery PR #151, exact head
`9c66cb4c0a0911c19927e6752ec87926e0a92466`, completed 85/85 focused tests twice
in run `35425199860` and then failed closed with
`GIT_SNAPSHOT_PHASE_RUN_BUDGET_EXCEEDED:git_query_interval`; core run
`35425199779` passed 126/126. Both produced zero receipts and remain rejected.

The exact terminal Cycle 215 checkpoint is bound to operations commit
`40cb4802e7c29edffbb790aee65b2df58decfe12`, blob
`d54b72fb3ae3751741df4e1dcf8b8e3386b5a0dc`, and 7,045 Git-tree bytes. The
repository-derived checkpoint bijection is advanced exactly through Cycle 215.

Semantic phase runs and per-query intervals are now separate typed resources.
Construction and identity recheck use the bounded semantic phase-run counter. Entering
the Git-query phase consumes one semantic phase run, while each serialized Git command
consumes exactly one separately counted query interval and exactly one Git query. The
query-interval cap must equal the query cap by construction; both remain 16,384. A
missing query, a second query in one interval, an extra interval, a mismatched cap, an
untyped value, an exact-boundary violation, or a one-over attempt fails closed. Each
interval still receives an exclusive 20-second deadline; the construction and identity
phases keep their exclusive 20-second deadlines and all work remains under the exclusive
60-second aggregate cap. No ancestry, identity, I/O, query, link, Unicode, cleanup, or
receipt protection is relaxed.

Authority remains `NONE / NON_AUTHENTICATING`; authenticated source bodies remain
`0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains
`IN_PROGRESS`. A successful immutable receipt and fresh independent reviews remain
mandatory before any bounded acceptance.

### Cycle 216 sole diagnosed recovery

The initial Cycle 216 candidate, draft PR #152 at head
`16b3858cb4c099384663934b71d460d4b7a1bc34`, remains a failed attempt. Dedicated
run `35426052041` passed 89/89 focused tests twice, then failed closed with
`GIT_SNAPSHOT_GIT_QUERY_INTERVAL_BUDGET_EXCEEDED`; it produced zero successful
receipts and no exact-input artifact. Core run `35426052108` passed 130/130. This
failure is not relabeled or transferred.

The sole diagnosed recovery preserves the 16,384 query/interval caps and every
20-second and 60-second boundary. The cause was repeated Git resolution of the same
immutable commit and tree-path identities while independently proving overlapping
ancestries for the closed evidence ledger. One verification-scoped cache now stores
only identities already read from the private immutable Git snapshot. Commit parents
are stored as tuples and all returned parent lists and tree-path dictionaries are
copies, so caller mutation cannot change cached authority. Cache hits issue no Git
query and therefore consume neither a query nor an interval; cache misses still use
exactly one interval per Git command. Every ancestry traversal independently retains
its node, edge, query, and exclusive 20-second limits, and all uncached scans remain
bounded. The cache is newly created inside each bound verification and never crosses
snapshot or verifier invocations.

## Cycle 217 bounded checkpoint-prefix membership index

Cycle 216 remains failed evidence. Initial draft PR #152 passed 89/89 focused
tests twice and 130/130 core tests before exhausting the 16,384 Git query/interval
cap. Its sole recovery, draft PR #153 at head
`27744d0e847b8915cd6aa108bb041d35ff62697e`, passed 91/91 focused tests twice and
132/132 core tests, then failed closed at the same query-interval boundary. Neither
attempt produced a successful receipt or exact-input tar, and neither is relabeled.

The exact terminal Cycle 216 checkpoint is bound to operations commit
`99dd2e9a0be2d9e7ab1f612f6b301bfc5941e8e3`, blob
`78ed95b1dcd10221441f8c8f2076adb9a781d24d`, and 6,708 Git-tree bytes. The closed
repository-derived checkpoint bijection is advanced exactly through Cycle 216.

This bounded successor replaces repeated per-path `ls-tree` ancestry queries with a
single verification-local checkpoint-prefix membership index. The initial draft PR
#154 passed 96/96 focused tests twice and 137/137 core tests, then failed closed at
`CHECKPOINT_INDEX_TIME_BUDGET_EXCEEDED` before producing a receipt. That failure is
retained and is not relabeled. Its cause was hundreds of serialized per-commit Git
processes inside one exclusive 20-second index interval.

The sole recovery first collects the immutable complete ancestry with the existing
typed node/edge/query/time budget, then uses exactly two bounded `cat-file` batch
queries: one returns each commit's checkpoint-prefix tree object and one closes every
referenced object over exact blob/tree type and byte size. Raw tree entries remain closed
NUL-delimited Git records; batch headers, content lengths, record boundaries and final
output exhaustion are checked exactly. Per-commit maps are materialized as immutable
tuples and every parent edge rejects removal or mutation. Missing prefix state is
allowed only before its first creation; a missing anchor prefix, later removal,
unexpected path or changed object fails closed. Direct regular files are indexed, and
canonical direct subtree entries are exact mode/type/OID commitments to their excluded
nested artifacts. Mode,
object type, SHA-1, size, UTF-8 path, canonical prefix, depth, path bytes, output bytes,
input bytes, retained bytes, entries, paths, commits, queries and exclusive time are integer-only
bounded. Output is read in bounded chunks and rejected during the read on one-over.
Malformed, truncated, duplicate, conflicting, non-UTF-8, unsafe, noncanonical,
wrong-prefix, unbound tree/symlink-mode, missing, removed or changed membership fails
closed.

Index state is newly created inside one immutable private-snapshot verification. Its
commit-keyed tuples are copy-returned and a deterministic digest plus exact limits and
counters enters the receipt. There is no cross-run state. Every absence proof still
walks and records its own nodes, edges, time, query count, lookup count and falsification
outcome; only repository membership is shared. Snapshot pre/post identity, serialized
target/control fingerprints, descriptor-relative source traversal, private modes,
chunked I/O, hard-link and Unicode closure, cleanup, aggregate 60-second and individual
20-second limits, and global 16,384 query/interval limits remain unchanged.

Authority remains `NONE / NON_AUTHENTICATING`; authenticated source bodies remain
`0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains
`IN_PROGRESS`. Exact-head CI receipts and fresh independent reviews remain mandatory.

## Cycle 218 exact legacy-prefix baseline recovery

Cycle 217 remains failed evidence. Initial draft PR #154 passed 96/96 focused tests
twice and 137/137 core tests, then exhausted the unchanged exclusive 20-second index
budget because it serialized hundreds of per-commit tree queries. Its sole recovery,
draft PR #155 at head `9dca9922b56110b9e82833879763c44da31ef160`,
passed the same focused and core suites but produced no receipt after misclassifying
the legitimate canonical legacy file
`research/operations/cycles/2026-09-10T095711Z-principal-investigator-cycle.md`
as a semantic checkpoint. Both failures remain rejected and are not transferred.

The exact terminal Cycle 217 checkpoint is bound to operations commit
`7f9a9960e8b8ee3d71f9ade5e61cb8571c046ac7`, blob
`b540f544a044aa7484121224d45d5487db780ccb`, and 7,896 Git-tree bytes. The
repository-derived semantic checkpoint bijection advances exactly through Cycle 217.

The first Cycle 218 implementation attempt, draft PR #156 at head
`e55df348aaff958edaa9d9fbdc5169a9deab9b44`, retained both prior failures and passed
100/100 focused tests before exact-head runtime verification failed closed at the
second legitimate legacy direct entry. It produced no receipt or exact-input tar and
remains rejected.

The bounded recovery inventories every direct canonical regular entry in the complete
`research/operations/cycles/` tree. It binds all 67 stable legacy non-checkpoint files,
including `2026-09-10T095711Z-principal-investigator-cycle.md`, as an exact sorted
path/mode/type/blob/size set with digest
`94a1c5c73dc25722ba09643ba5bb0b34a871875a819591ced9a0a98998ebca4b`.
It separately binds the 96 canonical direct artifact-container entries as an exact
path/mode/type/tree-OID set with digest
`91934911ed60149d175bbb61e406a7da54b89a4d44fd05d0cd2cbe5ae45326e0`.
Those tree OIDs transitively commit their nested descendants; the descendants are not
semantic checkpoints and convey no source authentication or authority. Both baselines
and their full tuples enter the receipt, but only direct regular paths that exactly
match `CHECKPOINT_PATH` are projected into the semantic rejection/approval ledger.

Unknown direct legacy additions, legacy or container identity changes, later removal
or reintroduction, tree/blob mode or type confusion, subtree substitution, malformed
objects, and classification confusion fail closed. Parent-edge closure includes both
regular and container identities. The complete direct prefix inventory, exactly two
batch queries, immutable copy semantics, and all existing global query, interval,
byte, depth, retained-state, 20-second phase, 60-second aggregate, and per-proof
node/edge/query/time accounting remain unchanged.

Authority remains `NONE / NON_AUTHENTICATING`; authenticated source bodies remain
`0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains
`IN_PROGRESS`. A successful exact-head receipt is necessary but not sufficient for
scientific or institutional certification.

## Cycle 219 exact checkpoint-authority projection

Cycle 218 remains rejected evidence. Initial draft PR #156 passed its focused and
core software tests, then failed closed when a second legitimate legacy direct file
was absent from its singleton baseline. Its sole recovery, draft PR #157 at head
`70a8fc1bbde13f383566f1b90ba8a9707359c21d`, passed 102/102 focused tests twice
and 143/143 core tests but produced no receipt after a separately handwritten,
too-broad checkpoint regex misclassified historical records and embedded a 67-file
baseline. Neither failure is relabeled or transferred.

The exact terminal Cycle 218 checkpoint is bound to operations commit
`2d147a1b22c72b63f6fd6be5dc3fd32dbc8cc612`, blob
`340884213355fc14b09b8860a42842a6ad2261a5`, and 7,766 Git-tree bytes. The
repository-derived checkpoint bijection advances exactly through Cycle 218.

One imported `CHECKPOINT_PATH` expression is now the sole semantic-checkpoint
classification authority for both runtime inventory and the authoritative direct-tree
fixture. It requires the exact `-pr<digits>-` segment; no auxiliary checkpoint regex
is allowed. The anchor contains 413 direct entries: 96 exact checkpoint blobs, 221
legacy regular blobs totaling 2,753,449 bytes, and 96 container trees. The canonical
legacy tuple digest is
`b838508c2dde7a5609b1981183f7d429d56e828eca37340651a5da077033a01a`;
the container digest remains
`91934911ed60149d175bbb61e406a7da54b89a4d44fd05d0cd2cbe5ae45326e0`.
The complete fixture is independently projected through the same production helper,
and PR #156 undeclared-legacy plus PR #157 baseline-mismatch failures are retained as
regressions.

The initial Cycle 219 draft PR #158 at head
`53fc62ee2cc97473bd99d5464efad275ac1e3461` passed 106/106 focused tests twice
and 147/147 core tests, then failed closed before producing a receipt because it
incorrectly required the anchor OID of an artifact-container tree at every historical
commit. That failure remains retained and is not relabeled.

Legacy blob identities remain exact parent-edge commitments. Container paths cannot
be removed, added outside the exact anchor baseline, change mode/type, or substitute
the exact anchor tree identity. Historical container tree OIDs may evolve only as
values already cryptographically bound by the exact canonical commit ancestry; this
is required when later commits add descendants inside an existing artifact container.
The parent-edge path/mode/type closure remains active, while direct blobs remain
byte-for-byte immutable. All existing query, interval, input/output byte,
retained-state, depth, ancestry node/edge/query, exclusive 20-second phase, aggregate
60-second, hard-link, snapshot identity, declaration, proof-accounting and receipt
protections remain unchanged.

Authority remains `NONE / NON_AUTHENTICATING`; authenticated source bodies remain
`0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains
`IN_PROGRESS`. Passing software and a receipt cannot certify scientific,
institutional, deployment, physical-execution or arbitrary-matter capability.

## Cycle 220 commit-bound nonsemantic evolution recovery

Cycle 219 remains failed evidence. Initial draft PR #158 passed 106/106 focused
tests twice and 147/147 core tests, then rejected legitimate historical additions
inside the Cycle 155 artifact container. Its sole recovery, draft PR #159 at head
`d182291b130c1a88bbcb14f3443c8df77bf7ef34`, passed 107/107 focused tests twice
and 148/148 core tests, then rejected the legitimate Cycle 79 correction to a legacy
nonsemantic record. Both attempts produced zero receipts and exact-input tars; neither
failure is relabeled or transferred.

The exact terminal Cycle 219 checkpoint is bound to operations commit
`f68ffd0b45fb4990852b78ab1fdf6ef7472427d2`, blob
`1c658e2d3bb07f6976bfa490895e8857a74d2484`, and 8,485 Git-tree bytes. The
repository-derived checkpoint bijection advances exactly through Cycle 219.

The exact anchor remains closed: 97 semantic checkpoint blobs, 221 legacy blobs and
96 container trees. Historical entries may differ from their anchor OID and size only
when the exact canonical commit graph binds both sides of a first-parent edge. Every
observed entry binds path, mode, object type, OID and object size; every parent edge
binds child/parent commit identity, child/parent checkpoint-prefix tree identity,
parent index, event counts and a canonical digest over all per-path before/after
transition records. Introductions and evolutions are retained separately with their
complete typed records and one aggregate transition-history digest.

An anchor tuple mismatch, unknown path, removal, second introduction, mode/type change,
unbound substitution or history rewrite on the anchor's exact first-parent lineage
fails closed. Other merge parents remain part of the complete immutable ancestry proof,
but divergence against them is not relabeled as a canonical transition. Semantic
`CHECKPOINT_PATH` blobs remain byte-immutable after their one
introduction, so earliest-introduction, negative-evidence and exact publishing-event
proofs are unchanged. PR #158 container evolution and PR #159 legacy correction are
positive regressions; removal/reintroduction, checkpoint mutation, nonlinear evolution,
resource exhaustion and receipt mutation remain negative regressions. Existing query,
interval, byte, output, retained-state, ancestry, per-proof, exclusive 20-second phase
and aggregate 60-second limits are not relaxed.

Authority remains `NONE / NON_AUTHENTICATING`; authenticated source bodies remain
`0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains
`IN_PROGRESS`. A successful receipt permits exact-head independent review only; it
does not certify scientific, institutional, deployment or physical capability.

## Cycle 221 exact checkpoint-prefix introduction boundary

Cycle 220 remains failed evidence. Initial draft PR #160 passed 110/110 focused
tests twice and the full core gate before rejecting legitimate merge-side divergence.
Its sole recovery, draft PR #161 at head
`bcaf391cb44f127f7203e789ae2667bfa060b573`, passed 111/111 focused tests twice
and 152/152 core tests, then failed before receipt creation because it indexed the
legitimate pre-prefix commit as absent but later dereferenced that nullable identity.
Neither failure is relabeled or transferred.

The pre-prefix boundary is explicit and closed. Parent commit
`446be29b2a8c67851bd4aa581845d1524f9a22b9` has exact root tree
`9c3c9f634f8ea5d4eb87a6382b4783ed2babf8ae` and an absent/null
`research/operations/cycles` tree. Its exact first-parent child
`c06e701219a40959e32169b3708afbdd73ea736b` has root tree
`454c1cd9b7f8172d3f91034ee9de74ac2a1d199d` and introduces exactly one regular
`040000` tree at that path with OID
`e031cc042f16762d2ac8ac1ecc7c72591122ea95`. The verifier binds both commit/root
identities, the parent edge, path, mode, type, prefix-tree OID and one deterministic
introduction receipt.

All earlier canonical ancestors must remain absent and all later canonical descendants
must remain present. A shifted/fake boundary, alternative root, rewritten or side-branch
edge, later absence, removal/reintroduction, unknown path, mode/type confusion or
unbound substitution fails closed. The exact 97 semantic checkpoint, 221 legacy-file
and 96 container anchor tuples and every existing query, interval, byte, output,
retained-state, ancestry, proof, exclusive 20-second phase and aggregate 60-second
limit remain unchanged.

Authority remains `NONE / NON_AUTHENTICATING`; authenticated source bodies remain
`0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains
`IN_PROGRESS`.

### Cycle 221 sole diagnosed recovery

The initial Cycle 221 candidate, draft PR #162 at head
`d718165163ac01468dcd78b59dcc798ff5c78d16`, passed 112/112 focused tests twice
and 153/153 core tests, then failed closed at
`SCOPED_CHECKPOINT_CYCLE_ID_SCHEMA_MISMATCH`. It produced no receipt or exact-input
tar and remains failed evidence. The cause was the repository-authored bold
`**Cycle ID:**` family in exactly Cycles 217–219; the parser recognized only the
plain family used elsewhere. The sole recovery accepts the bold family only for those
three exact cycles, requires the plain family everywhere else, and rejects duplicate
or mixed-family declarations. No boundary, identity, history or resource limit is
relaxed.

### Cycle 220 sole diagnosed recovery

The initial Cycle 220 candidate, draft PR #160 at head
`6877a654046a30c98285d073d4fdfaf9fc0e07f4`, remains a failed attempt. Dedicated
run `35434021252` passed 110/110 focused tests twice, then failed closed on a
legitimate merge-side artifact-container difference at Cycle 132 with
`CHECKPOINT_INDEX_NON_FIRST_PARENT_EVOLUTION`; core run `35434021257` passed the
full repository gate. The attempt produced zero successful receipts and no exact-input
tar and is not relabeled.

The sole recovery retains the complete reachable DAG, all exact commit/parent/tree
identities, and all nonlinear, missing-ancestry and history-rewrite checks. Transition
authority is restricted to the deterministic first-parent lineage beginning at the
fixed operations anchor. Each canonical child is compared only with parent index zero;
merge-side commits are still indexed and cryptographically closed but cannot create an
introduction or evolution receipt. A focused regression binds this distinction. No
identity, query, time, byte, output, ancestry, proof or receipt budget is relaxed.

## Cycle 222 exact failure-lifecycle compatibility

Cycle 221 remains failed evidence. Its initial draft PR #162 passed 112/112
focused tests twice and 153/153 core tests before the repository verifier rejected
the historical bold Cycle-ID family. Sole recovery draft PR #163 closed that label
family, again passed 112/112 focused tests twice and 153/153 core tests, then failed
closed at `SCOPED_CHECKPOINT_VERDICT_SCHEMA_MISMATCH`. Neither attempt produced a
receipt or exact-input tar, and neither is relabeled or transferred.

The only lifecycle-only compatibility family is the exact repository-authored
Cycle 217, 218 and 219 checkpoint triple already bound by negative evidence. For
each record, path, blob, Cycle ID, candidate PR, publishing operations commit and
the exact bold declaration
`**Lifecycle:** FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY` are jointly fixed. That
declaration is a closed failure verdict only when `Overall verdict` is absent.

A missing or duplicate lifecycle, a mixed lifecycle plus verdict, any other value,
plain-label substitution, case/Unicode/control-character/normalization ambiguity,
additional declaration-label family, or cross-cycle/path/PR/blob/publishing-commit
substitution fails closed. Every other checkpoint continues to require exactly one
plain `Overall verdict` declaration and rejects lifecycle substitution.

The exact absent-parent and single prefix-introduction edge, post-introduction
presence, removal/reintroduction and alternate-root/history-rewrite attacks, exact
97 semantic checkpoint, 221 legacy-file and 96 container anchor tuples, and all
query, time, byte, output, ancestry, retained-state and proof budgets remain
unchanged. Authority remains `NONE / NON_AUTHENTICATING`; source bodies remain
`0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1
remains `IN_PROGRESS`.


## Cycle 223 exact verifier-implementation identity

Cycle 222 remains failed evidence. Draft PR #164 passed 114/114 focused tests
twice and 155/155 core tests before canonical manifest-byte verification failed.
Its sole recovery, draft PR #165 at head
`513baade2325f5df39e09fa82225a663cb733eb2`, restored the canonical workflow
and six manifest blobs, passed 114/114 focused tests twice and 155/155 core
tests, then failed closed at `INTEGRATION_VERIFIER:IDENTITY_MISMATCH`. Neither
attempt produced a successful receipt or exact-input tar; neither is relabeled.

The integration-verifier identity is now the exact candidate-tree tuple:
`tools/verify_phase1_integration_mode_contract.py`, regular mode `100644`,
Git blob `9b857908c40d11689ab4b1b053e420cf87079f23`, and 179,349 bytes. The
verifier continues to treat this tuple as a repository claim, independently
resolve it from the exact frozen candidate commit, and compare the checked-out
bytes against that resolved Git object. Caller-supplied authentication flags
and self-referential identity claims are not authority.

Regressions reject stale SHA or size, independent SHA-only or size-only
substitution, string/boolean/float/negative/overflow type confusion,
normalization and control-character path variants, wrong path or mode,
non-blob object type, self-reference, and caller-declared trust. No verifier,
workflow, manifest, lifecycle, prefix-history, source/run, or resource/proof
rule is weakened.

The exact Cycle 217–219 lifecycle compatibility, absent-prefix/single-
introduction edge, all later absence/removal/reintroduction/alternate-root/
history-rewrite/unknown-path/mode/type/substitution attacks, exact 97/221/96
anchor tuples, and all query, time, byte, output, ancestry, retained-state and
proof budgets remain unchanged. Authority remains `NONE / NON_AUTHENTICATING`;
source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains
`DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.

## Cycle 224 exact type closure

Cycle 223 remains reviewed and rejected evidence. Draft PR #166 at head
`00b29a2855934b276362a8b890fdf8027d820c51` passed 117/117 focused tests
twice and 158/158 core tests and emitted byte-identical exact-head receipts, but
independent Safety and Metrology review reproduced acceptance of the same-valued
JSON float `179349.0` for the integer verifier-size claim. That candidate remains
rejected and its receipt is not transferred.

The integration verifier is now bound to exact regular blob
`a759ddc200890cc1187b50b4e9906de6606c700f` and 182,376 bytes. Every claimed
repository identity tuple is type-closed before value comparison: path, mode, blob
OID and size have exact domains, booleans are not integers, and sizes are positive
and bounded. Frozen revision commit/tree/parent identities, manifest path/blob/
byte-count/SHA-256/blob-count/canonicalization claims, and every manifest entry
receive the same pre-comparison closure. Same-valued floats, strings, booleans,
negative and oversized integers, stale identities, fractional values, normalization
and control-character paths, and invalid modes or object identities fail closed.
Non-finite JSON constants are rejected at parse time.

No lifecycle, prefix-introduction/history, ancestry, runtime, resource, receipt,
non-authentication, or scientific gate is weakened. Authority remains
`NONE / NON_AUTHENTICATING`; source bodies remain `0/4`; Vishnu remains
`NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.

### Cycle 224 sole diagnosed recovery

The initial Cycle 224 candidate, draft PR #167 at head
`b8d6243112202527abf8cf94087ed8dae82bdcf0`, remains reviewed and rejected.
Safety reproduced five Python bool/integer-equivalence acceptances across topology
and scientific-authorization claims, plus a same-valued float acceptance in the
operations-history completeness count and shape-level identity validation gaps.
Metrology independently reproduced the four topology acceptances. Its successful
software tests and exact-head receipt are retained only as evidence for that frozen
head and are not transferred.

The sole recovery binds verifier blob
`56a3d3a05cc01d7ee9b6a3de77c98956cc51a0ea` at 185,217 bytes. Both topology
schemas now require exact booleans, exact string/SHA domains and closed parent lists
before whole-dictionary comparison. Gate authorization requires exact `bool` before
comparison. Operations-history completeness requires a non-boolean positive bounded
integer. Verifier and workflow identity tuples are shape-validated during contract
validation, before any repository comparison. The adjacent prefix-boundary identity
schema is likewise type-checked without changing its exact fixed value.

Regressions bind every independently reproduced mutation: direct-ref `new_commit=0`,
direct-ref `fresh_checks_required=1`, merge `new_commit=1`, merge
`fresh_checks_required=1`, scientific authorization `0`, completeness `219.0`, and
same-valued verifier/workflow float sizes. All prior Cycle 224 type attacks remain.
Authority remains `NONE / NON_AUTHENTICATING`; source bodies remain `0/4`; Vishnu
remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.

## Cycle 226 canonical operations-history closure

Cycle 225 remains an integration-boundary rejection. Its exact checkpoint at
operations commit `e1ced4b06601bee0b7e85ef44533e2f6315a5369` records that the
Cycle 224 schema result was bounded to PR #168 and did not update the integration
carrier. No successful software receipt from an earlier head is transferred.

The contract now binds the canonical operations history through Cycle 225. The
closed Cycle 197–225 interval contains exactly 29 checkpoint paths and 37 separate
terminal event states, including both attempts for Cycles 220–222, the Cycle 223
review rejection, the Cycle 224 initial rejection and bounded recovery, and the
Cycle 225 integration rejection. Each checkpoint is fixed by path, regular-file
mode, Git blob, byte count, exact publishing operations commit, PR number, source
head, lifecycle and verdict. Omission, duplication, relabeling, substitution,
promotion or evidence transfer fails closed.

The integration verifier is bound to regular blob
`b9b1ded3458b377633fd9a828ab636664cad8ff9` at 191,786 bytes on the candidate
tree. This identity remains a repository claim independently resolved from the
frozen candidate commit; it is not self-authentication.

The operations anchor additionally binds
`refs/remotes/origin/om-research-operations` to the exact Cycle 225 publishing
commit. The verifier resolves that retained live-ref descriptor before snapshot
validation, requires the immutable snapshot to contain the same ref target, and
rechecks the retained live ref before receipt publication. Moving-ref substitution
and append-after-snapshot changes therefore fail closed rather than validating a
stale prefix as current history.

Regressions cover stale anchor commit/completeness/ref claims; every Cycle 220–225
path, blob, publishing commit, head, state and verdict mutation; append after
snapshot; missing or altered remote-tracking refs; and prior lifecycle, prefix,
history, type, resource and budget attacks. Authority remains
`NONE / NON_AUTHENTICATING`; source bodies remain `0/4`; Vishnu remains
`NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.
