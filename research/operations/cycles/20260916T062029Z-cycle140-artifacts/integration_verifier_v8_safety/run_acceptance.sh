#!/usr/bin/env bash
set -uo pipefail

ROOT=/root/cycle140_pr70_safety
ART="$ROOT/research/operations/cycles/20260916T050725Z-cycle139-artifacts/integration_verifier_v8"
OUT="$ROOT/research/operations/cycles/20260916T062029Z-cycle140-artifacts/integration_verifier_v8_safety"
RUN=${1:?run label required}
LOG="$OUT/acceptance-run-$RUN.log"
FAIL=0

case "$RUN" in
  a)
    export PYTHONHASHSEED=0 TZ=UTC LC_ALL=C.UTF-8
    ;;
  b)
    export PYTHONHASHSEED=8675309 TZ=Pacific/Kiritimati LC_ALL=C
    ;;
  *)
    echo "unknown run label: $RUN" >&2
    exit 2
    ;;
esac

export PYTHONPATH="$ROOT:$ART:$ROOT/retained"
: > "$LOG"
printf 'started_at=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$LOG"
printf 'environment=PYTHONHASHSEED=%s TZ=%s LC_ALL=%s\n' "$PYTHONHASHSEED" "$TZ" "$LC_ALL" >> "$LOG"

run_case() {
  local name=$1 cwd=$2
  shift 2
  local case_log="$OUT/acceptance-$RUN-$name.log"
  printf 'command[%s]=' "$name" >> "$LOG"
  printf '%q ' "$@" >> "$LOG"
  printf '\n' >> "$LOG"
  (
    cd "$cwd" || exit 125
    "$@"
  ) > "$case_log" 2>&1
  local status=$?
  printf 'result[%s]=exit:%d stdout_stderr_bytes:%s\n' "$name" "$status" "$(wc -c < "$case_log")" >> "$LOG"
  if [ "$status" -ne 0 ]; then
    FAIL=1
  fi
}

run_case verifier_v8 "$ART" python -m unittest test_verifier_v8.py
run_case retained_v7 "$ROOT" python -m unittest retained.test_verifier_v7
run_case retained_v6_1 "$ROOT" env \
  PROJECT_OM_PR67_CHECKOUT="$ROOT/pr67_exact" \
  PROJECT_OM_PR67_MANIFEST="$ROOT/retained/target-manifest.json" \
  PROJECT_OM_EXTERNAL_AUTHORITY="$ROOT/retained/external-authority.json" \
  python -m unittest retained.test_retained_v6_1
run_case integration "$ROOT" python -m unittest tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_improvement_integration
run_case root "$ROOT" python -m unittest tests.test_evidence_root_v12 tests.test_evidence_root_v13 tests.test_evidence_root_v14 tests.test_evidence_root_v15
run_case workbench "$ROOT" python -m unittest tests.test_workbench
run_case startup "$ROOT" python -m unittest tests.test_council_startup
run_case full "$ROOT" python -m unittest discover -s tests
run_case compileall "$ROOT" python -m compileall -q "$ART/verifier_v8.py" "$ART/test_verifier_v8.py"
run_case direct "$ART" python -c 'import test_verifier_v8 as T, verifier_v8 as V; print(V.verify(T.MANIFEST_RAW, T.OPERATIONS, T.CANDIDATE))'

printf 'completed_at=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$LOG"
printf 'overall_exit=%d\n' "$FAIL" >> "$LOG"
exit "$FAIL"
