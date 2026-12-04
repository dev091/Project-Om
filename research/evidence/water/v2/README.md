# Safe-water source package v2

This package binds four source responses retrieved on 2026-09-12 to exact
repository paths, byte counts, SHA-256 digests, Git blob identities, media types,
canonical locators, retrieval times, and immutable source-body revision
`d6658da16b3c8dd38a15fbb4591fc5464f40170c`.

The four corresponding 2026-09-10 historical retrieval bodies were never retained.
They remain separate `EXPLICITLY_UNAVAILABLE` records and cannot authenticate or
support a claim. A later retrieval does not retroactively authenticate those bytes.

The Rossini (1931) primary calorimetry supports only the exothermic sign, liquid
phase, and approximate 285.9 kJ/mol historical scale. Its pressure/unit context is
not identical to the modern evaluated NIST value. No process, yield, energy budget,
solver, arbitrary-matter, physical-execution, or capability claim is made.

From the repository root, validate with:

```text
python research/evidence/water/v2/validate_package.py
python -m unittest tests.test_water_source_package -v
```
