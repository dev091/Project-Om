# PR #28 independent contract-conformance decision

Decision: **REJECT — controller-process identity is not bound across `fork()`**.

The authenticated GitHub connector re-confirmed open draft PR #28 at exact head `88f0617d4c6bed4fe08c279a6e823f4cc19a480c`, tree `481c2dff74f42bda8e4f5a45eff5e9aa46ba8f29`, sole parent `d162807fc41e0f03d93275cf3555411589b9134e`, one commit, six mode-`100644` changed files and zero workflow runs. All six blob/byte bindings and both prerequisite evidence manifests were verified.

The retained 19 invalid cases all rejected and the retained control accepted. Thirteen additional bounded cases covered public construction, shallow/deep copy, exact object reconstruction, same-content evidence substitution, separately issued observation substitution, registry loss, module restart and controller-process boundaries. Eleven rejected as required. Two did not: after POSIX `fork()`, the child inherited both weak registries and accepted the parent's observation receipt and authenticated package. The child has a distinct PID, so those objects were not issued by that child controller process even though verification returned success. Aggregate classification: 32 invalid cases, 30 rejected, 2 unsafe accepts; 3/3 valid controls accepted; zero false rejects.

Focused 15/15, affected 32/32, full dependency-complete 252/252, startup 3/3, safe-water 17/17 and reference 13/13 tests passed. Two 7,424-byte analytical water outputs were byte-identical at SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`. Green tests do not clear the independent conformance finding.

The result is software-quality evidence only. The external monotonic service remains undeployed and unverified; the accepted positive path used an in-process atomic test double. Four source bodies remain `UNAVAILABLE_UNVERIFIED`. No CI, deployment, scientific or physical capability, Vishnu, Mahesh, freeze or Phase 1 acceptance is claimed.

Falsification condition: bind issuance to an unambiguous issuer-process epoch/PID or clear inherited registries with an after-fork hook, then reproduce zero unsafe accepts and zero false rejects on a new exact candidate head under the same matrix and independent replay.
