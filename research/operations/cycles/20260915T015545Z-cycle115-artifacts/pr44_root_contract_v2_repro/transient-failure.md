# Preserved transient harness failure

The first two attempted fresh-harness invocations during this review did not
execute any review cases. `REPO` used `Path.parents[6]`, resolving one directory
above the isolated checkout, so both attempts raised `FileNotFoundError` while
opening the frozen bound manifest. No candidate result or test count was inferred
from those attempts. After diagnosing the indexing error, the harness was corrected
to `Path.parents[5]` and retried once as the affected operation.
