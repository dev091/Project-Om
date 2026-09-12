# Project Om: ChatGPT-centered workbench

This is a repository execution protocol plus a bounded Python command runner. It
is not a ChatGPT product upgrade, agent-limit override or independent-model backend.
ChatGPT remains the interaction surface; GitHub stores authorized code and records.
No Render service, paid model API or new external deployment is required/created.

## One work cycle

`Inspect current state -> select deliverable -> retrieve evidence/build -> run tests
and calculations -> preserve failures/lessons -> exact-head review -> approved merge`

The caller selects roles according to the question and records actual invocations.
If no delegation tool exists in that run, do the lead-assistant work and leave
independent review pending. The source and artifacts make progress inspectable;
role count and confident language do not establish scientific ability.

## Runnable command workbench

From an inspected repository checkout on a POSIX Python host:

```sh
python -m unittest discover -s tests -p 'test_workbench.py' -v
python -m examples.run_workbench --output /tmp/om-workbench-new --source-revision <40-char-commit>
```

The example first authenticates the current Git revision through
`research/operations/evaluation-authority.json`, then compiles source and runs the self-improvement regression tests
and the numerical example in separate command jobs. These are trusted-code tasks,
not model instances. Every batch writes per-task JSON receipts, output logs,
checkpoint.json and report.json. Source files are hashed before and after work.
`verify_batch_report` requires the report, checkpoint, every executed-task receipt
and log in the complete hashed artifact manifest, then re-authenticates current
source bytes against the exact Git authority. Every task directly executes a
declared repository Python script; inline `-c`, `-m` and unlisted scripts fail
before the evidence directory is created.
Digest matching is integrity bookkeeping, not scientific truth. Test outputs may themselves
contain information: run only audited commands and inspect before sharing artifacts.

## Bounds and failure behavior

Default: two direct jobs at a time, 32 tasks in a batch, 30 seconds per task,
120 seconds per batch, 256 KiB retained output per job. Cycles, invalid IDs,
unknown dependencies, missing source snapshots and budget violations fail before
launch. Failed prerequisites block descendants. Hanging code is killed within
normal POSIX process-group control; output overflow truncates the retained log,
marks failure and stops the job. Ordinary lingering descendants are cleaned up.
Escaped process groups, memory consumption, malicious filesystem writes and network
access require host-level isolation and are outside this trusted-code utility.

Shape-only Git revisions, caller-selected source lists and caller-populated
candidate metadata are rejected; candidate authentication requires the opaque
proof minted by the repository loader. Replay
tolerance is capped by trusted policy. There is no automatic resume that trusts a checkpoint as proof of successful work.
Reuse a stored checkpoint for investigation, then make a deliberate new run with a
new output directory. Do not relabel repeated validation as a fresh holdout sample.

## Continuity and release gates

The existing authorized Project Om Research Council automation runs bounded hourly
cycles. Keep its cadence and six-month end condition; do not add duplicate schedules.
An enabled schedule is not proof every run completed or all logical roles are alive.
Operational state remains on `om-research-operations`; feature code stays in draft
PRs until the applicable tests and exact-head independent reviews are accepted.

Next integration priorities: independent review of PRs #1/#2, harmonized Vishnu and
Mahesh contracts, and one evidence-backed Brahma end-to-end blueprint. Do not spend
successive cycles renaming the framework or manufacturing percentage ratings.

## Design references

- Python subprocess documentation: process management, stdout, process groups and
  explicit timeout cleanup. https://docs.python.org/3/library/subprocess.html
- Python concurrent.futures documentation: bounded executors and task completion.
  https://docs.python.org/3/library/concurrent.futures.html
- OpenAI ChatGPT Work product description: outcome-driven work across tools; this
  repo does not provision or replace that product.
  https://openai.com/index/chatgpt-for-your-most-ambitious-work/
