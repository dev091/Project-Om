#!/usr/bin/env bash
set -euo pipefail

repo="$1"
label="$2"
out="$3"
python_bin="/workspace/scratch/54c3adaf339c/cycle65/external_anchor_remediation/.venv/bin/python"

cd "$repo"
"$python_bin" -m unittest -v tests.test_brahma_remote_binding_controller 2>&1 | tee "$out/${label}-focused.log"
"$python_bin" -m unittest -v tests.test_brahma_remote_binding_controller tests.test_brahma_safe_water_contract 2>&1 | tee "$out/${label}-affected.log"
"$python_bin" -m unittest discover -v -s tests 2>&1 | tee "$out/${label}-full.log"
"$python_bin" -m unittest -v tests.test_council_startup 2>&1 | tee "$out/${label}-startup.log"
"$python_bin" -m unittest -v tests.test_water_reference tests.test_brahma_safe_water_contract 2>&1 | tee "$out/${label}-water-tests.log"
"$python_bin" -m src.simulation.water_reference > "$out/${label}-water-a.json"
"$python_bin" -m src.simulation.water_reference > "$out/${label}-water-b.json"
sha256sum "$out/${label}-water-a.json" "$out/${label}-water-b.json" | tee "$out/${label}-water-sha256.log"
cmp -s "$out/${label}-water-a.json" "$out/${label}-water-b.json"
wc -c "$out/${label}-water-a.json" "$out/${label}-water-b.json" | tee "$out/${label}-water-bytes.log"
