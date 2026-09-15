# Cycle131 v18 retained failures

Frozen base: PR 59 head `c1fc80ef9f5a1882238cdf6245796ad5f81493a9`, tree
`a012cb5deff6299c0f9db5bce3b1d931066f6ce5`, manifest blob
`64c2c4411caf4b12128e583cd711a4ac0be759b6`.

The exact Cycle130 safety probe was reproduced before remediation: 470 cases,
462 matched, five untyped errors, five rows hashing before the required raw-type
rejection, and one hostile callback row. The eight mismatched rows were the
top-level source receipt supplied as `None`, integer, a same-length `str`, a
same-length `list`, `bytearray`, `memoryview`, a `bytes` subclass, and an object
with hostile `__len__`; `None`, integer, same-length string, same-length list,
and trap were the five untyped outcomes.
The retained full receipt is `initial-safety-v17.json` and its summary is
`initial-safety-v17.log`.

The exact command `python3 -m unittest discover -s tests -q` was then run in two
distinct environments against repository tests tree
`6900dbc40b2a45bd7322dde138179c5b6730821c`, which is the `tests` entry of tree
`6cb7a9efed0f63046c3c2c54588d635ea498d204` at commit
`921081973d39c380ccfdd92c2edb98348bd89d89`. Both runs executed 143 tests. The
v17 receipts declared 126; the omitted authority-changing file was
`tests/test_count_provenance_v16.py`.

The authoritative Cycle130 safety result blob
`101fc71390033f354d684e997e23c1d78696d82c` and metrology result blob
`7c793ea26e5f76db3f5d02f11a168cfd4d7bfa27` remain `REJECT`. This remediation
does not rewrite either finding.
