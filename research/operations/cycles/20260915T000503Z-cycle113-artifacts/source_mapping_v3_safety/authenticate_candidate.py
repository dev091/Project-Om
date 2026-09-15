from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / "cycle113-mapping-v3"
TARGET = "research/operations/cycles/20260915T000503Z-cycle113-artifacts/source_mapping_v3"
EXPECTED = [
    (f"{TARGET}/focused-run-1.txt", "3787d453556298f9f6f0a7a97edfa9284fab2142", 116, "87586abe109d7a1efb25cb64b321d392952f8b492387bb6fec8dc7b051315cd3"),
    (f"{TARGET}/focused-run-2.txt", "dc14b9fdf57ffdc9bbdab96d50dd1441e217c74e", 116, "5bb8b40040770827862692d0ce2cfa7c8ec3ab7b70397aac34345606fd8842c6"),
    (f"{TARGET}/frozen217_replay.py", "276b9bc25b0fa0aa00617927f9c203a014b4087c", 11539, "22d3cc59aff47e44feab77302028841361e155f9964e287a5feea1813b1b28b0"),
    (f"{TARGET}/frozen217-run-1.json", "110c313223788d8d5e52cb3b985439939a5c7cce", 27175, "54a058b1f5c3f861386e164784ccefe2c40f0cafe00123df81c495f8e3ab6723"),
    (f"{TARGET}/frozen217-run-2.json", "110c313223788d8d5e52cb3b985439939a5c7cce", 27175, "54a058b1f5c3f861386e164784ccefe2c40f0cafe00123df81c495f8e3ab6723"),
    (f"{TARGET}/repository-gate-run-1.txt", "d3b8a0dbeb646a72639b29559ed7085c41853af1", 404, "56ecfb2000c0eb09cee5a8df40b6a48e5e149aae428b76950ea7be94b3b84c3d"),
    (f"{TARGET}/repository-gate-run-2.txt", "a3a885897698951a30c99a1ac5b55e8dda3a5666", 404, "abf6782d9ca39112c8fe09f693bd94c358e08cce478c6a3bb8c29c1addb2bfe9"),
    (f"{TARGET}/reproduce.md", "af33db7eeb0bb1fcf3c58619d6ba9e70bcad0d46", 1117, "8036a2559b2e9a846adee4e43e844ac08cbb90db2efb49d87054935ea7da08fe"),
    (f"{TARGET}/result.json", "364b94761e3c51f75588d5851b65a65b60a83cb4", 2338, "5d52bd53ba5d24079e571f98e8498ac156968270e036526ef168f0a838d40747"),
    (f"{TARGET}/result.md", "ec8f95aa4e7cbda72d982e4facd50a04ec0a0211", 1615, "d65a1ae8932847b4c0d62b991b688b9a1a68115c1889dd4ded81aece3ebc1587"),
    (f"{TARGET}/retained17_replay.py", "35a36a109f296b195ade197674320e9f46f100e9", 3748, "2e8d991e1b3b939e1c03b68f665a9d5740bfb676453a38db458435c02d37cd61"),
    (f"{TARGET}/retained17-run-1.txt", "0c55506d3c76e5f1e30529f433f596756838b1b4", 1616, "5dec574cca551956665aec23390e1c4bb766f8c1a99c3bc2de4746068b5e2f9b"),
    (f"{TARGET}/retained17-run-2.txt", "0c55506d3c76e5f1e30529f433f596756838b1b4", 1616, "5dec574cca551956665aec23390e1c4bb766f8c1a99c3bc2de4746068b5e2f9b"),
    (f"{TARGET}/shared-key-mapping.v3.json", "15fc670c06c37018b07404798a3ccddfb5588fad", 3840, "34c420d007d01bc93a32c5302c21924e625a831e33f4e79b129c0a20a2785f1f"),
    (f"{TARGET}/test-results.json", "531c4e320b9b9a1907807be86b086285e7217643", 2324, "1cffa60a8999761bf72b143835a832c17da9f0eed7e382723b6683cb326c9cfb"),
    ("src/council/source_mapping.py", "2cc16490983f1be6bbc7700e0e3727e0260bfbbe", 15698, "7ef2bc732894c826e47ff0ac27ed8b44f652ca39c0569cc24f8d2b341c01f511"),
    ("tests/test_source_body_shared_key_mapping.py", "b8e9b69ee50fac59ad1067b4bb7043932475659a", 9847, "20652ace17d4373f912766ee4b7f3cba695d4b70ec0185e1b5fa5370c3cf7024"),
]


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


manifest = json.loads((Path(__file__).with_name("candidate-artifact-manifest.json")).read_text())
manifest_expected = [
    (item["path"], item["git_blob"], item["bytes"], item["sha256"])
    for item in manifest["payloads"]
]
assert len(manifest_expected) == 17
rows = []
for path, expected_blob, expected_bytes, expected_sha256 in manifest_expected:
    raw = (ROOT / path).read_bytes()
    actual = (git_blob(raw), len(raw), hashlib.sha256(raw).hexdigest())
    expected = (expected_blob, expected_bytes, expected_sha256)
    rows.append({"path": path, "expected": expected, "actual": actual, "match": actual == expected})

preimage = b"".join(
    path.encode("utf-8") + b"\0" + blob.encode("ascii") + b"\0" + str(size).encode("ascii")
    + b"\0" + sha256.encode("ascii") + b"\n"
    for path, blob, size, sha256 in sorted(manifest_expected)
)
root = hashlib.sha256(preimage).hexdigest()
summary = {
    "exact_commit": "e46a7f86bad39ebe968914556e2907361ea3ea3e",
    "exact_tree": "6552f6e15da5b36ab8ae186755c614ebbf2090f1",
    "payload_commit": "e81a72ad2564adb6dc46d8f971b418c70de6232f",
    "payload_tree": "eedaa633a0bd061f6121f5265991f350de46f50a",
    "manifest_blob": "14b137d79cea6b60b56a4eafacdb7cb80bcecb9c",
    "payload_count": len(rows),
    "payload_matches": sum(row["match"] for row in rows),
    "payload_root": root,
    "expected_payload_root": manifest["payload_identity_root_sha256"],
    "root_match": root == manifest["payload_identity_root_sha256"],
}
print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
if summary["payload_matches"] != len(rows) or not summary["root_match"]:
    raise SystemExit(1)
