#!/bin/bash
# B-3/B-4 of docs/md-b3.md: b_p2.py on the ten systems (eight mixtures + pure C16), interactive on neumann.
# Usage, from the repo root:
#   setsid nohup src/abc/run_b3.sh <data_root> > logs/run_b3_<stamp>.log 2>&1 < /dev/null &
#   <data_root> = ~/aveiro/murilo (read-only, ADR-0008). Outputs in runs/abc/B3/<T>_c_XX/.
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
  OUT="runs/abc/B3/${T}_${X}"
  test -f "$DATA/traj_comp.xtc" && test -f "$DATA/topol.tpr"
  test ! -e "$OUT/b_p2.json" || { echo "exists: $OUT/b_p2.json" >&2; exit 1; }
  echo "$(date +%T) B3 $T $X"; python src/abc/b_p2.py "$DATA" "$OUT"
done
echo "$(date +%T) done"
