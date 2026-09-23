# Current-main CI inspection

- Repository: `dev091/Project-Om`
- Source: `4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f`
- Source tree: `bd037f045aeb15a4f8eac90a6b9b1aeb5581000d`
- Push workflow run: `35846430628`
- Job: `107133606867`, `core-tests`, `success`
- Jobs/artifacts: `1/0`
- Checkout observed exact main commit `4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f`.
- Test log: `Ran 59 tests`, `OK`; an in-suite smoke invocation printed `5/5 checks passed`.

This green run is not a locked operational receipt. The workflow uses mutable
`actions/checkout@v4` and `actions/setup-python@v5`; the runner resolved them to
`11d5960a326750d5838078e36cf38b85af677262` and
`a26af69be951a213d495a4c3e4e4022e16d87065`, while the committed environment
lock names `11bd71901bbe5b1630ceea73d27597364c9af683` and
`42375524e23c412d93fb67b49958b491fce71c38`. Checkout used
`persist-credentials: true`. Dependencies were installed with
`python -m pip install -r requirements.txt`, not the hash-locked requirements
file with `--require-hashes`. No execution receipt, command log, source closure,
or result artifact was uploaded.

Therefore the run establishes an ordinary software test example on the exact
main commit. It does not authenticate provider capability/locality, receipt
integrity, process ownership, or bounded lifecycle behavior.
