# Contract-v17 root-helper container policy

`root_preimage()` and `root_sha256()` accept only a non-empty exact built-in
`list` whose entries are exact built-in `dict` instances. The complete nested
container boundary is checked before `dict()`, `set()`, schema inspection, or
any other conversion can dispatch caller-controlled methods.

This closes the Cycle 152 defect in contract-v16, where a custom mapping or an
iterable of key/value pairs was converted into a valid dictionary before the
existing entry validator could reject it. Contract-v17 preserves the canonical
real-LF JSON framing and roots for valid payload and changed-path entries.

The rule is deliberately narrow: it hardens repository artifact-root helpers;
it is not a general untrusted-code sandbox or an authority/promotion decision.
