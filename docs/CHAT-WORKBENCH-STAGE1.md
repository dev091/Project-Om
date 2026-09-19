# Chat Workbench: stage 1 execution foundation

Status: bounded parallel executor implemented; live model execution and global ChatGPT integration NOT activated.

## Scope and evidence

This adds `src/council/parallel_executor.py` without replacing the existing executor,
API, orchestrator, deployment configuration, approval gates or production branch.
It runs one explicitly independent work wave. Default limits are two concurrent
worker threads and eight tasks per call; configuration ceilings are eight workers
and 32 tasks. Limits are per executor instance, not account-wide or dollar budgets.
Backend factories must be side-effect-free; each task gets a distinct backend
object. The backend is responsible for fresh model context and network timeouts.
Separate adapter objects/threads are NOT a security sandbox or proof of reasoning
independence. Active threads cannot be force-cancelled; the call joins them.

All task inputs are validated before execution. Duplicate agent IDs and reused
backend instances are rejected. Result identities, content and annotation types
are checked. Failures return failure receipts rather than a completed batch.
Exception messages are omitted to avoid leaking secrets. Result text in an audit
still may contain sensitive information: use only an authorized storage destination.
No automatic retries, nested delegation, persistent workers or external tools are
added. Concurrent waves on the same executor instance are rejected. Dependent
stages must be run explicitly after inspecting the prior wave's results.

Local validation command (run from repository root):

```sh
python -m unittest discover -s tests -p 'test_parallel_executor.py' -v
```

16 new offline tests pass. A two-party barrier proves overlap in two worker
threads. Other tests cover limits, separate adapters, duplicate rejection, result
identity, failures, receipt provenance and concurrent-wave rejection. Tests use
test doubles, not OpenAI model requests. The local dependency `executor.py` was
verified byte-for-byte against Git blob bfe737eb2d65e43ed1ed36b14da272cc8c510e5a.
The full repository suite and any hosted CI must be reported separately.
`model_execution_verified` intentionally stays false: local receipt IDs and
adapter labels do not establish provider execution or factual correctness.

## Remaining implementation gates

1. Attach a real model/agent backend through securely provisioned credentials,
   explicit task scope, model choice and approved usage limits. API-key setup
   was opened in ChatGPT; no successful provisioning or model call is claimed.
2. Verify two separate provider execution IDs and outputs using non-sensitive
   test data. Add bounded tool access and separate verification before writes.
3. Add authenticated MCP/app tools for plan, execute, status and cancel, with
   tenant-scoped task storage, idempotency and permission checks. Execution must
   not be mislabeled as read-only to bypass a platform permission restriction.
4. Add explicit dependencies, bounded delegation depth, approved tool routing,
   checkpoints and provider cancellation. A dependency graph is not implemented
   in stage 1; this executor is for a single independent wave only.
5. Test invoking the tool from a new normal chat on each intended client and
   resuming its permitted task state from a second chat. Do not claim automatic
   access to all chat history, automatic connector permission inheritance or
   account-wide activation. No ChatGPT internal/runtime setting is changed.
6. Evaluate task quality, completion, cost and regressions before claiming an
   improvement over Work. No guaranteed 1% improvement, fixed savings or ranking.

## Verified public documentation (checked 2026-09-11 America/New_York)

- Chat and Work are distinct product experiences. Native subagents are documented
  for eligible Work/Codex accounts, not enabled by a local instruction file.
  https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex
  https://learn.chatgpt.com/docs/agent-configuration/subagents
- Supported external runtime options include Agents API and Agents SDK. This
  stage does not attach either one or create a provider session.
  https://developers.openai.com/api/docs/guides/agents
- The developer-mode custom-MCP help page describes Pro read/fetch limits and
  web-only availability. Directory plugins and other surfaces can differ;
  verify the actual exposed execution actions rather than assuming eligibility.
  https://help.openai.com/en/articles/12584461-developer-mode-and-mcp-apps-in-chatgpt-beta

Do not place API keys in chat, source files, PRs or test logs. The secure key
setup flow is only a prerequisite; it does not enable native ChatGPT subagents.
