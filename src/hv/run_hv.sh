#!/bin/bash
# H^E/V^E of docs/md-hv.md, interactive on neumann (no job).
# Usage, from the repo root: src/hv/run_hv.sh <data_root> check|all [<v22_reference.csv>]
#   <data_root> = ~/aveiro/murilo (read-only, ADR-0008). Outputs in runs/hv/.
#   check: hv_check.py only (no value computed). all: checks, extraction, report.
set -euo pipefail
ROOT=$1; MODE=$2; REF=${3:-}
CONDA_SH=$(python3 scripts/machine_config.py show | python3 -c "import json,sys; print(json.load(sys.stdin)['python']['conda_sh'])")
source "$CONDA_SH"
conda activate analysis
mkdir -p runs/hv
python src/hv/hv_check.py "$ROOT" runs/hv
[ "$MODE" = check ] && exit 0
[ "$MODE" = all ] || { echo "mode must be check or all"; exit 2; }
grep -v '^#' src/hv/systems.txt | while read -r T X _; do
  python src/hv/hv_extract.py "runs/hv/${T}_${X}"
done
python src/hv/report_hv.py runs/hv $REF | tee runs/hv/report_hv.txt
