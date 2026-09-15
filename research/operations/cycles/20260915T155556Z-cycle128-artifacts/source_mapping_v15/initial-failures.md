# Preserved development and reconstruction failures

- The exact PR #56 baseline deliberately exited 1: 158/192 matched, with 28 accepted Unicode Cf paths and six PurePosixPath callbacks. This is the reproduced rejected state, not a v15 regression.
- An early v15 retained replay raised AttributeError because the compatibility audit set _BIDI_CONTROLS had been omitted. The next revision restored that read-only audit surface.
- Two subsequent runs matched 178/192 and 190/192 because typed legacy error classifications changed. The implementation was revised to preserve bidi, colon and control classifications while still rejecting all Cf and running all invalid checks before NFC/pathlib.
- A reconstructed local exact-checkout fixture initially appended one newline to identity-bound JSON, then lacked historical frozen replay inputs. Exact repository blobs/directories were rematerialized and hash-checked; unchanged failing commands were not looped.
- The first reconstructed repository gate exposed an over-specific new test assertion for typed raw-form errors. The test was corrected to assert the contractually relevant typed rejection plus zero normalization/pathlib callbacks. Final exact candidate gates passed twice.

All failures remain negative execution evidence. No failure was relabeled as acceptance.
