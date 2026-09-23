# Project Om — local-first operator commands.
#
# Every target below runs entirely on this machine. None of them reach the
# network at run time (setup installs from the pinned lock), activates a paid
# service, or reads a credential.
#
#   make setup     create .venv and install the hash-pinned dependencies
#   make smoke     prove the local stack runs; writes a JSON receipt
#   make test      the repository test suite
#   make start     run the council planning/registry API locally
#   make restart   stop our server if running, then start it again
#   make stop      stop a running local API
#   make rollback  restore the working tree to a known-good revision
#   make providers show which inference providers are local vs unprovisioned
#
# PY selects the interpreter used to build the venv. The environment lock pins
# CPython 3.12.14; `make check-interpreter` reports drift without failing, since
# the kernel, benchmarks and evaluator are deterministic across 3.11-3.13 for
# every field except the recorded interpreter version.

SHELL := /bin/bash
PY ?= python3
VENV := .venv
VPY := $(VENV)/bin/python
LOCK := requirements-cycle296.lock
LOCK_FLAGS := --require-hashes --only-binary=:all:
PORT ?= 8000
PIDFILE := .om-api.pid
RECEIPTS := .om-receipts

.PHONY: help setup smoke test start stop restart rollback providers check-interpreter clean

help:
	@awk 'NR>2 && /^#/ {sub(/^# ?/,""); print; next} NR>2 {exit}' $(MAKEFILE_LIST)

$(VPY):
	$(PY) -m venv $(VENV)
	$(VPY) -m pip install --quiet --upgrade pip

setup: $(VPY)
	$(VPY) -m pip install $(LOCK_FLAGS) -r $(LOCK)
	@echo "setup complete: $$($(VPY) -V) in $(VENV)"

check-interpreter:
	@$(PY) -c "import json,platform;\
lock=json.load(open('validation/cycle296-environment-lock.json'));\
run=platform.python_version();\
print('pinned  :', lock['python_implementation'], lock['python_version']);\
print('running :', platform.python_implementation(), run);\
print('match   :', run == lock['python_version'])"

# Writes a timestamped receipt so a run can be cited later. Fails loudly:
# the JSON is kept even when a check fails, and the exit status is preserved.
smoke:
	@mkdir -p $(RECEIPTS)
	@stamp=$$(date -u +%Y%m%dT%H%M%SZ); \
	receipt=$(RECEIPTS)/smoke-$$stamp.json; \
	$(if $(wildcard $(VPY)),$(VPY),$(PY)) -m src.runtime.smoke --receipt "$$receipt"; \
	status=$$?; \
	echo "receipt: $$receipt"; \
	exit $$status

test:
	$(if $(wildcard $(VPY)),$(VPY),$(PY)) -m unittest discover -s tests -p 'test_*.py'

providers:
	@$(if $(wildcard $(VPY)),$(VPY),$(PY)) -c "import json;from src.runtime import providers;\
print(json.dumps(providers.environment_report(), indent=2, sort_keys=True))"

# Detached with nohup and every stream redirected, so make does not inherit the
# server's stdout and block waiting for it to close.
LOGDIR := .om-logs
start:
	@if $(pid_is_ours); then \
	  echo "already running (pid $$(cat $(PIDFILE))); use 'make restart'"; exit 1; fi
	@rm -f $(PIDFILE)
	@mkdir -p $(LOGDIR)
	@nohup $(if $(wildcard $(VPY)),$(VPY),$(PY)) -m uvicorn src.council.api:app \
	  --host 127.0.0.1 --port $(PORT) >$(LOGDIR)/api.log 2>&1 </dev/null & \
	  echo $$! > $(PIDFILE)
	@sleep 1
	@if kill -0 $$(cat $(PIDFILE)) 2>/dev/null; then \
	  echo "council API on http://127.0.0.1:$(PORT) (pid $$(cat $(PIDFILE)))"; \
	  echo "loopback only; log: $(LOGDIR)/api.log"; \
	else \
	  echo "failed to start; last log lines:"; tail -n 20 $(LOGDIR)/api.log; \
	  rm -f $(PIDFILE); exit 1; fi

# Verifies the recorded PID is still OUR server before signalling it. A pidfile
# left by a crash names a PID the OS may have recycled, and killing whatever now
# owns it is worse than failing to stop.
define pid_is_ours
[ -f $(PIDFILE) ] && pid=$$(cat $(PIDFILE) 2>/dev/null) && [ -n "$$pid" ] && \
  kill -0 "$$pid" 2>/dev/null && \
  tr '\0' ' ' < /proc/$$pid/cmdline 2>/dev/null | grep -q 'src.council.api'
endef

stop:
	@if $(pid_is_ours); then \
	  pid=$$(cat $(PIDFILE)); kill "$$pid" 2>/dev/null || true; rm -f $(PIDFILE); \
	  echo "stopped (pid $$pid)"; \
	elif [ -f $(PIDFILE) ]; then \
	  echo "stale pidfile (pid $$(cat $(PIDFILE)) is not our server); removing it, killing nothing"; \
	  rm -f $(PIDFILE); \
	else echo "not running"; fi

# One recipe, not two prerequisites: under -j make may start `start` before
# `stop` finishes, and `stop` would then delete the new pidfile and kill the
# server that was just started.
restart:
	@$(MAKE) --no-print-directory stop
	@$(MAKE) --no-print-directory start

# Restores tracked files to REV. Refuses to discard uncommitted work unless
# FORCE=1 is passed, because an unreviewed local change is the most expensive
# thing in this repository to lose.
ROLLBACK_REV ?= origin/main
rollback:
	@if [ -n "$$(git status --porcelain)" ] && [ "$(FORCE)" != "1" ]; then \
	  echo "refusing: working tree is dirty. Commit, stash, or pass FORCE=1."; \
	  git status --short; exit 1; fi
	git fetch origin
	git checkout -f --detach $(ROLLBACK_REV)
	@if [ -n "$$(git status --porcelain --untracked-files=no)" ]; then \
	  echo "rollback incomplete: tracked files still differ from $(ROLLBACK_REV)"; \
	  git status --short; exit 1; fi
	@echo "rolled back to $(ROLLBACK_REV) = $$(git rev-parse HEAD)"
	@echo "run 'make smoke' to confirm the restored revision is healthy"

clean:
	rm -rf $(VENV) $(PIDFILE)
	find . -name __pycache__ -not -path './.git/*' -exec rm -rf {} + 2>/dev/null || true
