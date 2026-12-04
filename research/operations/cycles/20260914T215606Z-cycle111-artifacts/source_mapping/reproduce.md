# Reproduction

From an exact checkout of the candidate head with Python 3.12:

1. `python -m compileall -q src tests`
2. `python -m unittest -v tests.test_source_body_shared_key_mapping`
3. Repeat step 2 and require the same 13/13 method and 40/40 case result.
4. `python -m unittest discover -s tests -p 'test_*.py' -v`

Required result: focused 40/40 cases twice and repository gate 54/54, with no failures or errors. A positive decision is mapping-only and must report 4/4 explicit mappings while all acquisition/body authentication counts remain 0/4 and publication/promotions remain zero.
