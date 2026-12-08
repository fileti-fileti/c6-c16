#!/bin/bash
# B (pure C16, 298 and 370 K) and C (ten systems) of docs/md-abc.md, interactive on neumann.
# Usage, from the repo root: nohup src/abc/run_bc.sh <data_root> > logs/run_bc.log 2>&1 &
#   <data_root> = ~/aveiro/murilo (read-only, ADR-0008). Outputs in runs/abc/{B,C}/<T>_c_XX/.
set -euo pipefail
ROOT=$1
CONDA_SH=$(python3 scripts/machine_config.py show | python3 -c "import json,sys; print(json.load(sys.stdin)['python']['conda_sh'])")
source "$CONDA_SH"
conda activate analysis
# T, system, job (table of docs/md-abc.md)
SYSTEMS="298K c_20 3270
298K c_40 3274
298K c_60 3275
298K c_80 3260
298K c_100 3265
370K c_20 3677
370K c_40 3678
370K c_60 3679
370K c_80 3680
370K c_100 3695"
echo "$SYSTEMS" | while read -r T X JOB; do
  DATA="$ROOT/$T/$X/$JOB"
  test -f "$DATA/traj_comp.xtc" && test -f "$DATA/topol.tpr"
  if [ "$X" = c_100 ]; then
    echo "$(date +%T) B $T $X"; python src/abc/b_p2.py "$DATA" "runs/abc/B/${T}_${X}"
  fi
  echo "$(date +%T) C $T $X"; python src/abc/c_dihedrals.py "$DATA" "runs/abc/C/${T}_${X}"
done
echo "$(date +%T) done"
