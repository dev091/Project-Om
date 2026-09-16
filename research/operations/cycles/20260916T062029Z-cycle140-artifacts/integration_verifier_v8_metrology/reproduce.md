# Reproduce cycle140 PR70 metrology review

Use immutable PR70 head `b444b09de754964258ed648af2b00657c398377c`, its payload parent `f40a8ad929fcd36503e1f9caadad6e040b5a37a5`, PR69 head `3b29017f475cc5531263e025146d1ddb6a457c31`, and operations commit `d025cbb3446ba040730a8aa26c537d7ecf0ba78b`. Build clean ordinary Git stores with no replace refs, shallow file, grafts, alternates, common-dir redirection, worktree config, or traversal-changing local config.

Run the command sequence in `commands.log` twice: environment A is `PYTHONHASHSEED=0 TZ=UTC LC_ALL=C.UTF-8`; environment B is `PYTHONHASHSEED=8675309 TZ=Pacific/Kiritimati LC_ALL=C`. The suite arithmetic per run is `15+12+12+12+47+40+3+358=499`; total is 998. Direct verification must return `{'payloads': 24, 'operations_git_commands': 3, 'candidate_git_commands': 32}` in both environments.

Run `reviewer_matrix.py` once in each environment. Each run must produce 13 typed rejects and 3 safe exact accepts. The two-run total is 32 executions: 26 typed rejects, 6 safe exact accepts, and zero unsafe accepts or untyped errors. The fresh contradiction set additionally checks framing, payload order, payload set, authority source, topology head, and hostile process environment isolation.
