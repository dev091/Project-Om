# Matrix harness correction

The first completed matrix incorrectly counted the expected rejection of the caller-mutation negative control as a false reject. The case itself passed and the substantive five unsafe provenance acceptances were unchanged. The harness now distinguishes positive controls (expected `ACCEPT`) from the fail-closed mutation control (expected `REJECT`) before the final retained matrix is generated.
