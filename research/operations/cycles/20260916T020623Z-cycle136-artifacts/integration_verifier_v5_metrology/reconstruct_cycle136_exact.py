from __future__ import annotations

import json
import pathlib
import subprocess


ROOT = pathlib.Path("cycle136_pr65_metrology_exact")
PAYLOAD_DIR = pathlib.Path("cycle136_v5")


def git(*args: str, data: bytes | None = None) -> str:
    proc = subprocess.run(
        ["/usr/bin/git", "-C", str(ROOT), *args],
        input=data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return proc.stdout.decode().strip()


def make_tree(entries: list[tuple[str, str, str, str]], expected: str) -> None:
    lines = "".join(f"{mode} {kind} {sha}\t{name}\n" for mode, kind, sha, name in entries)
    observed = git("mktree", "--missing", data=lines.encode())
    assert observed == expected, (expected, observed)


ROOT.mkdir(exist_ok=False)
subprocess.run(["/usr/bin/git", "init", "-q", str(ROOT)], check=True)

manifest = json.loads((PAYLOAD_DIR / "artifact-manifest.json").read_bytes())
leaf_entries: list[tuple[str, str, str, str]] = []
for item in manifest["payloads"]:
    name = pathlib.PurePosixPath(item["path"]).name
    observed = git("hash-object", "-w", str((PAYLOAD_DIR / name).resolve()))
    assert observed == item["git_blob_sha1"], (name, observed, item["git_blob_sha1"])
    leaf_entries.append(("100644", "blob", observed, name))
make_tree(leaf_entries, "0d34ed2e1e694009e08c668f92ef3c0a68129521")

manifest_blob = git("hash-object", "-w", str((PAYLOAD_DIR / "artifact-manifest.json").resolve()))
assert manifest_blob == "7c5e971158a8c4c09556b5eae0275094e395bcd7"
make_tree(
    leaf_entries + [("100644", "blob", manifest_blob, "artifact-manifest.json")],
    "4400c08402ceb5d000afd74ed3fbb609da31734c",
)

make_tree(
    [("040000", "tree", "0d34ed2e1e694009e08c668f92ef3c0a68129521", "integration_verifier_v5")],
    "8d240670db7ef7508ac9ddea6f317b5c023d27e8",
)
make_tree(
    [("040000", "tree", "4400c08402ceb5d000afd74ed3fbb609da31734c", "integration_verifier_v5")],
    "e3f7e4ba414f0db37fdeb29a22220d51d14febef",
)

cycles_common = [
    ("040000", "tree", "04ef88d11534f4678073fb0c70c13439745d760d", "20260914T024049Z-cycle93-artifacts"),
    ("040000", "tree", "18566034f0543a27241aa571e5fc653a7336c053", "20260914T215606Z-cycle111-artifacts"),
    ("040000", "tree", "ad5797413de600416f9fda061d530f3e930aaf39", "20260915T045542Z-cycle118-artifacts"),
    ("040000", "tree", "c98211701a2f8d0fde2a45e51aa304d530f2952e", "20260915T090428Z-cycle121-artifacts"),
    ("040000", "tree", "84fe1f2f81e4a6eb3ee5fa8220a06cbdb1d22710", "20260915T103425Z-cycle123-artifacts"),
    ("040000", "tree", "7c1133adcc5e93f6af3ed1b5f16849945a436360", "20260915T110924Z-cycle124-artifacts"),
    ("040000", "tree", "712cf87238b8cf628b2d63e5d76c6163fb38e504", "20260915T130328Z-cycle125-artifacts"),
    ("040000", "tree", "ab05c101f15f37bf3a572c5cc6c4783a315763b9", "20260915T133531Z-cycle126-artifacts"),
    ("040000", "tree", "2a46618711d28b67044e95af8600f46c3d1e35de", "20260915T141011Z-cycle127-artifacts"),
    ("040000", "tree", "10e0249588a243406f2624b28485bd00d6749e89", "20260915T155556Z-cycle128-artifacts"),
    ("040000", "tree", "d0ea12d4c4b8a17a2e2ef6fb53be9fde4962d6c9", "20260915T165833Z-cycle129-artifacts"),
    ("040000", "tree", "3c26926443c56d3ac9d51c85012bc70a893b9c1a", "20260915T185823Z-cycle130-artifacts"),
    ("040000", "tree", "3f0cac89e480dbe5decaec728d4be3afb54b0926", "20260915T200940Z-cycle131-artifacts"),
    ("040000", "tree", "fbc66eb1c6978ffae06023eb1057478d00d17efb", "20260915T220753Z-cycle132-artifacts"),
    ("040000", "tree", "de0aa6b4f5228cb0e01d3d70c89e6061dfd3da83", "20260915T230018Z-cycle133-artifacts"),
    ("040000", "tree", "4afb944564883371bbcff808724b9aff0ee253bb", "20260916T000446Z-cycle134-artifacts"),
    ("040000", "tree", "4592038e46960d3baf6f36319a49f298187242b2", "20260916T010605Z-cycle135-artifacts"),
]
make_tree(cycles_common + [("040000", "tree", "8d240670db7ef7508ac9ddea6f317b5c023d27e8", "20260916T020623Z-cycle136-artifacts")], "115bfccc9b968f21608cd6a402cefd74c3575334")
make_tree(cycles_common + [("040000", "tree", "e3f7e4ba414f0db37fdeb29a22220d51d14febef", "20260916T020623Z-cycle136-artifacts")], "593272ce05ecd4c8bc5f22d54130fdb9832b640e")

operations_common = [
    ("100644", "blob", "f8ba29947361f087cc5e63eb625c1c6b97ceaa3a", "README.md"),
    ("100644", "blob", "805d89eaadeab7d6ee92cd5c5e93e2353214ab40", "WORKBENCH.md"),
    ("100644", "blob", "3af181d29a6c343185b0eae76789862a15a4ae51", "automation-prompt.md"),
    ("100644", "blob", "dc24300d99c75253bcaac4f3e11ad96799fe7a57", "evaluation-authority.json"),
    ("100644", "blob", "9f3ca5d71d095f97ddc4500a6ca31fd71e6b0f1c", "execution-state.json"),
    ("100644", "blob", "9b30b6e644c7dcfd5c9557c8f320dbf8feeafc77", "self-improvement-policy.json"),
    ("100644", "blob", "a414cf1bc69d0db8077b6435346165d512dc6c43", "session-execution.json"),
    ("100644", "blob", "c5355c058b50aeb3696fd3ad6d59214516341025", "team-backlog.json"),
]
make_tree(operations_common[:3] + [("040000", "tree", "115bfccc9b968f21608cd6a402cefd74c3575334", "cycles")] + operations_common[3:], "192fb0c8bf7a1a8231c3cace2b9f1a780d1d245e")
make_tree(operations_common[:3] + [("040000", "tree", "593272ce05ecd4c8bc5f22d54130fdb9832b640e", "cycles")] + operations_common[3:], "9162c5287c7672879148596f288dcd86197c44d0")

research_common = [
    ("100644", "blob", "933d9fad601f7c6aa9a84c0a92733e7bf37f51b8", "PRACTICAL-99-GATES.md"),
    ("100644", "blob", "576d9e56873540d2a83222b391f2c301aa203d7c", "QUALITY-BENCHMARKS.md"),
    ("100644", "blob", "1d8e8782e6a7fa6e4f71e163330ac22ccc052a84", "README.md"),
    ("100644", "blob", "3707ff46bf505970d6f1318bb6a15040d3d13cc9", "RESEARCH-99-PROTOCOL.md"),
    ("100644", "blob", "7e167ace4db01204fe509c30a4baa36e38fe3f67", "SIX-MONTH-EXECUTION-PLAN.md"),
    ("040000", "tree", "f5b31e0228d4fe0bc082489bc3bb1efc960934a8", "cycles"),
]
make_tree(research_common + [("040000", "tree", "192fb0c8bf7a1a8231c3cace2b9f1a780d1d245e", "operations")], "393967a4a0d90957a954bab38c4a11f111accf38")
make_tree(research_common + [("040000", "tree", "9162c5287c7672879148596f288dcd86197c44d0", "operations")], "116333540bc64f3ccd833cbaa5f460c22a84ffb9")

root_common = [
    ("040000", "tree", "77a2019b0210b26c2eb4aee233baca2e9785d079", ".github"),
    ("100644", "blob", "e58f6677f778f58f0df16ad537729c3da39879e1", "AGENTS.md"),
    ("100644", "blob", "b91a2e97a810c1d27e7a762824b13ff573535266", "README.md"),
    ("040000", "tree", "b2b44ae9252b506381828f600253df5129944032", "agents"),
    ("040000", "tree", "742e2c367e13cde0c08f88f853c37a140d0da4b7", "benchmarks"),
    ("040000", "tree", "16b486276d834e6cd5b7cb51bd0e9c620c164d53", "docs"),
    ("040000", "tree", "889021488c38287a1414b384e5abe6b94f7ba23b", "examples"),
    ("100644", "blob", "e86080144b53bafe68e225dcfdc500b960fca6d5", "render.yaml"),
    ("100644", "blob", "7656d7b21d8eec8fe452fede6681ae02b668815a", "requirements.txt"),
]
root_tail = [
    ("040000", "tree", "e0f006557039c51cd416c94f08226f950a797ed6", "skills"),
    ("040000", "tree", "bb3fecb219fa849c3e072af9be741249351d751f", "src"),
    ("040000", "tree", "94a1c884df5bd1753d79825379387412f8741771", "tests"),
    ("040000", "tree", "9bc3e579844a41418c8ecc8cddd331b3c1228f07", "validation"),
]
make_tree(root_common + [("040000", "tree", "c51544fc7336f6eb8864045704232cd8c8e7b391", "research")] + root_tail, "65e8c40466cd7baa83c9329de8c10932d6836adc")
make_tree(root_common + [("040000", "tree", "393967a4a0d90957a954bab38c4a11f111accf38", "research")] + root_tail, "7f93a9d1e703946b0c3cbcdf2920d166417c7b2e")
make_tree(root_common + [("040000", "tree", "116333540bc64f3ccd833cbaa5f460c22a84ffb9", "research")] + root_tail, "1470e922ecf01de64a464a37d6e77347f6a1c12e")

commits = [
    ("65e8c40466cd7baa83c9329de8c10932d6836adc", "25ab185a367f7fd09ff5b959071239bf71f16f45", 1789521108, "cycle135: publish verifier v4 manifest last", "15fbaf8551b5fadcff86d41186d788e69e26066a"),
    ("7f93a9d1e703946b0c3cbcdf2920d166417c7b2e", "15fbaf8551b5fadcff86d41186d788e69e26066a", 1789525226, "cycle136: add repository-backed manifest verifier v5 payload", "a97343becc95fa3b5c73a080a4b4983e7534e3a6"),
    ("1470e922ecf01de64a464a37d6e77347f6a1c12e", "a97343becc95fa3b5c73a080a4b4983e7534e3a6", 1789525338, "cycle136: publish repository manifest verifier v5 manifest last", "4aacfd838e55e3be82df277435a31491b8d54524"),
]
for tree, parent, timestamp, message, expected in commits:
    raw = (
        f"tree {tree}\nparent {parent}\n"
        f"author Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> {timestamp} -0400\n"
        f"committer Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> {timestamp} -0400\n\n"
        f"{message}"
    ).encode()
    observed = git("hash-object", "-t", "commit", "-w", "--stdin", data=raw)
    assert observed == expected, (expected, observed)

git("update-ref", "refs/heads/exact", "4aacfd838e55e3be82df277435a31491b8d54524")
git("symbolic-ref", "HEAD", "refs/heads/exact")
print("PASS", git("rev-parse", "HEAD"), git("rev-parse", "HEAD^{tree}"))
