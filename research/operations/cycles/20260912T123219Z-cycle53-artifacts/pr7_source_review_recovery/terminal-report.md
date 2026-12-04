# Cycle 53 — PR #7 source-package skeptic recovery

## Disposition

**REJECT.** Exact PR #7 content is authenticated, its checked-in regression suite is green, and its package schema/claim graph is materially stronger than rejected PR #5. However, the loader still fails open across five repository/revision provenance boundaries. Metrology replay must remain dependency-blocked.

- Runtime: `/root/c53_pr7_source_review_recovery`
- Task: `phase1-water-source-package-2-review-recovery-1/safety_ethics_governance::skeptic_red_team`
- Team / role: `safety_ethics_governance::skeptic_red_team`
- Start: `2026-09-12T12:42:01.789Z`
- Finish: `2026-09-12T12:48:11.821Z`
- Exact target: `259028664a90021c3afe2b3c75b150a59dceec7d`
- Exact tree: `2d513d923c361199d46bc6c7dbb27cd5c639808c`
- Scope: offline, read-only exact-content review; no repository, PR, ref, deployment, permission, credential, billing, messaging, network-target, or physical-system mutation.

## Exact authentication

The live GitHub PR was open, draft, and unmerged at the exact requested head. GitHub's target Git object resolves to tree `2d513d923c361199d46bc6c7dbb27cd5c639808c`. The recursive tree was complete (`truncated=false`) with 110 blobs. A clean local snapshot reproduced that exact tree and all 110 path/blob/size triples.

GitHub separately resolved:

- source-body revision `d6658da16b3c8dd38a15fbb4591fc5464f40170c` → tree `7776b37e87fcc88b7499a1bac098a06bf4276c13`;
- basis revision `d2800e79b6cea92058e587e860553d44f3442fcf` → tree `38bf9c5d6219f703ba285abff26fedb2ff6de0fe`;
- the four source-body paths at the source revision → expected blobs `df4f84a…`, `7e863f7…`, `0671b91…`, and `cdd8d62…`;
- authority, validator, test, and package paths at the target → expected blobs `acad938…`, `4c6ae93…`, `7431f9a…`, and `1e6f19c…`.

This proves which content was reviewed. It does not rescue the runtime loader's own provenance boundary.

## Independent challenge

The matrix contained 21 invalid cases and five controls:

- the 12 previously recorded Cycle 52 semantic attacks: **12/12 rejected**;
- four additional malformed-schema/availability attacks: **4/4 rejected**;
- five new repository/revision provenance attacks: **0/5 rejected, 5 unsafe acceptances**;
- controls: **5/5 correct**, zero false rejects and zero unexpected errors.

The five fail-open results are:

1. the exact tree under a different local HEAD is reported `authenticated=true`;
2. the named source-body revision need not resolve locally or prove each body path/blob at that revision;
3. the named basis revision and basis tree need not resolve or match each other locally;
4. a repository with no matching origin is accepted solely because the manifest contains the string `dev091/Project-Om`;
5. a non-repository directory is accepted when caller-controlled `PATH` supplies a fake `git` that emits expected `ls-tree` rows.

The root cause is that `_tracked_blob` checks selected blobs from `HEAD` via an inherited `git` executable, while `_load_authority` never binds the checkout to the exact reviewed head, target tree, canonical repository origin, source-body commit/tree, or basis commit/tree. Hardcoded authority bytes prevent ordinary package mutation but do not establish the claimed repository/revision provenance.

## Tests and valid evidence

- Focused source-package suite: **27/27 PASS**.
- Affected source/water/evidence/PNA suite: **76/76 PASS**.
- Full repository suite: **247/247 PASS** in 5.012 seconds.
- Exact validator control: 8 sources, 4 retrieved bodies, 4 explicitly unavailable bodies, 4 claims, 4 supports, 4 assumptions, and 3 contradictions.
- All four unavailable historical bodies retain `UNVERIFIED_BODY`, `retrieval_authenticated=false`, and empty support links.

The authenticated transcription retains bounded quantities and units: liquid-water formation enthalpy `-285.830 ± 0.040 kJ/mol`, H2O molecular weight `18.0153 g/mol`, H2 `2.01588 g/mol`, O2 `31.9988 g/mol`, and Rossini's historical liquid-water heat-liberation scale `285.890 kJ/mol` at `25 degC` and `1 atm` across 18 experiments. The Rossini support is explicitly limited to sign, phase, and approximate historical scale; it is not the exact modern 1-bar value. All supports retain `independently_corroborated=false`.

## Scientific and safety boundary

Repository authentication is not scientific truth. The package does not establish independent experimental corroboration, isotope composition, reaction process, conversion/yield, kinetics, equipment, energy/resource budget, solver capability, Vishnu verification, Mahesh physical authorization, physical execution, arbitrary matter creation, or institutional capability. Green unit tests do not clear those gates.

## Required remediation and next dependency

Create a separately versioned candidate that verifies an explicit expected target commit/tree; resolves the source-body and basis commits/trees; reads every authority/body blob from those exact revisions; compares current bytes to those committed bytes; and obtains Git through a trusted executable/configuration boundary rather than caller-controlled `PATH`. Repository identity must come from a trusted operations record or equivalent fixed authority, not a manifest self-assertion.

After publication, a new independent Safety/Governance challenge must replay this exact five-case provenance matrix plus the 12 prior attacks and valid controls. Metrology replay remains blocked until that exact-head skeptic review passes.
