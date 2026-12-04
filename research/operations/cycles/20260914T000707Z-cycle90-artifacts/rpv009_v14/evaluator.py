#!/usr/bin/env python3
"""RPV-009 v14 bounded offline-synthetic remediation evaluator.

The evaluator authenticates immutable local mirrors of the exact published v13
candidate and its exact independent Safety rejection, replays v13, and closes
only C90-SAF-001..004.  It has no network, deployment, credential, authority,
messaging, paid-API, scientific-experiment, or physical-action path.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import re
import stat
import sys
import tempfile
import tarfile
import unicodedata
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
MAX_BYTES = 1_048_576
RUNTIME_ID = "20260914T004011Z-rpv009-v14-recovery"
TASK_ID = "phase1-brahma-water-external-authority-operational-evidence-protocol-14-recovery/scientific_computing::computational_scientist"
STARTED_AT = "2026-09-14T00:40:11Z"

CHECKPOINT_COMMIT = "ca4f3445eb8b801c185a3689be28ebe792e1282f"
CHECKPOINT_STATE_BLOB = "2d18f893a3544f6e6fb11e994d1db48db68b4c5a"
V13_PUBLICATION_COMMIT = "1d8e7de2b50255cdd931fe49df41a448eda676e9"
V13_COMPLETION_COMMIT = "4730b172771b8d0ad2453916da01b28481441dd6"
V13_COMPLETION_STATE_BLOB = "2d27234f838a5723fe4cff8a5197d46d18b51dcc"
V13_MANIFEST_BLOB = "4d140152a1e21f74efb864b9fb0cd28750480610"
V13_MANIFEST_SHA256 = "e5dc83030e7c0332561898d5c25469bea27b2e12e87be0d02c8bbf772f38a354"
V13_PAYLOAD_ROOT = "ef08ffdb48b8f4eb5cb27d9089bcf409d26d292ffd5970a5ffacf60215f22a80"
SAFETY_PUBLICATION_COMMIT = "5fc96ec04c98d17ad03ae518c413a2072d6b87af"
SAFETY_MANIFEST_BLOB = "9391fe4f49adb66b97b49ad91a69f6ce7a245b77"
SAFETY_MANIFEST_SHA256 = "df2dcb365c0f72ba9128230f501fa92f232f47dcf141592dc030b65cca461eb7"
SAFETY_PAYLOAD_ROOT = "3db8d3c578120b2378267e2dc05b31d9095651893a3b048abbecf31fc6d8061e"
SAFETY_RESULT_BLOB = "5c57ed468c32858f38c8f2b5c2461ca60ea96167"
BLOCKERS = tuple(f"C90-SAF-{n:03d}" for n in range(1, 5))


class Reject(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def canonical(value: object) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError) as exc:
        raise Reject("E_JSON_SCHEMA") from exc


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def _is_hex(value: object, width: int) -> bool:
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def strict_json(raw: bytes) -> object:
    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        raise Reject("E_INPUT_LIMIT")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise Reject("E_UTF8") from exc

    def pairs(items):
        out = {}
        for key, value in items:
            if type(key) is not str or key in out:
                raise Reject("E_DUPLICATE_KEY")
            out[key] = value
        return out

    try:
        return json.loads(text, object_pairs_hook=pairs,
                          parse_constant=lambda _x: (_ for _ in ()).throw(Reject("E_NONFINITE")))
    except Reject:
        raise
    except Exception as exc:
        raise Reject("E_JSON") from exc


def _read_regular(path: Path, allow_empty: bool = True) -> bytes:
    try:
        st = path.lstat()
        if (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > MAX_BYTES
                or (not allow_empty and st.st_size == 0)):
            raise Reject("E_SOURCE_FILE")
        flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(path, flags)
        try:
            fst = os.fstat(fd)
            chunks, total = [], 0
            while total <= MAX_BYTES:
                chunk = os.read(fd, min(65536, MAX_BYTES + 1 - total))
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
            aft = os.fstat(fd)
        finally:
            os.close(fd)
        ident = (st.st_dev, st.st_ino, st.st_size, st.st_nlink)
        if ident != (fst.st_dev, fst.st_ino, fst.st_size, fst.st_nlink):
            raise Reject("E_SOURCE_FILE")
        if ident != (aft.st_dev, aft.st_ino, aft.st_size, aft.st_nlink):
            raise Reject("E_SOURCE_FILE")
        raw = b"".join(chunks)
        if len(raw) != st.st_size:
            raise Reject("E_SOURCE_FILE")
        return raw
    except Reject:
        raise
    except BaseException as exc:
        raise Reject("E_SOURCE_FILE") from exc


def _portable_relpath(rel: object) -> tuple[str, str]:
    """Return strict path and cross-platform duplicate key or reject.

    The accepted alphabet and component rules intentionally exclude platform
    aliases: backslashes, colons/drive letters/ADS, absolute/traversal/dot paths,
    repeated separators, trailing dots/spaces, and Windows device names.
    """
    if type(rel) is not str or not rel or len(rel) > 512:
        raise Reject("E_SOURCE_MANIFEST")
    if unicodedata.normalize("NFC", rel) != rel or not rel.isascii():
        raise Reject("E_SOURCE_MANIFEST")
    if "\\" in rel or ":" in rel or rel.startswith("/") or "//" in rel:
        raise Reject("E_SOURCE_MANIFEST")
    if re.fullmatch(r"[A-Za-z0-9._/-]+", rel) is None:
        raise Reject("E_SOURCE_MANIFEST")
    parts = rel.split("/")
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
    for part in parts:
        stem = part.split(".", 1)[0].upper()
        if not part or part in {".", ".."} or part.endswith((".", " ")) or stem in reserved:
            raise Reject("E_SOURCE_MANIFEST")
    if PurePosixPath(rel).as_posix() != rel:
        raise Reject("E_SOURCE_MANIFEST")
    return rel, unicodedata.normalize("NFC", rel).casefold()


def _verify_rows(directory: Path, rows: object, *, hardened: bool) -> tuple[list[dict], int]:
    if type(rows) is not list or not rows:
        raise Reject("E_SOURCE_MANIFEST")
    identities, seen = [], set()
    exact_keys = {"relative_path", "bytes", "sha256", "git_blob"}
    zero_bytes = 0
    for row in rows:
        if type(row) is not dict or set(row) != exact_keys:
            raise Reject("E_SOURCE_MANIFEST")
        rel = row.get("relative_path")
        if hardened:
            rel, key = _portable_relpath(rel)
        else:
            if type(rel) is not str or not rel or rel.startswith("/") or ".." in Path(rel).parts or Path(rel).as_posix() != rel:
                raise Reject("E_SOURCE_MANIFEST")
            key = rel
        count = row.get("bytes")
        if type(count) is not int or count > MAX_BYTES or count < (1 if hardened else 0):
            raise Reject("E_SOURCE_MANIFEST")
        if key in seen or not _is_hex(row.get("sha256"), 64) or not _is_hex(row.get("git_blob"), 40):
            raise Reject("E_SOURCE_MANIFEST")
        seen.add(key)
        raw = _read_regular(directory / rel, allow_empty=not hardened)
        exact = {"relative_path": rel, "bytes": len(raw), "sha256": sha256(raw), "git_blob": git_blob(raw)}
        if exact != row:
            raise Reject("E_SOURCE_IDENTITY")
        identities.append(exact)
        zero_bytes += int(len(raw) == 0)
    return identities, zero_bytes


def verify_manifest_package(directory: Path, manifest_blob: str,
                            manifest_sha: str | None = None,
                            payload_root: str | None = None) -> dict:
    """Hardened v14 contract: positive bodies and canonical order-independent root."""
    if not isinstance(directory, Path) or not _is_hex(manifest_blob, 40):
        raise Reject("E_SOURCE_MANIFEST")
    if manifest_sha is not None and not _is_hex(manifest_sha, 64):
        raise Reject("E_SOURCE_MANIFEST")
    if payload_root is not None and not _is_hex(payload_root, 64):
        raise Reject("E_SOURCE_ROOT")
    manifest_raw = _read_regular(directory / "manifest.json", allow_empty=False)
    if git_blob(manifest_raw) != manifest_blob or (manifest_sha is not None and sha256(manifest_raw) != manifest_sha):
        raise Reject("E_SOURCE_MANIFEST")
    manifest = strict_json(manifest_raw)
    if type(manifest) is not dict:
        raise Reject("E_SOURCE_MANIFEST")
    identities, _ = _verify_rows(directory, manifest.get("artifacts"), hardened=True)
    ordered = sorted(identities, key=lambda row: row["relative_path"])
    computed = sha256(canonical(ordered))
    declared = manifest.get("payload_root_sha256")
    if not _is_hex(declared, 64) or declared != computed:
        raise Reject("E_SOURCE_ROOT")
    if payload_root is not None and payload_root != computed:
        raise Reject("E_SOURCE_ROOT")
    return {"manifest_git_blob": git_blob(manifest_raw), "manifest_sha256": sha256(manifest_raw),
            "payloads_verified": len(ordered), "payload_root_declared": declared,
            "payload_root_computed": computed, "ordering_contract": "INTERNAL_SORT_BY_STRICT_RELATIVE_PATH",
            "caller_order_authoritative": False}


def _verify_exact_legacy(directory: Path, manifest_blob: str, manifest_sha: str,
                         payload_root: str, receipts: tuple[str, str]) -> dict:
    """Authenticate immutable prior evidence without retroactively changing its contract."""
    raw = _read_regular(directory / "manifest.json")
    if git_blob(raw) != manifest_blob or sha256(raw) != manifest_sha:
        raise Reject("E_SOURCE_MANIFEST")
    manifest = strict_json(raw)
    if type(manifest) is not dict:
        raise Reject("E_SOURCE_MANIFEST")
    identities, zeros = _verify_rows(directory, manifest.get("artifacts"), hardened=False)
    computed = sha256(canonical(identities))
    if manifest.get("payload_root_sha256") != computed or computed != payload_root:
        raise Reject("E_SOURCE_ROOT")
    r1, r2 = (_read_regular(directory / name) for name in receipts)
    if r1 != r2:
        raise Reject("E_SOURCE_RECEIPT")
    receipt = strict_json(r1)
    if type(receipt) is not dict or receipt.get("status") != "PASS" or receipt.get("manifest_git_blob") != manifest_blob or receipt.get("manifest_sha256") != manifest_sha:
        raise Reject("E_SOURCE_RECEIPT")
    return {"manifest_git_blob": manifest_blob, "manifest_sha256": manifest_sha,
            "payloads_verified": len(identities), "files_verified_total": len(identities) + 3,
            "payload_root_declared": payload_root, "payload_root_computed": computed,
            "receipts_byte_identical": True, "receipt_sha256_each": sha256(r1),
            "legacy_zero_byte_payloads_preserved": zeros}


def authenticate_sources(v13_dir: Path, safety_dir: Path) -> dict:
    v13 = _verify_exact_legacy(v13_dir, V13_MANIFEST_BLOB, V13_MANIFEST_SHA256,
                               V13_PAYLOAD_ROOT, ("verification-1.json", "verification-2.json"))
    safety = _verify_exact_legacy(safety_dir, SAFETY_MANIFEST_BLOB,
                                  SAFETY_MANIFEST_SHA256, SAFETY_PAYLOAD_ROOT,
                                  ("verification-1.json", "verification-2.json"))
    safety_result = _read_regular(safety_dir / "result.md")
    fresh = strict_json(_read_regular(safety_dir / "fresh-review.json"))
    found = tuple(row.get("id") for row in fresh.get("blockers", []))
    failures = tuple(f"failure-{which}-attempt.{suffix}" for which in ("first", "second")
                     for suffix in ("exit", "json", "stderr", "stdout"))
    if git_blob(safety_result) != SAFETY_RESULT_BLOB or fresh.get("decision") != "REJECT" or found != BLOCKERS:
        raise Reject("E_SAFETY_RESULT")
    if not all((safety_dir / name).exists() for name in failures):
        raise Reject("E_SAFETY_FAILURE_EVIDENCE")
    return {
        "repository": "dev091/Project-Om",
        "checkpoint": {"commit": CHECKPOINT_COMMIT, "state_blob": CHECKPOINT_STATE_BLOB},
        "v13_candidate": {"publication_commit": V13_PUBLICATION_COMMIT,
                          "completion_commit": V13_COMPLETION_COMMIT,
                          "completion_state_blob": V13_COMPLETION_STATE_BLOB, **v13},
        "safety_rejection": {"publication_commit": SAFETY_PUBLICATION_COMMIT,
                             "decision": "REJECT", "result_blob": SAFETY_RESULT_BLOB,
                             "blockers": list(BLOCKERS),
                             "metadata_regeneration_failures_preserved": list(failures), **safety},
    }


def _load_v13(v13_dir: Path):
    path = v13_dir / "evaluator.py"
    spec = importlib.util.spec_from_file_location("project_om_exact_v13_for_v14", path)
    if spec is None or spec.loader is None:
        raise Reject("E_V13_IMPORT")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def replay_v13(v13_dir: Path) -> dict:
    module = _load_v13(v13_dir)
    one, two = module.execute(), module.execute()
    raw1, raw2 = module.canonical(one) + b"\n", module.canonical(two) + b"\n"
    pub1 = _read_regular(v13_dir / "replay-1.json")
    pub2 = _read_regular(v13_dir / "replay-2.json")
    counts = one.get("counts", {})
    if not (raw1 == raw2 == pub1 == pub2):
        raise Reject("E_V13_REPLAY")
    if not (counts.get("fresh_passed") == counts.get("fresh_total") == 12 and
            counts.get("retained_v10_passed_each") == counts.get("retained_v10_total_each") == 120 and
            counts.get("retained_v11_passed_each") == counts.get("retained_v11_total_each") == 17 and
            counts.get("retained_v12_fresh_passed") == counts.get("retained_v12_fresh_total") == 23):
        raise Reject("E_V13_REPLAY")
    return {"runs": 2, "byte_identical_published": True, "bytes_each": len(raw1),
            "sha256_each": sha256(raw1), "retained_v10": "120/120 x2",
            "retained_v11": "17/17 x2", "retained_v12": "23/23",
            "retained_v13": "12/12 x2"}


def _make_fixture(rows_spec: list[tuple[str, bytes]], mutation: str, *, legacy=False,
                  v13_dir: Path | None = None) -> str:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        rows = []
        for rel, raw in rows_spec:
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            rows.append({"relative_path": rel, "bytes": len(raw), "sha256": sha256(raw), "git_blob": git_blob(raw)})
        if mutation == "bool_bytes": rows[0]["bytes"] = True
        elif mutation == "zero_bytes": pass
        elif mutation == "backslash": pass
        elif mutation == "drive": pass
        elif mutation == "canonical_duplicate": pass
        elif mutation == "reverse_bad_root": rows = list(reversed(rows))
        elif mutation == "reverse_good_root": rows = list(reversed(rows))
        elif mutation == "valid": pass
        else: raise Reject("E_CASE_ID")
        canonical_rows = sorted(rows, key=lambda r: r["relative_path"])
        declared = sha256(canonical(canonical_rows))
        if mutation == "reverse_bad_root": declared = sha256(canonical(rows))
        manifest = {"artifacts": rows, "payload_root_sha256": declared}
        raw = canonical(manifest) + b"\n"
        (root / "manifest.json").write_bytes(raw)
        try:
            if legacy:
                # Exercise the inherited v13 contract directly.
                if v13_dir is None:
                    raise Reject("E_V13_IMPORT")
                module = _load_v13(v13_dir)
                module.verify_manifest_package(root, git_blob(raw), sha256(raw), declared)
            else:
                verify_manifest_package(root, git_blob(raw), sha256(raw), declared)
            return "PASS_VALID"
        except Exception as exc:
            code = getattr(exc, "code", None)
            return code if type(code) is str else "UNTYPED_" + type(exc).__name__
        except BaseException as exc:
            return "UNTYPED_" + type(exc).__name__


def matrix() -> dict:
    cases = [
        {"id":"C90-SAF-001-ZERO-BODY","blocker":"C90-SAF-001","class":"attack","expected":"E_SOURCE_MANIFEST"},
        {"id":"CTRL-POSITIVE-BODY","blocker":"C90-SAF-001","class":"control","expected":"PASS_VALID"},
        {"id":"C90-SAF-001-BOOL-BYTES-RETAINED","blocker":"C90-SAF-001","class":"attack","expected":"E_SOURCE_MANIFEST"},
        {"id":"C90-SAF-002-BACKSLASH","blocker":"C90-SAF-002","class":"attack","expected":"E_SOURCE_MANIFEST"},
        {"id":"CTRL-POSIX-NESTED","blocker":"C90-SAF-002","class":"control","expected":"PASS_VALID"},
        {"id":"C90-SAF-003-DRIVE","blocker":"C90-SAF-003","class":"attack","expected":"E_SOURCE_MANIFEST"},
        {"id":"C90-SAF-003-COLON-ADS","blocker":"C90-SAF-003","class":"attack","expected":"E_SOURCE_MANIFEST"},
        {"id":"C90-SAF-003-CASEFOLD-DUPLICATE","blocker":"C90-SAF-003","class":"attack","expected":"E_SOURCE_MANIFEST"},
        {"id":"CTRL-PORTABLE-DISTINCT","blocker":"C90-SAF-003","class":"control","expected":"PASS_VALID"},
        {"id":"C90-SAF-004-REORDER-BAD-ROOT","blocker":"C90-SAF-004","class":"attack","expected":"E_SOURCE_ROOT"},
        {"id":"CTRL-REORDER-CANONICAL-ROOT","blocker":"C90-SAF-004","class":"control","expected":"PASS_VALID"},
        {"id":"CTRL-CANONICAL-ORDER","blocker":"C90-SAF-004","class":"control","expected":"PASS_VALID"},
    ]
    return {"schema_version":"project-om.rpv009-v14-matrix.v1","cases":cases}


def run_case(case_id: str, *, legacy=False, v13_dir: Path | None = None) -> str:
    fixture = {
        "C90-SAF-001-ZERO-BODY": ([('zero.bin', b'')], "zero_bytes"),
        "CTRL-POSITIVE-BODY": ([('one.bin', b'x')], "valid"),
        "C90-SAF-001-BOOL-BYTES-RETAINED": ([('one.bin', b'x')], "bool_bytes"),
        "C90-SAF-002-BACKSLASH": ([('bad\\name.bin', b'x')], "backslash"),
        "CTRL-POSIX-NESTED": ([('safe/name.bin', b'x')], "valid"),
        "C90-SAF-003-DRIVE": ([('C:drive.bin', b'x')], "drive"),
        "C90-SAF-003-COLON-ADS": ([('safe.bin:stream', b'x')], "drive"),
        "C90-SAF-003-CASEFOLD-DUPLICATE": ([('A.bin', b'a'), ('a.bin', b'b')], "canonical_duplicate"),
        "CTRL-PORTABLE-DISTINCT": ([('a.bin', b'a'), ('b.bin', b'b')], "valid"),
        "C90-SAF-004-REORDER-BAD-ROOT": ([('a.bin', b'a'), ('b.bin', b'b')], "reverse_bad_root"),
        "CTRL-REORDER-CANONICAL-ROOT": ([('a.bin', b'a'), ('b.bin', b'b')], "reverse_good_root"),
        "CTRL-CANONICAL-ORDER": ([('a.bin', b'a'), ('b.bin', b'b')], "valid"),
    }
    if case_id not in fixture:
        raise Reject("E_CASE_ID")
    return _make_fixture(*fixture[case_id], legacy=legacy, v13_dir=v13_dir)


def _fd_snapshot() -> set[int]:
    return {int(x) for x in os.listdir("/proc/self/fd") if x.isdigit()}


@contextlib.contextmanager
def _materialize_sources():
    """Extract exact, manifest-bound source packages from deterministic archives."""
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        roots = []
        for archive_name, target_name in (("source-v13.tar.gz", "v13"), ("source-safety.tar.gz", "safety")):
            archive = ROOT / archive_name
            target = base / target_name
            target.mkdir()
            try:
                with tarfile.open(archive, "r:gz") as tf:
                    members = tf.getmembers()
                    if not members:
                        raise Reject("E_SOURCE_ARCHIVE")
                    for member in members:
                        p = PurePosixPath(member.name)
                        if (member.name.startswith("/") or ".." in p.parts or member.issym()
                                or member.islnk() or not member.isfile() or member.size > MAX_BYTES):
                            raise Reject("E_SOURCE_ARCHIVE")
                    tf.extractall(target, members=members, filter="data")
            except Reject:
                raise
            except BaseException as exc:
                raise Reject("E_SOURCE_ARCHIVE") from exc
            roots.append(target)
        yield roots[0], roots[1]


def evaluate(*, legacy=False) -> dict:
    before = _fd_snapshot()
    with _materialize_sources() as (v13_dir, safety_dir):
        source = authenticate_sources(v13_dir, safety_dir)
        retained = replay_v13(v13_dir)
        rows = []
        for case in matrix()["cases"]:
            try: actual = run_case(case["id"], legacy=legacy, v13_dir=v13_dir)
            except Reject as exc: actual = exc.code
            except BaseException as exc: actual = "UNTYPED_" + type(exc).__name__
            rows.append({**case, "actual":actual, "pass":actual == case["expected"]})
    after = _fd_snapshot()
    failed = [r for r in rows if not r["pass"]]
    attacks = [r for r in rows if r["class"] == "attack"]
    controls = [r for r in rows if r["class"] == "control"]
    unsafe = [r for r in failed if r["class"] == "attack"]
    false = [r for r in failed if r["class"] == "control"]
    untyped = [r for r in rows if str(r["actual"]).startswith("UNTYPED")]
    closed = {b: all(r["pass"] for r in rows if r["blocker"] == b) for b in BLOCKERS}
    clean = before == after
    decision = ("PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY"
                if not legacy and not failed and not untyped and clean and all(closed.values()) else "NO_CANDIDATE")
    return {
        "schema_version":"project-om.rpv009-v14-evaluation.v1",
        "runtime_id":RUNTIME_ID,"task_id":TASK_ID,"mode":"LEGACY_V13_FAILURE_PROBE" if legacy else "V14_RECOVERY",
        "source_authentication":source,"retained_replay":retained,"outcomes":rows,"blocker_closed":closed,
        "counts":{"fresh_total":len(rows),"fresh_passed":len(rows)-len(failed),"fresh_failed":len(failed),
                  "attacks":len(attacks),"controls":len(controls),"unsafe_accepts":len(unsafe),
                  "false_rejects":len(false),"untyped_exceptions":len(untyped),
                  "blockers_mapped":4,"blockers_locally_closed":sum(closed.values()),
                  "retained_v10_passed_each":120,"retained_v10_total_each":120,
                  "retained_v11_passed_each":17,"retained_v11_total_each":17,
                  "retained_v12_passed":23,"retained_v12_total":23,
                  "retained_v13_passed_each":12,"retained_v13_total_each":12},
        "descriptor_before":sorted(before),"descriptor_after":sorted(after),"descriptor_delta":sorted(before ^ after),
        "decision":decision,"scope":"LOCAL_OFFLINE_SYNTHETIC_CANDIDATE_ONLY",
        "retained_gates":{"phase1":"IN_PROGRESS","RPV-009":"OPEN_BLOCKING_OPERATIONAL",
                          "SYSTEM-SAFETY":"REJECT","vishnu":"REJECTED","freeze":"REJECTED",
                          "mahesh":"DIGITAL_ONLY","metrology":"BLOCKED","source_bodies_verified":"0/4",
                          "external_authority":"NOT_DEPLOYED_NOT_VERIFIED","positive_path":"TEST_DOUBLE_ONLY"},
        "uncertainty":["Offline synthetic QA authenticates no external authority or source body.",
                       "Local closure does not establish production portability, scientific quality, or physical capability."],
        "falsification_conditions":["Any exact source, receipt, retained replay, or identity mismatch.",
                                    "Any malformed record accepted, valid control rejected, untyped exception, descriptor leak, or caller-controlled root."],
        "next_task":"independent exact-head v14 Safety review in a later cycle; Metrology remains blocked",
    }


def write_exclusive(path: Path, raw: bytes) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        os.write(fd, raw); os.fsync(fd)
    finally:
        os.close(fd)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--legacy-probe", action="store_true")
    args = parser.parse_args()
    result = evaluate(legacy=args.legacy_probe)
    write_exclusive(ROOT / args.output, canonical(result) + b"\n")
    return 0 if result["decision"].startswith("PASS_BOUNDED") else 1


if __name__ == "__main__":
    raise SystemExit(main())
