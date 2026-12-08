#!/bin/bash
# A, technical test on 10 frames of one system (docs/md-abc.md, A), interactive on neumann.
# Load GROMACS in the calling shell first (module load inside a script does not reach gmx):
#   module load gromacs/2024.1-gcc-12.2.0-lalm24n
# Usage, from the repo root: src/abc/a_test.sh <data_dir> <run_dir> [omp_threads]
set -euo pipefail
DATA=$(cd "$1" && pwd); RUN=$2; NT=${3:-8}
gmx --version 2>/dev/null | grep -q "GROMACS version: *2024.1" || { echo "gmx 2024.1 not loaded"; exit 1; }
CONDA_SH=$(python3 scripts/machine_config.py show | python3 -c "import json,sys; print(json.load(sys.stdin)['python']['conda_sh'])")
source "$CONDA_SH"
conda activate analysis
python src/abc/a_prepare.py "$DATA" "$RUN"
REPO=$(pwd)
cd "$RUN"
echo 0 | gmx trjconv -f traj_comp.xtc -s topol.tpr -b 1000 -e 1180 -dt 20 -o frames10.xtc > trjconv.log 2>&1
for V in two seg; do
  gmx grompp -f rerun_$V.mdp -c "$DATA/confout.gro" -p topol.top -n index.ndx \
    -o rerun_$V.tpr -po mdout_$V.mdp > grompp_$V.log 2>&1
  S=$(date +%s)
  gmx mdrun -rerun frames10.xtc -s rerun_$V.tpr -deffnm rerun_$V -nb cpu -ntmpi 1 -ntomp "$NT" \
    > mdrun_$V.out 2>&1
  echo "mdrun $V: $(( $(date +%s) - S )) s for 10 frames, $NT OpenMP threads"
done
grep -h "Excluding" grompp_seg.log
python "$REPO/src/abc/a_check.py" .
