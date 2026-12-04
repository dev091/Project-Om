# Authority-join v4 remediation design result

- Task: `phase1-brahma-water-source-body-authority-join-4-remediation-design-1`
- Team/role: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle98_authority_join_v4_design`
- Verdict: `BLOCKED_NO_EXECUTION_HOST_DESIGN_ONLY`
- Execution disclosure: no code was written, no candidate was published, and no tests were executed or claimed.

## Exact inspected identities

| Evidence | Identity |
|---|---|
| Operations checkpoint | commit `4227505346705ae40c560ff03892424e4d41a4ff` |
| v3 candidate | commit `7e25300df47e57381bec867b198b393889301aad` |
| v3 artifact manifest | blob `73b5e11e74cf14134127b6b6820ba413f69a6a08`; 18 payloads; root `b616da9952b024a565a4ce6d70918d5625ff5c6d28388f5832d855e0c7350c27` |
| v3 validator | blob `64717603fe2109ee3d2907bd917369ba7421727d` |
| v3 loader contract | blob `1414ea06754a5f46949b3f72a2902cba03952f59` |
| v3 authority document | blob `4d1e4579a0c39e8864574c675f851ffd86907586` |
| v3 repository index | blob `fcee5236388f2176e136601262ddca967016f366` |
| v3 cases inventory | blob `6b93e45350f635725eebb804d249d662aad4022f` |
| v3 specialist result | blob `c6353e5aec376f993102fa548633996836cb510f` |
| v3 preserved rejections | blob `c745b6a80fc1860c54dd2523bdf54f7366d74694` |
| Failed-preserved Safety evidence | commit `27a93864f7a6f3802c989fdf6802b66f693082f8` |
| Safety artifact manifest | blob `fdb24fbb9c0facb5d852cbd269b9eb98bc390b66` |
| Safety harness | blob `884aaca938a89e2aac877c1e0dd6345eb98865ca` |
| Safety findings | blob `dee35b386833fb8aacbde094d2b931bc8e2f563b` |
| Safety result | blob `c287327d29091fb6a791511426ed4c910f820bee` |
| Safety recovery receipt | blob `664bfa407071c65b1f65ed467d12ab55219c4d8e` |

## Root causes

1. `C97-SAF-V3-001`: ordinary `json.loads()` silently collapses duplicate top-level and nested members using last-member-wins before closed-schema validation.
2. `C97-SAF-V3-002`: commit validation checks only length 40, allowing a 40-character non-hex mutable ref to reach Git plumbing.
3. `C97-SAF-V3-003`: canonical-path checks omit initial ASCII Windows-drive syntax such as `C:/`.
4. `C97-SAF-V3-004`: NUL is not rejected before `subprocess.run()`; raw `ValueError("embedded null byte")` escapes the typed boundary.

## Minimal reviewable v4 delta

- Parse JSON with `object_pairs_hook`; reject every duplicate member name with `ContractError`.
- Require exact lowercase hexadecimal commit/blob IDs (40 characters) and SHA-256 values (64 characters).
- Reject NUL, initial ASCII drive syntax, absolute paths, backslashes, empty components, `.`, and `..` before Git plumbing.
- As defense in depth, translate `ValueError` from Git invocation to typed `AuthorityUnavailable`.
- Copy immutable v3 artifacts into separately versioned v4 files; never mutate v3.
- Bind the candidate to the exact implementation-time operations head, Cycle97 Safety head, and its manifest blob.
- Preserve v1/v2 rejections and add v3 `REJECT`, four blockers, four unsafe accepts, one untyped error, and `relabeled:false`.

Illustrative parser and validators:

```python
def load_json(path: Path) -> dict[str, Any]:
    def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        value: dict[str, Any] = {}
        for key, member in pairs:
            if key in value:
                raise ContractError(f"duplicate JSON member name: {key}")
            value[key] = member
        return value
    try:
        value = json.loads(
            path.read_bytes().decode("utf-8"),
            object_pairs_hook=unique_object,
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError(
            f"cannot load {path.name}: {type(exc).__name__}"
        ) from exc
    return require_type(value, dict, f"{path.name} top level")

def lowercase_hex(value: Any, length: int, label: str) -> str:
    value = s(value, label)
    if len(value) != length or any(
        char not in "0123456789abcdef" for char in value
    ):
        raise ContractError(
            f"{label} must be {length} lowercase hexadecimal characters"
        )
    return value

def validate_repository_path(value: Any, label: str) -> str:
    path = s(value, label)
    if "\x00" in path:
        raise ContractError(f"{label} contains NUL")
    drive_prefix = (
        len(path) >= 3
        and ("A" <= path[0] <= "Z" or "a" <= path[0] <= "z")
        and path[1:3] == ":/"
    )
    if drive_prefix:
        raise ContractError(f"{label} must not use Windows drive syntax")
    if (
        path.startswith("/")
        or "\\" in path
        or any(part in ("", ".", "..") for part in path.split("/"))
    ):
        raise ContractError(
            f"{label} must be canonical repository-relative"
        )
    return path
```

## Deterministic regression matrix

Minimum v4 suite: retained v3 `187` plus five new regressions, total `192`.

| Stable case ID | Finding | Expected typed outcome |
|---|---|---|
| `V4-REG-C97-SAF-V3-001-DUPLICATE-TOPLEVEL` | 001 | `ContractError`, duplicate `owner` |
| `V4-REG-C97-SAF-V3-002-DUPLICATE-NESTED-GATE` | 001 | `ContractError`, duplicate `raw_bodies_published` |
| `V4-REG-C97-SAF-V3-003-MUTABLE-40CHAR-REF` | 002 | `ContractError` before Git resolution |
| `V4-REG-C97-SAF-V3-004-WINDOWS-DRIVE-FORWARD-SLASH` | 003 | `ContractError` before Git plumbing |
| `V4-REG-C97-SAF-V3-005-PATH-NUL` | 004 | `ContractError`; never `ERROR_UNTYPED` |

Reuse exact attack construction from Safety harness blob `884aaca938a89e2aac877c1e0dd6345eb98865ca`; retain the exact synthetic-object positive control.

## Required later execution and acceptance bounds

Run the inspected v4 validator twice with `PYTHONDONTWRITEBYTECODE=1`, a 30-second timeout, and distinct stdout/stderr receipts.

Acceptance requires candidate `192/192 ×2`; byte-identical receipts; exit codes `0/0`; unsafe accepts / false rejects / untyped errors / FD delta `0/0/0/0`; no network; stdout ≤256 KiB and stderr ≤64 KiB. Preserve `AUTHORITY_UNAVAILABLE` when the fixed object database is absent. Publish payloads before manifest and read back exact commit/tree/parent, manifest, every payload identity, and payload root.

Fresh Safety must independently replay all prior 92 cases twice plus novel attacks against the fixed exact v4 head. Metrology must not start before that review passes.

## Limitations and falsification

- The execution host was unavailable; this is design evidence only.
- No raw source bodies were read, acquired, or published.
- Cycle97 Safety remains `FAILED_PRESERVED`; v3 remains rejected.
- The socket-kind case remains unexecuted under prior host policy.
- Reject v4 if any retained case regresses, any new case lacks a typed rejection, valid controls false-reject, output drifts, descriptors grow, identities differ, or mutable refs/NUL/drive paths reach Git plumbing.
- Any ownership/head change before implementation requires reinspection and a separately versioned candidate.
- Parser correctness does not establish source authority. Until immutable shared `SB→SRC→URL` evidence, publisher-authenticated second acquisition, and source-specific rights exist: mappings/authenticated/publishable bodies stay `0/4`; raw publication and gate promotion stay `0`; Phase 1 stays `IN_PROGRESS`.

Final verdict: `BLOCKED_NO_EXECUTION_HOST_DESIGN_ONLY`
