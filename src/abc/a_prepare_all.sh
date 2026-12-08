#!/bin/bash
# A: run a_prepare.py on the headnode for the ten systems of src/abc/systems.txt.
# Usage, from the repo root: src/abc/a_prepare_all.sh <data_root> <runs_abc_A_dir>
set -euo pipefail
ROOT=$1; OUT=$2
CONDA_SH=$(python3 scripts/machine_config.py show | python3 -c "import json,sys; print(json.load(sys.stdin)['python']['conda_sh'])")
source "$CONDA_SH"
conda activate analysis
while read -r T X JOB; do
  python src/abc/a_prepare.py "$ROOT/$T/$X/$JOB" "$OUT/${T}_${X}"
done < src/abc/systems.txt
