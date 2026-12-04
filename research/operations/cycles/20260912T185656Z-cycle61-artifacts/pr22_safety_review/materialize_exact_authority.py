#!/usr/bin/env python3
"""Materialize the remotely authenticated PR22 operations authority Git identity.

Private Git transport is unavailable in this runtime.  The exact commit, tree,
parent, ref, path and blob values below were independently read through the
authorized GitHub connector.  Only the trees on the selected authority path are
materialized; unrelated entries remain promised by object ID and are never read.
"""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
REPO = HERE / "exact-authority"
SOURCE_AUTHORITY = HERE.parent / "pr18_remediation" / "proposed-authority.json"

ANCHOR = "1522450e30dde7a07b91fbb2e34d9bc9e1212ee4"
AUTHORITY = "8610c735f62efb7b91f10813ab8f2cfbf6ee5221"
AUTHORITY_TREE = "fb515ba05dedef51b26deee5938f11b418e41d89"
AUTHORITY_BLOB = "eb75af0815bbbe49fcc9ab47e8ce514e0d3fe259"
AUTHORITY_PATH = (
    "research/operations/authorities/"
    "20260912T185656Z-pr22-b01-b04-remediation.json"
)


def git(*args: str, input_bytes: bytes | None = None) -> str:
    result = subprocess.run(
        ("/usr/bin/git", "-C", str(REPO), *args),
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        timeout=10,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace").strip())
    return result.stdout.decode().strip()


def mktree(expected: str, entries: tuple[tuple[str, str, str, str], ...]) -> None:
    body = "".join(
        f"{mode} {kind} {sha}\t{name}\n" for mode, kind, sha, name in entries
    ).encode()
    actual = git("mktree", "--missing", input_bytes=body)
    if actual != expected:
        raise RuntimeError(f"tree reconstruction mismatch: {actual} != {expected}")


def main() -> None:
    if REPO.exists():
        raise SystemExit(f"refusing to replace existing {REPO}")
    REPO.mkdir()
    git("init", "-q")

    # The anchor raw commit bytes are already retained in the frozen PR22 test
    # fixture and were cross-checked against the remote Git commit endpoint.
    anchor_raw = (
        "tree 26d9f74faf5326df6e288a374d0a927a9662d6c7\n"
        "parent 98b2ce3ef9210ecc11bddcfd3f474df145c00d87\n"
        "author Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> "
        "1789240430 -0400\n"
        "committer Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> "
        "1789240430 -0400\n\n"
        "ops: reject PR 18 Safety and start remediation"
    ).encode()
    actual_anchor = git("hash-object", "-t", "commit", "-w", "--stdin", input_bytes=anchor_raw)
    if actual_anchor != ANCHOR:
        raise RuntimeError(f"anchor reconstruction mismatch: {actual_anchor}")

    authority_bytes = SOURCE_AUTHORITY.read_bytes()
    destination = REPO / AUTHORITY_PATH
    destination.parent.mkdir(parents=True)
    destination.write_bytes(authority_bytes)
    actual_blob = git("hash-object", "-w", str(destination))
    if actual_blob != AUTHORITY_BLOB:
        raise RuntimeError(f"authority blob mismatch: {actual_blob}")

    mktree(
        "9dfa014f45daf92843254b0137a658d2f1e8269b",
        (
            ("100644", "blob", "d0118a52cdf4026f36c6065928f7874b4b95337c", "20260912T135551Z-pr10-water-target.json"),
            ("100644", "blob", "d26aaf9cd970dd08ea6437173657e6e03a217458", "20260912T155925Z-pr12-b01-b05-remediation.json"),
            ("100644", "blob", "e33ea6bfe9cf83c6d8bcb127a4ee6b11ba02e7b9", "20260912T155925Z-pr14-water-target.json"),
            ("100644", "blob", "60591a21cd6615051a7bae5dde12ebaf225d1f01", "20260912T163112Z-pr16-water-target.json"),
            ("100644", "blob", "1cc337bc541af7c65d7560699522a96c034deb81", "20260912T180017Z-pr18-brahma-water-target.json"),
            ("100644", "blob", AUTHORITY_BLOB, "20260912T185656Z-pr22-b01-b04-remediation.json"),
        ),
    )
    mktree(
        "3fe6bbfc4c12b5f7d3374519a437f3f172dc5567",
        (
            ("100644", "blob", "f8ba29947361f087cc5e63eb625c1c6b97ceaa3a", "README.md"),
            ("100644", "blob", "0074ad2a973f12b24c99774ffae6357e2639d9d2", "activation.json"),
            ("040000", "tree", "9dfa014f45daf92843254b0137a658d2f1e8269b", "authorities"),
            ("100644", "blob", "3af181d29a6c343185b0eae76789862a15a4ae51", "automation-prompt.md"),
            ("040000", "tree", "4ca94dde8f175ef57462a6c8e9cbf584b5ccc4c1", "cycles"),
            ("100644", "blob", "39a88c2fdf5263c01fdd0b9492f9965270537d03", "execution-state.json"),
            ("040000", "tree", "09080d3171618a8417a3999509264bcd26b454fc", "results"),
            ("040000", "tree", "dcbf3e557043f587465a875f39889dc2b4ac9eea", "runs"),
            ("100644", "blob", "a414cf1bc69d0db8077b6435346165d512dc6c43", "session-execution.json"),
            ("100644", "blob", "c5355c058b50aeb3696fd3ad6d59214516341025", "team-backlog.json"),
        ),
    )
    mktree(
        "05a7da4e232d62be83ae3c88cf908becff5ee639",
        (
            ("100644", "blob", "933d9fad601f7c6aa9a84c0a92733e7bf37f51b8", "PRACTICAL-99-GATES.md"),
            ("100644", "blob", "576d9e56873540d2a83222b391f2c301aa203d7c", "QUALITY-BENCHMARKS.md"),
            ("100644", "blob", "1d8e8782e6a7fa6e4f71e163330ac22ccc052a84", "README.md"),
            ("100644", "blob", "3707ff46bf505970d6f1318bb6a15040d3d13cc9", "RESEARCH-99-PROTOCOL.md"),
            ("100644", "blob", "7e167ace4db01204fe509c30a4baa36e38fe3f67", "SIX-MONTH-EXECUTION-PLAN.md"),
            ("040000", "tree", "b9b3d35f5081bd4bb821e5dbe3d20839f4685fdd", "cycles"),
            ("040000", "tree", "3fe6bbfc4c12b5f7d3374519a437f3f172dc5567", "operations"),
        ),
    )
    mktree(
        AUTHORITY_TREE,
        (
            ("040000", "tree", "77a2019b0210b26c2eb4aee233baca2e9785d079", ".github"),
            ("100644", "blob", "b91a2e97a810c1d27e7a762824b13ff573535266", "README.md"),
            ("040000", "tree", "b2b44ae9252b506381828f600253df5129944032", "agents"),
            ("040000", "tree", "f36042e34003b040799179c33b8fbb0cdb98d286", "benchmarks"),
            ("040000", "tree", "974729dbe6b56ebcec0f06d5b6df4d699ea1e786", "docs"),
            ("100644", "blob", "e86080144b53bafe68e225dcfdc500b960fca6d5", "render.yaml"),
            ("100644", "blob", "7656d7b21d8eec8fe452fede6681ae02b668815a", "requirements.txt"),
            ("040000", "tree", "05a7da4e232d62be83ae3c88cf908becff5ee639", "research"),
            ("040000", "tree", "255bf6f37da3aa47fded1e54b678899c55bf6ad7", "skills"),
            ("040000", "tree", "0c258c92b960d58637590ce468272eab26c3f23f", "src"),
            ("040000", "tree", "92200191f4cc677e361f5e516a102f5ebbc07498", "tests"),
            ("040000", "tree", "d3223adc9dff478939b7ba1d11b8d49020f8076c", "validation"),
        ),
    )

    authority_raw = (
        f"tree {AUTHORITY_TREE}\n"
        f"parent {ANCHOR}\n"
        "author Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> "
        "1789242792 -0400\n"
        "committer Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> "
        "1789242792 -0400\n\n"
        "ops(cycle61): authorize PR22 and start Safety review"
    ).encode()
    actual_authority = git(
        "hash-object", "-t", "commit", "-w", "--stdin", input_bytes=authority_raw
    )
    if actual_authority != AUTHORITY:
        raise RuntimeError(f"authority commit reconstruction mismatch: {actual_authority}")
    git("update-ref", "refs/heads/om-research-operations", AUTHORITY)
    git("symbolic-ref", "HEAD", "refs/heads/om-research-operations")
    git("remote", "add", "origin", "https://github.com/dev091/Project-Om.git")

    print(f"authority={git('rev-parse', 'HEAD')}")
    print(f"tree={git('rev-parse', 'HEAD^{tree}')}")
    print(f"parent={git('rev-parse', 'HEAD^')}")
    print(f"ref={git('symbolic-ref', 'HEAD')}")
    print(f"path_blob={git('rev-parse', f'HEAD:{AUTHORITY_PATH}')}")


if __name__ == "__main__":
    main()
