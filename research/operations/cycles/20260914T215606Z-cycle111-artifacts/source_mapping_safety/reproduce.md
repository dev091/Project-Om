# Reproduction

Use an exact checkout of PR #39 head `3e0ce1393b3b181ed467a553ab20981e14bf3951` on the supported Python 3.12 host.

1. `python -m compileall -q src tests`
2. Run `python -m unittest -v tests.test_source_body_shared_key_mapping` twice.
3. Run `python -m unittest discover -s tests -p 'test_*.py' -v`.
4. Run the independent fresh holdout twice and compare the summaries.

Expected published replay: focused 40/40 twice, repository 54/54. Observed fresh result per run: 17 cases, six accepts (two benign semantic-equivalence controls plus four unsafe identity/scope accepts), one typed rejection, ten untyped errors, FD delta zero.
