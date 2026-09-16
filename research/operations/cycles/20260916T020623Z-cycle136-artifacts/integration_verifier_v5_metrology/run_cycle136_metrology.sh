#!/usr/bin/env bash
set -euo pipefail

ROOT=/workspace/scratch/54c3adaf339c
V5="$ROOT/cycle136_v5"
SOURCE="$ROOT/cycle134_v3_candidate"
V3="$SOURCE/research/operations/cycles/20260916T000446Z-cycle134-artifacts/integration_verifier_v3"
R4="$SOURCE/research/operations/cycles/20260915T045542Z-cycle118-artifacts/root_contract_v4"
OUT="$ROOT/cycle136_pr65_metrology_work"
mkdir -p "$OUT"

run_env() {
  local label="$1"
  local python="$2"
  local seed="$3"
  local tz="$4"
  local lang="$5"
  export PYTHONHASHSEED="$seed" TZ="$tz" LANG="$lang" PYTHONDONTWRITEBYTECODE=1

  (cd "$V5" && "$python" test_manifest_verifier_v5.py -v) >"$OUT/${label}-v5-13.log" 2>&1
  (cd "$V5" && "$python" postfix_challenges_v5.py) >"$OUT/${label}-fresh23.json" 2>&1
  (cd "$V3" && "$python" test_verify_source_map_v3.py -v) >"$OUT/${label}-verifier19.log" 2>&1
  (cd "$SOURCE" && PYTHONPATH=. "$python" -m unittest -v tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_workbench tests.test_source_body_shared_key_mapping tests.test_count_provenance_v18) >"$OUT/${label}-focused88.log" 2>&1
  (cd "$R4" && "$python" test_root_contract_v4.py -v) >"$OUT/${label}-root26.log" 2>&1
  (cd "$SOURCE" && PYTHONPATH=. "$python" -m unittest -v tests.test_council_startup) >"$OUT/${label}-startup3.log" 2>&1
  (cd "$SOURCE" && PYTHONPATH=. "$python" -m unittest discover -s tests -p 'test_*.py' -v) >"$OUT/${label}-full358.log" 2>&1
  (cd "$SOURCE" && "$python" -m compileall -q src tests examples "$V3" "$V5") >"$OUT/${label}-compileall.log" 2>&1
}

run_env a "$ROOT/cycle132_integration_env_a/.venv/bin/python" 17 UTC C.UTF-8
run_env b "$ROOT/cycle132_integration_env_b/.venv/bin/python" 941 Pacific/Honolulu C

(cd "$ROOT" && PYTHONDONTWRITEBYTECODE=1 "$ROOT/cycle132_integration_env_a/.venv/bin/python" verify_cycle136_exact.py) >"$OUT/a-direct-exact.log" 2>&1
(cd "$ROOT" && PYTHONDONTWRITEBYTECODE=1 "$ROOT/cycle132_integration_env_b/.venv/bin/python" verify_cycle136_exact.py) >"$OUT/b-direct-exact.log" 2>&1
