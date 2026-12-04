# RPV-009 v12 recovery-1 — typed capability-probe outcome

This bounded candidate changes only the open C88-CLEANUP-CDLL capability-probe failure path plus provenance metadata.

An ordinary exception raised while probing ctypes.CDLL/linkat is treated as evidence that the required platform capability is unavailable. The derived immutable CapabilityState therefore becomes UNSUPPORTED; require_supported emits typed E_UNSUPPORTED_PLATFORM before any publication descriptor is opened. Caller-supplied capability or authentication flags remain rejected.

The prior FAILED_PRESERVED_NO_CANDIDATE package remains nested byte-for-byte and authenticated as 81/81 files. The first recovery execution also remains preserved because its final cleanup recognizer did not yet classify the newly typed unsupported result as a successful fail-closed cleanup. A single bounded retry corrected that recognizer and passed.

Scope is local, offline and synthetic. No external authority, deployment, provisioning, credential, permission, message, paid API, physical action, operational execution or gate promotion occurred. Exact-head independent Safety is mandatory before Metrology.
