# Cycle136 verifier-v5 reproduction

Use an inspected supported host with Python 3.12, the exact frozen repository object graph and /usr/bin/git identity recorded in source-provenance.json.

1. Check out the payload commit exactly; do not substitute caller-provided file mappings.
2. Run test_manifest_verifier_v5.py and postfix_challenges_v5.py in both declared environments.
3. Run the retained verifier, integration, root-contract, workbench, startup and full-repository commands in commands.log.
4. After the manifest-last commit is published, run verify_manifest against the exact checked-out head. It must derive the payload commit/tree, rejected parent lineage, exact payload set, Git blobs and manifest-last bytes from Git.

Any unsafe accept, untyped exception, nonzero suite exit, blob/root mismatch, unexpected changed path, head-parent mismatch or drift falsifies this candidate.
