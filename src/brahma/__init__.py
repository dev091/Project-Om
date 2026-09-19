"""Brahma package with fail-closed compatibility guards."""

from . import schemas as _schemas
from .legacy_guards import install as _install_legacy_guards

_install_legacy_guards(_schemas)

del _install_legacy_guards
