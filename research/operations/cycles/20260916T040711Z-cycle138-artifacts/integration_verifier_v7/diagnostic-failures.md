# Preserved diagnostic failures

1. Partial exact-checkout materialization: `224` tests ran with `48` errors caused by omitted repository fixture/support paths. No candidate verdict was assigned.
2. Completed fixture materialization: `356` tests ran with one import error, `ModuleNotFoundError: fastapi`.
3. Repository-declared `requirements.txt` was installed on the supported analytical host. Full acceptance then passed `358/358` twice. The deprecation warning emitted by FastAPI/Starlette was retained in the startup and full-suite logs.
