# Preserved initial fresh Safety result

The first independent fresh matrix ran twice and produced the same bounded
failure: `113/114` matched with one unsafe acceptance per run, zero false
rejects, zero untyped errors, zero attacker-callback failures, zero wrong-type
hashes and zero FD drift. The accepted case was the Windows drive-absolute path
`C:/host/path`.

The result is preserved as a candidate failure, not a transient harness error.
The matrix was then expanded once to bound adjacent variants from the existing
portable repository-path policy. No candidate code was changed and neither
initial receipt was overwritten.
