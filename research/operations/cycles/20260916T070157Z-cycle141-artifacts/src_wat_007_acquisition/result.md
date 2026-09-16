# SRC-WAT-007 acquisition result

**Verdict: BLOCKED.**

All pinned repository inputs authenticated, including the exact SRC-WAT-007 locator and the rights disposition permitting retention/republication with citation and the NIST courtesy notice.

The direct route could not resolve `nvlpubs.nist.gov`. The only reachable HTTPS route terminated TLS with a certificate issued by `OpenAI, LLC`, not a public publisher-authenticated chain. A preflight HEAD returned an observed 200, `application/pdf`, and content length 3,168,524, but those observations were not promoted to body authentication. The source-body GET was not sent, no proxy body was trusted, and no body bytes were retained or published.

A second acquisition was not attempted because another request through the same interception boundary would not establish independent publisher authentication. Exact equality is therefore not evaluated.

SRC-WAT-001/002/003 remain `WITHHOLD_PENDING_EXPLICIT_PERMISSION`; the aggregate remains 0/4 authenticated bodies; promotions remain zero. There was no merge, capability claim, or scientific validation.

The next dependency is a fresh run with direct DNS and end-to-end public-WebPKI TLS to the official NIST host, followed by two separate authenticated GETs with exact byte equality. Fresh independent Safety and Metrology review is not ready; it becomes the next dependency only after `PASS_ONE_BODY_AUTHENTICATED`.

One authenticated publisher response, if later obtained, would prove provenance for one body only—not scientific truth, isotope composition, energy, solver capability, physical process, or institutional capability.
