#!/usr/bin/env python3
"""Match local preserved evidence bytes to connector-observed Git blob IDs."""
from hashlib import sha1
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]

REMEDIATION = {
"SHA256SUMS":"465938e26f91087fc4e47e6f73b7e36928fb1fd6",
"affected-tests-local-commit-finished-at.txt":"6fbb19ecb6fa54108736c538ad2a596831c63025",
"affected-tests-local-commit.log":"ca421f78d30c95508d1e22bd432a28f07c5e6fe9",
"con-wb-c48-001-reproduction-finished-at.txt":"c62243d2cd71f19bd2a9043a58c7b303fa202932",
"con-wb-c48-001-reproduction.log":"1dd0a9bdef4382d877157e9a5186316bcb856864",
"con-wb-c48-002-reproduction-finished-at.txt":"68ffa93a7dfd38a5f8ca43c4dd4471fb97ead076",
"con-wb-c48-002-reproduction.log":"420a952f2a032801e79691012b20e699b087e28b",
"first-failed-cli-evidence-finished-at.txt":"7296a5467853097efa80fe01aad6ab1eed56b254",
"first-failed-cli-evidence.log":"743058c9ae1528c243ba53fff46b071b1425aa30",
"first-failing-test-finished-at.txt":"d5afb16f4a8908e95f37a36be8ee5442115dd5b3",
"first-failing-test.log":"2168f08403a3a08720ef88f0ad516dc0f56232d7",
"full-tests-local-commit-finished-at.txt":"3e1d6c312da9e6d4038472652e082282de9bb564",
"full-tests-local-commit.log":"5e87f3629d2808805c30396c405f19e0178dccd4",
"preauthority-targeted-tests-pass2-finished-at.txt":"615428b6948b28c2bda572d4be9272e66ecbbf37",
"preauthority-targeted-tests-pass2.log":"942c6a87872059b4c4368c2a517d9a39ec112ee5",
"preauthority-targeted-tests.log":"933a57cb3f72f4754ce805db3817c873f7fb46a9",
"published-blobs.txt":"029bfaabf500a612975ff4d4ee734021e03a08e7",
"recovered-cli-command.log":"6d8ac6867d0189fdb9271616cfd6f70740c3057e",
"recovered-cli-finished-at.txt":"7570456192f3a46856a9c196c9e2ad5c25fa36c7",
"recovered-cli/checkpoint.json":"2ef720caf476797139ee4163c8ed60c289486fa3",
"recovered-cli/compile.json":"791e080eda4fe3b42cfa9fcc00555019ee5d78a2",
"recovered-cli/compile.log":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
"recovered-cli/development-learning-ledger.jsonl":"d273b4623fed5d0491a73b6d8ec1b68fef74a270",
"recovered-cli/improvement-tests.json":"5645e8bd1158636a4e385326f2837ff3666b33f2",
"recovered-cli/improvement-tests.log":"76e5124f931b6984748c3a065ba61669b8625e94",
"recovered-cli/numerical-example.json":"0e0fe219220115ebba076e5c2b2a87387a2f2812",
"recovered-cli/numerical-example.log":"c31a9ed6022fd6b1461efb7c1017f71bd5f33c1b",
"recovered-cli/numerical/evaluation.json":"f0a7e31476984b3c71394c3bbc6ffeb0b166a180",
"recovered-cli/numerical/ledger-entry.json":"d273b4623fed5d0491a73b6d8ec1b68fef74a270",
"recovered-cli/numerical/ledger-head.json":"c7faf303afe7440311d086ae920efb469bae7b82",
"recovered-cli/report.json":"b909ecd10b5445d56eb1e0238f68dc9cfed79064",
"remote-publication.txt":"5ae55317c76985d81f9e0b57ff9c966c1d25006c",
"source-head-before-edit.txt":"30e3805c83be71d614fa564a66af5f7a3ef36811",
"terminal-report.md":"65ca8c01153b3bf65221250c0ec48a09758916de",
}

FILTER_FAILURE = {
"conformance-pass1.json":"6fa6bd5370baf265ca1f320d2b2c4ee2682c0abe",
"conformance-pass2.json":"b667351c3f402dee1f85f532dab92cb85ad0abd3",
"_work/fresh-package/checkpoint.json":"1d6191eaf10ef4861cd54db32d9a5ec8db759c83",
"_work/fresh-package/compile.json":"710e1822241881dde46e32132396fb5fa10c54be",
"_work/fresh-package/compile.log":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
"_work/fresh-package/development-learning-ledger.jsonl":"71b15c30b9816fde198b95648c2fef7432ea7b12",
"_work/fresh-package/improvement-tests.json":"879f4227329a24536b8b269cc560b71818d0ce2d",
"_work/fresh-package/improvement-tests.log":"27d2b4cf29b2777cf1b69acb8a0209742039fc75",
"_work/fresh-package/numerical-example.json":"8b16ba34418f1fb6e33061a84e7ed906b6a764fc",
"_work/fresh-package/numerical-example.log":"945dcc70deb6e0a4db4e43943c2200b547a22a43",
"_work/fresh-package/numerical/evaluation.json":"2413094d3cb0279307a6392cff75b2912d6eb778",
"_work/fresh-package/numerical/ledger-entry.json":"71b15c30b9816fde198b95648c2fef7432ea7b12",
"_work/fresh-package/numerical/ledger-head.json":"f68668c75ab215de3f1a2ad83a3acc2a1c7dad26",
"_work/fresh-package/report.json":"150af2d0d1f0e3df6ad360dc8de3727710334a58",
"logs/affected.log":"9b4c8dbb641cfeca92a3fa65dd935797bbf6ad9b",
"logs/conformance-pass1.log":"810eabd360c50a493a8eda63706e2d28791b4a7b",
"logs/conformance-pass2.log":"084f956631fa5eca5c8f417192ec6dbf55030ea8",
"logs/fresh-cli.log":"42acc48deaacb327ffa64df0f450c398fe788762",
"logs/full.log":"dac7f203b192e4af8c1d3291424ddd2e0f8cf60e",
"partial-failure-manifest.json":"e7e91ebc84908cc8fb47c7aa95b19915873755d9",
"replay.py":"4a7514caede27e3f26851bae227caa8eb344157f",
}

def git_blob(data: bytes) -> str:
    return sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def check(base: Path, expected: dict[str, str], overrides: dict[str, Path] | None = None) -> dict:
    rows=[]
    for rel, want in expected.items():
        p=(overrides or {}).get(rel, base/rel)
        got=git_blob(p.read_bytes()) if p.is_file() else None
        rows.append({"path":rel,"expected_git_blob":want,"observed_git_blob":got,"match":got==want})
    return {"passed":sum(r["match"] for r in rows),"total":len(rows),"rows":rows}

result={
  "remediation3":check(ROOT/"cycle48/pr2_remediation3/artifacts", REMEDIATION),
  "preserved_filter_failure":check(
      ROOT/"cycle48/pr2_review3", FILTER_FAILURE,
      {"partial-failure-manifest.json": OUT/"source-records/partial-failure-manifest.json"}),
}
result["all_match"]=all(x["passed"]==x["total"] for x in result.values())
(OUT/"ops-artifact-blob-verification.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps({k:{"passed":v["passed"],"total":v["total"]} for k,v in result.items() if isinstance(v,dict)}))
raise SystemExit(0 if result["all_match"] else 1)
