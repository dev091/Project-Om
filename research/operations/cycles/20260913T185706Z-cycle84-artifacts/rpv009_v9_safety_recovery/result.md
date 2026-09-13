# Result — RPV-009 v9 independent Safety QA

REJECT

Exact target authentication passed (10/10 prefix identities, state blob authenticated, 9/9 manifest payload hashes and byte counts). The declared 108-case matrix reproduced twice byte-identically at 108/108 PASS, with receipt SHA-256 9ebc5b20bfac4896bc27bc995ae78dd5fc57ea236c46efb526ead8e052c980e3.

Fresh review was 129/135 PASS, with six failures and zero false rejects. The decisive unexpected acceptance is temporary-object substitution: safe_write published attacker-substituted bytes after its owned temporary pathname was replaced. Rejection cleanup also deleted a substituted object. Additional failures were an accepted outside-root hardlink alias, a FIFO that blocked before type rejection, three constant-return retained rows, and a synthetic Safety-pass relation contradictory to the retained authenticated Cycle82 Safety rejection.

The five previously unsafe Cycle82 paths are prevented in the candidate regression set, and distinct valid controls pass. These successes do not override the new unexpected acceptance.

Operational executions / external calls / deployments / provisioning / gate promotions: 0 / 0 / 0 / 0 / 0. All Project gates remain unchanged.
