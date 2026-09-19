"""Repository-authenticated evidence packages for the bounded Brahma contract."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import selectors
import signal
import stat
import subprocess
import time
import unicodedata

from .schemas import EvidenceState, _identifier, _linked_ids

_DIGEST = re.compile(r"(?!0{64})[0-9a-f]{64}")
_REVISION = re.compile(r"(?!0{40})[0-9a-f]{40}")
_MANIFEST_PATH = "src/brahma/evidence_package_manifest.v2.json"
_SOURCE_BODY_LIMIT = "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED"
_CANONICAL_ORIGIN = "https://github.com/dev091/Project-Om.git"
_AUTHORIZED_BASIS_REVISION = "c60e3c73caf693f6698973698999481d97a4a042"
_AUTHORIZED_TARGET_REVISION = "7ed090e40f0c3afd0246f72adfc92556e2c6ba39"
_AUTHORIZED_TARGET_TREE = "17705a04a057e6551ab8f560589b62e6320a89a6"
_OPERATIONS_TRUST_ANCHOR = "1522450e30dde7a07b91fbb2e34d9bc9e1212ee4"
_OPERATIONS_AUTHORITY_REF = "refs/heads/om-research-operations"
_OPERATIONS_AUTHORITY_COMMIT = "8610c735f62efb7b91f10813ab8f2cfbf6ee5221"
_OPERATIONS_AUTHORITY_TREE = "fb515ba05dedef51b26deee5938f11b418e41d89"
_AUTHORITY_PATH = (
    "research/operations/authorities/"
    "20260912T185656Z-pr22-b01-b04-remediation.json"
)
_OPERATIONS_AUTHORITY_BLOB = "eb75af0815bbbe49fcc9ab47e8ce514e0d3fe259"
_OPERATIONS_AUTHORITY_BYTES = 1182
_OPERATIONS_AUTHORITY_SHA256 = (
    "fba01deac6328e66a5c27f784391fb252e79ba57cc7a11aff0f17f8219253c55"
)
_MAX_OUTPUT = 1 << 20
_COMMAND_TIMEOUT = 10.0
_MAX_METADATA_COMPONENTS = 100_000
_AUTHORITY_KEYS = {
    "authority_branch", "disposition", "issued_from_checkpoint", "repository",
    "schema_version", "status", "target", "task_id",
}
_AUTHORITY_TARGET_KEYS = {
    "parent", "pull_request", "revision", "tree", "trusted_path_blobs",
}
_EXECUTED_CONTRACT_PATHS = {
    "src/brahma/__init__.py",
    "src/brahma/evidence_adapter.py",
    "src/brahma/legacy_guards.py",
    "src/brahma/resources.py",
    "src/brahma/safe_water.py",
    "src/brahma/schemas.py",
}
_TRUSTED_CURRENT_PATHS = _EXECUTED_CONTRACT_PATHS | {
    "research/evidence/packages/safe-water-cycle53.v1.json",
    "src/brahma/evidence_package_manifest.v2.json",
}
_EXPECTED_RECORD_IDENTITIES = {
    "assumption_ids": ["ASM:WAT:EXISTING_FEEDSTOCK:v1"],
    "claim_ids": ["CLM:WAT:ANALYTICAL:v1"],
    "contradiction_ids": ["CTR:WAT:SOURCE_BODY:v1"],
    "source_ids": [
        "SRC:WAT:PNA:PERIODIC:v1",
        "SRC:WAT:PNA:ISOTOPE:v1",
        "SRC:WAT:TRANSCRIPTION:v1",
    ],
}
_MANIFEST_KEYS = {
    "authority", "code_blobs", "package_blob", "package_id", "package_path",
    "package_sha256", "record_identities", "repository", "revision_policy",
    "schema_version",
}
_PACKAGE_KEYS = {
    "package_id", "pna", "records", "schema_version", "scope", "source_body_limit",
}


def _canonical(payload: object) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def _bounded(command: list[str], *, env: dict[str, str], cap: int = _MAX_OUTPUT,
             timeout: float = _COMMAND_TIMEOUT) -> bytes:
    """Drain both pipes concurrently, with hard byte/time bounds and group cleanup."""

    process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env=env, start_new_session=True)
    assert process.stdout is not None and process.stderr is not None
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ, "stdout")
    selector.register(process.stderr, selectors.EVENT_READ, "stderr")
    chunks = {"stdout": bytearray(), "stderr": bytearray()}
    deadline = time.monotonic() + timeout
    try:
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ValueError("bounded Git command timed out")
            events = selector.select(min(remaining, 0.1))
            if not events and process.poll() is not None:
                events = [(key, selectors.EVENT_READ) for key in selector.get_map().values()]
            for key, _event in events:
                block = os.read(key.fileobj.fileno(), 65536)
                if not block:
                    selector.unregister(key.fileobj)
                    continue
                target = chunks[key.data]
                if len(target) + len(block) > cap:
                    raise ValueError("bounded Git command exceeded output limit")
                target.extend(block)
        remaining = deadline - time.monotonic()
        if remaining <= 0 or process.wait(timeout=remaining):
            raise ValueError("repository authority could not authenticate the Git object")
        return bytes(chunks["stdout"])
    except (ValueError, subprocess.TimeoutExpired):
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (OSError, ProcessLookupError):
            pass
        process.wait()
        raise ValueError("repository authority command failed closed")
    finally:
        selector.close()
        process.stdout.close()
        process.stderr.close()


def _direct_metadata_tree(path: Path, name: str) -> None:
    """Reject symlinks and special files throughout a required metadata tree.

    This uses ``scandir``/``stat(..., follow_symlinks=False)`` only.  It runs for
    both repositories before any Git subprocess is permitted, so a malformed
    authority repository cannot cause operations against an otherwise-valid
    target repository first.
    """

    pending = [path]
    seen = 0
    while pending:
        current = pending.pop()
        try:
            metadata = current.lstat()
        except OSError as exc:
            raise ValueError(f"{name} metadata component is missing") from exc
        if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
            raise ValueError(f"{name} metadata component must be a direct directory")
        try:
            entries = list(os.scandir(current))
        except OSError as exc:
            raise ValueError(f"{name} metadata directory could not be read") from exc
        for entry in entries:
            seen += 1
            if seen > _MAX_METADATA_COMPONENTS:
                raise ValueError(f"{name} metadata component limit exceeded")
            try:
                item = entry.stat(follow_symlinks=False)
            except OSError as exc:
                raise ValueError(f"{name} metadata component could not be inspected") from exc
            if stat.S_ISLNK(item.st_mode):
                raise ValueError(f"{name} metadata component must not be a symlink")
            if stat.S_ISDIR(item.st_mode):
                pending.append(Path(entry.path))
            elif not stat.S_ISREG(item.st_mode):
                raise ValueError(f"{name} metadata component must be regular")


def _validate_root(value: str | Path, name: str) -> Path:
    raw = os.fspath(value)
    if not isinstance(raw, str) or not os.path.isabs(raw):
        raise ValueError(f"{name} must be an absolute repository path")
    current = os.path.sep
    for component in [part for part in raw.split(os.path.sep) if part]:
        current = os.path.join(current, component)
        try:
            metadata = os.lstat(current)
        except OSError as exc:
            raise ValueError(f"{name} path component is missing") from exc
        if stat.S_ISLNK(metadata.st_mode):
            raise ValueError(f"{name} path component must not be a symlink")
    root = Path(raw)
    for relative in (".git", ".git/objects", ".git/objects/info",
                     ".git/objects/pack", ".git/refs"):
        try:
            metadata = (root / relative).lstat()
        except OSError as exc:
            raise ValueError(f"{name} Git metadata component is missing") from exc
        if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
            raise ValueError(f"{name} Git metadata must be direct directories")
    _direct_metadata_tree(root / ".git/refs", f"{name} refs")
    _direct_metadata_tree(root / ".git/objects", f"{name} objects")
    return root


def _regular_bytes(path: Path, name: str, cap: int) -> bytes:
    try:
        metadata = path.lstat()
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > cap:
            raise ValueError(f"{name} must be a bounded regular file")
        with path.open("rb", buffering=0) as stream:
            body = stream.read(cap + 1)
    except OSError as exc:
        raise ValueError(f"{name} could not be read") from exc
    if len(body) > cap:
        raise ValueError(f"{name} exceeded its byte limit")
    return body


def _validate_git_config(git_dir: Path, name: str) -> None:
    body = _regular_bytes(git_dir / "config", f"{name} config", 65536)
    try:
        text = body.decode("utf-8", "strict")
    except UnicodeError as exc:
        raise ValueError(f"{name} Git config must be UTF-8") from exc
    section: str | None = None
    allowed = {
        "core": {"repositoryformatversion", "filemode", "bare", "logallrefupdates",
                 "ignorecase", "precomposeunicode", "symlinks"},
        "remote": {"url", "pushurl", "fetch", "mirror", "tagopt"},
        "branch": {"remote", "merge", "rebase", "description"},
        "user": {"name", "email", "signingkey"},
    }
    section_pattern = re.compile(r'\[([A-Za-z0-9.-]+)(?:\s+"[^"\\]*")?\]\Z')
    setting_pattern = re.compile(r"([A-Za-z][A-Za-z0-9.-]*)(?:\s*=\s*(.*))?\Z")
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        match = section_pattern.fullmatch(line)
        if match:
            section = match.group(1).lower()
            if section not in allowed:
                raise ValueError(f"{name} Git config contains a forbidden section")
            continue
        match = setting_pattern.fullmatch(line)
        if section is None or match is None or raw_line.rstrip().endswith("\\"):
            raise ValueError(f"{name} Git config is not closed")
        if match.group(1).lower() not in allowed[section]:
            raise ValueError(f"{name} Git config contains a forbidden setting")


def _closed_git_environment(git_dir: Path) -> dict[str, str]:
    env = {key: value for key, value in os.environ.items()
           if key in {"SYSTEMROOT", "WINDIR", "TMP", "TEMP", "TMPDIR"}}
    env.update({
        "PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8", "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
        "GIT_NO_REPLACE_OBJECTS": "1", "GIT_SHALLOW_FILE": "/dev/null",
        "GIT_OBJECT_DIRECTORY": str(git_dir / "objects"), "GIT_OPTIONAL_LOCKS": "0",
        "GIT_TERMINAL_PROMPT": "0", "GIT_PROTOCOL_FROM_USER": "0",
    })
    return env


def _reject_caller_global_url_rewrites() -> None:
    """Reject global transport rewrites, while never using caller config as authority."""

    home = os.environ.get("HOME")
    if not home:
        return
    path = Path(home) / ".gitconfig"
    if not path.exists() and not path.is_symlink():
        return
    body = _regular_bytes(path, "caller global Git config", 65536)
    try:
        text = body.decode("utf-8", "strict")
    except UnicodeError as exc:
        raise ValueError("caller global Git config must be UTF-8") from exc
    if re.search(r'(?im)^\s*\[url\s+"', text):
        raise ValueError("caller global Git URL rewrites are forbidden")


class _GitRepository:
    """Metadata-isolated reader for an ordinary, self-contained Git checkout."""

    def __init__(self, value: str | Path, name: str, *, root_validated: bool = False):
        self.root = Path(value) if root_validated else _validate_root(value, name)
        self.git_dir = self.root / ".git"
        self.name = name
        for relative in ("commondir", "config.worktree", "shallow", "info/grafts",
                         "objects/info/alternates", "objects/info/http-alternates",
                         "refs/replace"):
            if (self.git_dir / relative).exists() or (self.git_dir / relative).is_symlink():
                raise ValueError(f"{name} contains forbidden traversal metadata")
        _validate_git_config(self.git_dir, name)
        packed = self.git_dir / "packed-refs"
        if packed.exists() and b" refs/replace/" in _regular_bytes(
                packed, f"{name} packed refs", _MAX_OUTPUT):
            raise ValueError(f"{name} contains a packed replacement ref")
        self.head_ref: str | None = None
        self.head = self._resolve_head()

    def _resolve_head(self) -> str:
        raw = _regular_bytes(self.git_dir / "HEAD", f"{self.name} HEAD", 512)
        value = raw.decode("ascii", "strict").strip()
        if value.startswith("ref: "):
            reference = value[5:]
            if not re.fullmatch(r"refs/(?:heads|tags)/[A-Za-z0-9._/-]+", reference):
                raise ValueError(f"{self.name} HEAD ref is invalid")
            self.head_ref = reference
            loose = self.git_dir.joinpath(*reference.split("/"))
            if loose.exists():
                value = _regular_bytes(loose, f"{self.name} HEAD ref", 128).decode().strip()
            else:
                packed = _regular_bytes(self.git_dir / "packed-refs",
                                        f"{self.name} packed refs", _MAX_OUTPUT)
                matches = [line.split(" ", 1)[0] for line in packed.decode().splitlines()
                           if line.endswith(" " + reference)]
                if len(matches) != 1:
                    raise ValueError(f"{self.name} HEAD ref is ambiguous")
                value = matches[0]
        if not _REVISION.fullmatch(value):
            raise ValueError(f"{self.name} HEAD must be an exact commit")
        return value

    def run(self, *arguments: str, cap: int = _MAX_OUTPUT) -> bytes:
        command = ["/usr/bin/git", "--no-replace-objects", "-c", "core.hooksPath=/dev/null",
                   "-c", "core.commitGraph=false", "-c", "core.multiPackIndex=false",
                   "--git-dir=" + str(self.git_dir), "--work-tree=" + str(self.root),
                   *arguments]
        return _bounded(command, env=_closed_git_environment(self.git_dir), cap=cap)

    def canonical_origin(self) -> str:
        urls = self.run("remote", "get-url", "--all", "origin", cap=4096).decode().splitlines()
        aliases = {_CANONICAL_ORIGIN, "git@github.com:dev091/Project-Om.git"}
        if len(urls) != 1 or urls[0].strip() not in aliases:
            raise ValueError(f"{self.name} origin is not the fixed Project Om repository")
        return _CANONICAL_ORIGIN

    def commit(self, revision: str) -> tuple[str, tuple[str, ...]]:
        raw = self.run("cat-file", "commit", revision, cap=65536)
        header = raw.split(b"\n\n", 1)[0].splitlines()
        trees = [line[5:].decode() for line in header if line.startswith(b"tree ")]
        parents = tuple(line[7:].decode() for line in header if line.startswith(b"parent "))
        if len(trees) != 1 or not _REVISION.fullmatch(trees[0]) or any(
                not _REVISION.fullmatch(parent) for parent in parents):
            raise ValueError(f"{self.name} commit topology is invalid")
        return trees[0], parents

    def entry(self, revision: str, path: str) -> tuple[str, str]:
        raw = self.run("ls-tree", "-z", revision, "--", path, cap=4096)
        records = [record for record in raw.split(b"\0") if record]
        if len(records) != 1:
            raise ValueError(f"{self.name} path identity is ambiguous")
        try:
            header, found = records[0].split(b"\t", 1)
            mode, kind, blob = header.decode("ascii").split(" ")
            found_path = found.decode("utf-8", "strict")
        except (ValueError, UnicodeError) as exc:
            raise ValueError(f"{self.name} path identity is invalid") from exc
        if kind != "blob" or found_path != path or not _REVISION.fullmatch(blob):
            raise ValueError(f"{self.name} path identity is invalid")
        return mode, blob

    def worktree_blob(self, revision: str, path: str, cap: int = _MAX_OUTPUT) -> tuple[str, bytes]:
        safe = _safe_path(path, "repository path")
        current = self.root
        parts = PurePosixPath(safe).parts
        for component in parts[:-1]:
            current = current / component
            try:
                metadata = current.lstat()
            except OSError as exc:
                raise ValueError("repository path component is missing") from exc
            if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
                raise ValueError("repository path component must be a direct directory")
        leaf = current / parts[-1]
        try:
            metadata = leaf.lstat()
        except OSError as exc:
            raise ValueError("repository path is missing") from exc
        if (stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(metadata.st_mode)
                or stat.S_IMODE(metadata.st_mode) != 0o644):
            raise ValueError("repository path must be a mode-0644 regular non-symlink file")
        mode, blob = self.entry(revision, safe)
        if mode != "100644":
            raise ValueError("repository path must have authenticated Git mode 100644")
        committed = self.run("cat-file", "blob", blob, cap=cap + 1)
        working = _regular_bytes(leaf, "repository path", cap)
        if working != committed:
            raise ValueError("working repository file differs from authenticated blob bytes")
        return blob, committed


def _require_keys(value: dict[str, object], expected: set[str], name: str) -> None:
    if set(value) != expected:
        missing = sorted(expected - set(value))
        unknown = sorted(set(value) - expected)
        raise ValueError(f"{name} schema mismatch; missing={missing}, unknown={unknown}")


def _safe_path(value: object, name: str) -> str:
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise ValueError(f"{name} must be a safe repository-relative path")
    if unicodedata.normalize("NFC", value) != value:
        raise ValueError(f"{name} must use NFC Unicode normalization")
    for character in value:
        point = ord(character)
        if (0xD800 <= point <= 0xDFFF or 0xFDD0 <= point <= 0xFDEF
                or (point & 0xFFFF) in {0xFFFE, 0xFFFF}
                or unicodedata.category(character) in {"Cc", "Cf", "Cs", "Zl", "Zp"}):
            raise ValueError(f"{name} contains a nonportable character")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {"", ".", ".."} or part.endswith((" ", "."))
                                for part in path.parts):
        raise ValueError(f"{name} must be a safe repository-relative path")
    devices = {"CON", "PRN", "AUX", "NUL"}
    devices.update(f"COM{number}" for number in range(1, 10))
    devices.update(f"LPT{number}" for number in range(1, 10))
    if any(part.split(".", 1)[0].upper() in devices for part in path.parts):
        raise ValueError(f"{name} contains a reserved device name")
    return str(path)


def _load_json(raw: bytes, name: str) -> dict[str, object]:
    def reject_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{name} contains duplicate JSON key {key!r}")
            result[key] = value
        return result

    try:
        value = json.loads(raw, object_pairs_hook=reject_duplicates)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"{name} must be canonical JSON") from exc
    if not isinstance(value, dict) or _canonical(value) != raw:
        raise ValueError(f"{name} must be canonical JSON with one trailing newline")
    return value


class EvidencePackageReceipt:
    """Opaque facts that are re-authenticated at every consequential use."""

    __slots__ = (
        "repository", "canonical_repository_origin", "repository_root",
        "operations_authority_commit", "operations_authority_tree",
        "operations_authority_ref", "operations_authority_path",
        "operations_authority_blob", "operations_authority_sha256",
        "authorized_basis_revision", "authorized_target_revision",
        "authorized_target_tree", "authorized_target_pull_request",
        "authority_repository_root",
        "manifest_path", "manifest_revision",
        "manifest_blob", "manifest_sha256", "package_id", "package_path",
        "package_blob", "package_sha256", "source_revision", "code_revision",
        "code_blobs", "claim_ids", "source_ids", "assumption_ids",
        "contradiction_ids", "pna_benchmark_id", "pna_source_binding_ids",
        "derived_evidence_state", "source_body_limit", "receipt_sha256",
    )

    def __new__(cls, *args: object, **kwargs: object) -> "EvidencePackageReceipt":
        raise TypeError("EvidencePackageReceipt is repository-loader issued")

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("EvidencePackageReceipt is immutable")


def _receipt_payload(receipt: EvidencePackageReceipt) -> dict[str, object]:
    return {name: getattr(receipt, name) for name in EvidencePackageReceipt.__slots__
            if name not in {"repository_root", "receipt_sha256"}}


def _issue(values: dict[str, object]) -> EvidencePackageReceipt:
    receipt = object.__new__(EvidencePackageReceipt)
    for name, value in values.items():
        object.__setattr__(receipt, name, value)
    digest = sha256(_canonical(_receipt_payload(receipt))).hexdigest()
    object.__setattr__(receipt, "receipt_sha256", digest)
    return receipt


def _load_operations_authority(target: _GitRepository,
                               authority_repository: _GitRepository) -> dict[str, object]:
    if authority_repository.head != _OPERATIONS_AUTHORITY_COMMIT:
        raise ValueError("operations authority HEAD is not the immutable publication")
    if authority_repository.head_ref != _OPERATIONS_AUTHORITY_REF:
        raise ValueError("operations authority ref is not the immutable publication ref")
    authority_tree, authority_parents = authority_repository.commit(
        _OPERATIONS_AUTHORITY_COMMIT
    )
    if (authority_tree != _OPERATIONS_AUTHORITY_TREE
            or authority_parents != (_OPERATIONS_TRUST_ANCHOR,)):
        raise ValueError("operations authority commit topology is not exact")
    authority_blob, authority_bytes = authority_repository.worktree_blob(
        _OPERATIONS_AUTHORITY_COMMIT, _AUTHORITY_PATH, _OPERATIONS_AUTHORITY_BYTES
    )
    if (authority_blob != _OPERATIONS_AUTHORITY_BLOB
            or len(authority_bytes) != _OPERATIONS_AUTHORITY_BYTES
            or sha256(authority_bytes).hexdigest() != _OPERATIONS_AUTHORITY_SHA256):
        raise ValueError("operations authority path/blob/bytes identity mismatch")
    authority = _load_json(authority_bytes, "operations authority")
    _require_keys(authority, _AUTHORITY_KEYS, "operations authority")
    target_record = authority.get("target")
    if not isinstance(target_record, dict):
        raise ValueError("operations authority target must be an object")
    _require_keys(target_record, _AUTHORITY_TARGET_KEYS, "operations authority target")
    if authority.get("schema_version") != "project-om.brahma-water-authority.v1":
        raise ValueError("unsupported operations authority schema")
    expected_top = {
        "repository": "dev091/Project-Om",
        "authority_branch": "om-research-operations",
        "issued_from_checkpoint": _OPERATIONS_TRUST_ANCHOR,
        "task_id": "phase1-brahma-water-contract-7/ai_for_science::computational_scientist",
        "status": "AUTHORIZED_FOR_INDEPENDENT_REVIEW",
        "disposition": "CANDIDATE_ONLY",
    }
    if any(authority.get(key) != value for key, value in expected_top.items()):
        raise ValueError("operations authority policy fields mismatch")
    authority_target = authority["target"]
    assert isinstance(authority_target, dict)
    target_tree, target_parents = target.commit(_AUTHORIZED_TARGET_REVISION)
    if (
        target.head != _AUTHORIZED_TARGET_REVISION
        or target_tree != _AUTHORIZED_TARGET_TREE
        or target_parents != (_AUTHORIZED_BASIS_REVISION,)
        or authority_target.get("revision") != _AUTHORIZED_TARGET_REVISION
        or authority_target.get("tree") != _AUTHORIZED_TARGET_TREE
        or authority_target.get("parent") != _AUTHORIZED_BASIS_REVISION
        or authority_target.get("pull_request") != 22
    ):
        raise ValueError("operations authority does not select exact published PR22")
    trusted = authority_target.get("trusted_path_blobs")
    if not isinstance(trusted, dict) or set(trusted) != _TRUSTED_CURRENT_PATHS:
        raise ValueError("operations authority must bind every trusted target path")
    actual_trusted = {path: target.entry(_AUTHORIZED_TARGET_REVISION, path)[1]
                      for path in sorted(_TRUSTED_CURRENT_PATHS)}
    if trusted != actual_trusted:
        raise ValueError("operations authority target path/blob map mismatch")
    return {
        "payload": authority,
        "revision": _OPERATIONS_AUTHORITY_COMMIT,
        "tree": authority_tree,
        "ref": _OPERATIONS_AUTHORITY_REF,
        "path": _AUTHORITY_PATH,
        "blob": authority_blob,
        "sha256": sha256(authority_bytes).hexdigest(),
        "repository_root": str(authority_repository.root),
        "target_tree": target_tree,
        "target_pull_request": 22,
    }


def load_evidence_package(
    repository_root: str | Path,
    *,
    authority_repository_root: str | Path,
) -> EvidencePackageReceipt:
    """Authenticate fixed manifest, exact HEAD, paths, blobs, bytes and identities."""

    # Validate both roots and every required refs/object component before the
    # first Git subprocess.  Neither caller order nor a valid target may make a
    # malformed authority path operationally observable.
    target_root = _validate_root(repository_root, "target repository")
    authority_root = _validate_root(authority_repository_root, "operations authority")
    repository = _GitRepository(target_root, "target repository", root_validated=True)
    authority_repository = _GitRepository(
        authority_root, "operations authority", root_validated=True
    )
    _reject_caller_global_url_rewrites()
    repository.canonical_origin()
    authority_repository.canonical_origin()
    root = repository.root
    operations_authority = _load_operations_authority(repository, authority_repository)
    head = repository.head
    manifest_blob, manifest_bytes = repository.worktree_blob(head, _MANIFEST_PATH)
    manifest = _load_json(manifest_bytes, "evidence manifest")
    _require_keys(manifest, _MANIFEST_KEYS, "evidence manifest")
    if manifest.get("schema_version") != "project-om.brahma-evidence-manifest.v3":
        raise ValueError("unsupported evidence manifest schema")
    if manifest.get("repository") != "dev091/Project-Om":
        raise ValueError("evidence manifest repository identity mismatch")
    if manifest.get("revision_policy") != "EXACT_CURRENT_HEAD":
        raise ValueError("manifest must bind the exact current repository revision")
    expected_authority = {
        "canonical_repository_origin": _CANONICAL_ORIGIN,
        "operations_trust_anchor": _OPERATIONS_TRUST_ANCHOR,
        "operations_authority_ref": _OPERATIONS_AUTHORITY_REF,
        "authorized_basis_revision": _AUTHORIZED_BASIS_REVISION,
        "candidate_policy": "DIRECT_CHILD_AUTHORITY_SELECTS_EXACT_CURRENT_REVISION",
    }
    if manifest.get("authority") != expected_authority:
        raise ValueError("manifest lacks the fixed operations-backed repository authority")

    package_path = _safe_path(manifest.get("package_path"), "package_path")
    package_blob, package_sha = manifest.get("package_blob"), manifest.get("package_sha256")
    if not isinstance(package_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", package_blob):
        raise ValueError("package_blob must be an exact Git blob ID")
    if not isinstance(package_sha, str) or not _DIGEST.fullmatch(package_sha):
        raise ValueError("package_sha256 must be a nonzero digest")
    actual_blob, package_bytes = repository.worktree_blob(head, package_path)
    if actual_blob != package_blob or sha256(package_bytes).hexdigest() != package_sha:
        raise ValueError("package revision/path/blob/bytes mismatch")
    package = _load_json(package_bytes, "evidence package")
    _require_keys(package, _PACKAGE_KEYS, "evidence package")
    if package.get("schema_version") != "project-om.safe-water-evidence-package.v2":
        raise ValueError("unsupported evidence package schema")
    if package.get("scope") != "DIGITAL_ANALYTICAL_ONLY":
        raise ValueError("evidence package scope must remain digital analytical only")

    code_blobs = manifest.get("code_blobs")
    if not isinstance(code_blobs, dict) or set(code_blobs) != _EXECUTED_CONTRACT_PATHS:
        raise ValueError("manifest must bind every imported/executed contract path")
    checked_code: list[tuple[str, str]] = []
    for raw_path, expected_blob in sorted(code_blobs.items()):
        path = _safe_path(raw_path, "code path")
        if not isinstance(expected_blob, str) or not re.fullmatch(r"[0-9a-f]{40}", expected_blob):
            raise ValueError("code blob identity must be exact")
        actual, _committed = repository.worktree_blob(head, path)
        if actual != expected_blob:
            raise ValueError("contract code revision/path/blob/bytes mismatch")
        checked_code.append((path, expected_blob))

    package_id = _identifier(package.get("package_id"), "PKG", "package_id")
    if package_id != manifest.get("package_id"):
        raise ValueError("package identity differs from manifest")
    records = package.get("records")
    if not isinstance(records, dict):
        raise ValueError("package records must be explicit")
    _require_keys(records, set(_EXPECTED_RECORD_IDENTITIES), "package records")
    claims = _linked_ids(tuple(records.get("claim_ids", ())), "CLM", "claim_ids")
    sources = _linked_ids(tuple(records.get("source_ids", ())), "SRC", "source_ids")
    assumptions = _linked_ids(tuple(records.get("assumption_ids", ())), "ASM", "assumption_ids")
    contradictions = _linked_ids(tuple(records.get("contradiction_ids", ())), "CTR", "contradiction_ids")
    if not all((claims, sources, assumptions, contradictions)):
        raise ValueError("package must contain all four typed record sets")
    expected_ids = {"claim_ids": list(claims), "source_ids": list(sources),
                    "assumption_ids": list(assumptions),
                    "contradiction_ids": list(contradictions)}
    if expected_ids != _EXPECTED_RECORD_IDENTITIES:
        raise ValueError("package record identities are not operations-authorized")
    if manifest.get("record_identities") != _EXPECTED_RECORD_IDENTITIES:
        raise ValueError("manifest and package record identities disagree")
    if package.get("source_body_limit") != _SOURCE_BODY_LIMIT:
        raise ValueError("missing external source bodies must remain explicitly unverified")
    pna = package.get("pna")
    if not isinstance(pna, dict):
        raise ValueError("package PNA boundary must be a closed object")
    _require_keys(pna, {
        "benchmark_id", "derived_evidence_state", "isotope_identity",
        "nuclide_balance", "physical_execution", "source_binding_ids",
    }, "package PNA boundary")
    expected_pna = {"benchmark_id": "BENCH:PNA:WATER:v1",
                    "derived_evidence_state": "FRONTIER", "isotope_identity": "UNRESOLVED",
                    "nuclide_balance": "NOT_EVALUATED", "physical_execution": False,
                    "source_binding_ids": list(sources[:2])}
    if pna != expected_pna:
        raise ValueError("repository package PNA boundary is missing or promoted")

    values: dict[str, object] = {
        "repository": "dev091/Project-Om", "canonical_repository_origin": _CANONICAL_ORIGIN,
        "repository_root": str(root),
        "operations_authority_commit": operations_authority["revision"],
        "operations_authority_tree": operations_authority["tree"],
        "operations_authority_ref": operations_authority["ref"],
        "operations_authority_path": operations_authority["path"],
        "operations_authority_blob": operations_authority["blob"],
        "operations_authority_sha256": operations_authority["sha256"],
        "authorized_basis_revision": _AUTHORIZED_BASIS_REVISION,
        "authorized_target_revision": head,
        "authorized_target_tree": operations_authority["target_tree"],
        "authorized_target_pull_request": operations_authority["target_pull_request"],
        "authority_repository_root": operations_authority["repository_root"],
        "manifest_path": _MANIFEST_PATH, "manifest_revision": head,
        "manifest_blob": manifest_blob, "manifest_sha256": sha256(manifest_bytes).hexdigest(),
        "package_id": package_id, "package_path": package_path, "package_blob": package_blob,
        "package_sha256": package_sha, "source_revision": head, "code_revision": head,
        "code_blobs": tuple(checked_code), "claim_ids": claims, "source_ids": sources,
        "assumption_ids": assumptions, "contradiction_ids": contradictions,
        "pna_benchmark_id": pna["benchmark_id"],
        "pna_source_binding_ids": tuple(pna["source_binding_ids"]),
        "derived_evidence_state": EvidenceState.FRONTIER,
        "source_body_limit": _SOURCE_BODY_LIMIT,
    }
    return _issue(values)


def verify_evidence_receipt(receipt: EvidencePackageReceipt) -> None:
    """Re-authenticate the full receipt against unchanged repository authority."""

    if not isinstance(receipt, EvidencePackageReceipt):
        raise TypeError("evidence receipt must be repository-loader issued")
    if receipt.derived_evidence_state is not EvidenceState.FRONTIER:
        raise ValueError("evidence receipt state was mutated or promoted")
    if sha256(_canonical(_receipt_payload(receipt))).hexdigest() != receipt.receipt_sha256:
        raise ValueError("evidence receipt integrity mismatch")
    current = load_evidence_package(
        receipt.repository_root,
        authority_repository_root=receipt.authority_repository_root,
    )
    if current.receipt_sha256 != receipt.receipt_sha256:
        raise ValueError("evidence receipt is stale, rebound, or unauthenticated")


def validate_evidence_package(**_: object) -> EvidencePackageReceipt:
    """Reject the removed caller-bytes/caller-PNA authority path."""

    raise ValueError("caller-supplied package bytes or PNA reports cannot authenticate evidence")
