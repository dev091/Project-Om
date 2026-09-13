"""Compatibility import for the former Cycle63 test-only boundary.

The implementation now lives in production code.  No caller-dictionary helper is
retained here because status strings cannot authenticate a connector response.
"""

from src.council.trusted_pr_observation import (  # noqa: F401
    AuthenticatedObservationReceipt,
    TrustedPrObservationVerifier,
)
