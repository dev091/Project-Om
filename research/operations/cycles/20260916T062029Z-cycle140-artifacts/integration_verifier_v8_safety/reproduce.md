# Reproduce the published benign checks

Use the frozen PR70 head `b444b09de754964258ed648af2b00657c398377c`, its retained exact PR69 and operations Git fixtures, and the environment recorded in each acceptance log.

Run the supplied verifier-v8, retained verifier-v7, retained verifier-v6.1, integration, evidence-root, workbench, startup, full repository, compileall, and direct verifier checks using the commands in `commands.log`. Run once with `PYTHONHASHSEED=0 TZ=UTC LC_ALL=C.UTF-8` and once with `PYTHONHASHSEED=8675309 TZ=Pacific/Kiritimati LC_ALL=C`.

The expected per-run suite counts are 15, 12, 12, 12, 47, 40, 3, and 358: 499 test executions. The expected direct verifier-v8 result is `24 payloads / 3 operations Git commands / 32 candidate Git commands`.

The conformance publication is intentionally aggregate-only. It is sufficient to audit the disposition and counts without distributing construction details.
