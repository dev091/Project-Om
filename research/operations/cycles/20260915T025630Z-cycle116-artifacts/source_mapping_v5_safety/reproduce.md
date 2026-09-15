# Reproduce Cycle 116 mapping v5 Safety review

Use exact target head `5be0fe515b4ef2a7be862602d7d3b5ff4685a28e`. Authenticate manifest blob `d63326dbbdd7166a554cadab5373e8bbe321b90c`, verify its 29 payload blob IDs against payload commit `656c606e70efe6a9a97494bbaa97e4a5d1a87507`, then verify payload bytes/SHA-256 locally. Rebuild the preimage by lexicographically sorting the complete `path NUL git_blob NUL bytes NUL sha256 LF` lines; SHA-256 must be `d876999899c5ec82207439c315e3ebec885f4b4a234a93bf0131b36012b3d83c`.

Replay the supplied focused, retained, frozen, prehash and repository suites exactly as listed in `supplied-replay.json`. Run `fresh_safety.py` twice, compare its receipts byte-for-byte, and require zero mismatches, unsafe accepts, untyped errors, wrong-type hash calls and FD delta. The observed result is a repeatable rejection, not authorization to promote any institutional gate.
