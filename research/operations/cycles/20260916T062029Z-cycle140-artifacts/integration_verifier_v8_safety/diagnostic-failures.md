# Preserved diagnostic failures

1. An initial local object-inventory command included a generated cache directory. The command failed without changing the candidate and was corrected by restricting the inventory to regular payload files.
2. An initial sparse-tree reconstruction omitted Git's missing-object allowance and failed on an unrelated absent subtree. Retrying with sparse-tree semantics reproduced both frozen PR70 trees exactly.
3. Initial commit reconstruction trials used normalized timestamp/newline forms and did not match the frozen commit IDs. Reconstructing the exact unsigned commit bytes reproduced both frozen commit IDs.
4. The first acceptance invocation selected retained tests from the wrong module location and lacked the retained v6.1 checkout variables. Those failures remain in the diagnostic logs; corrected invocations passed twice.
5. The first conformance summary expected a more specific typed code for one benignly malformed extension form. The implementation returned an earlier typed identity rejection. The expectation was corrected, and both final 78-case runs passed with no unsafe acceptance.

No failed or interrupted run was relabeled as a candidate pass.
