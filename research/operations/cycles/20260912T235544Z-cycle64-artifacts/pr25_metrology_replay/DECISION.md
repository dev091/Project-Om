# PR #25 independent Metrology decision

**PASS — bounded exact-head reproducibility only.**

I independently re-authenticated draft PR #25 before and after execution through
the authenticated GitHub connector. It remained open, draft, unmerged, and at
head `fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24`; the local commit has tree
`f7538e28c75c83c851d039a1624db0d54f72863c`, sole parent
`8f2c330c8562014c105982ab501bd9bac5f38e20`, one commit, and exactly seven
changed paths. All seven modes, Git blobs, working bytes, and byte lengths match
the frozen bindings. Authenticated blob retrieval returned all seven objects.

The operations commit `3473b17d4088fa3b31cf0c275561f429c0d19448`
exposed the archived implementation evidence. Its four retrieved top-level Git
blob identities match the local archive, and all 38 manifest entries verify by
byte length and SHA-256. The declared dependency is
`cryptography>=46.0,<47.0`; version 46.0.0 executed. The pinned 32-byte public key
matches the archived public PEM. No private-key filename or PEM body was found.

Two separate clean checkouts and fresh processes reproduced identical semantic
classifications:

- authenticated archived control: 1/1 accepted in each run;
- verifier restart on the same state: 1/1 replay rejected in each run;
- pre-existing revocation record: 1/1 rejected in each run;
- eight-process atomic race: exactly 1 accepted and 7 replay-rejected in each run;
- Cycle 63 authority matrix: 36/36 invalid cases rejected, 0 unsafe accepts in each run;
- focused 3/3, affected 20/20, full 240/240, startup 3/3, and water 17/17 PASS in each run;
- both 7,424-byte water outputs are byte-identical with SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

The first full-suite attempt in each directory is retained as failed evidence:
the bare interpreter ran 238 tests but could not import `fastapi`. The single
diagnosed retry loaded `requirements.txt` through `uv` and passed 240/240. Those
initial failures are not relabeled.

Four source bodies remain explicitly `UNAVAILABLE_UNVERIFIED`. This review does
not infer CI status and does not certify scientific or physical capability,
Vishnu, Mahesh, freeze, or Phase 1. It evaluates only reproducibility of this
exact frozen software candidate and its authenticated-observation boundary.

Runtime: `20260912T235544Z-pr25-metrology-replay`  
Role: `metrology_verification::reproducibility_reviewer`
