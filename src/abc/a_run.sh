#!/bin/bash
# A, production, GROMACS part for one system (docs/md-abc.md, A, amendment 2): frames
# 1-20 ns every 20 ps, energy-group rerun with 8 and with 16 OpenMP threads.
# No Python, no git (compute nodes). gmx 2024.1 in PATH; a_prepare.py already run.
# Usage: a_run.sh <data_dir> <run_dir>
set -euo pipefail
DATA=$1; RUN=$2
cd "$RUN"
test -f prepare.json || { echo "run a_prepare.py first in $RUN"; exit 1; }
echo 0 | gmx trjconv -f traj_comp.xtc -s topol.tpr -b 1000 -dt 20 -o frames.xtc > trjconv.log 2>&1
gmx grompp -f rerun_seg.mdp -c "$DATA/confout.gro" -p topol.top -n index.ndx \
  -o rerun_seg.tpr -po mdout_seg.mdp > grompp_seg.log 2>&1
grep -h "Excluding" grompp_seg.log
for NT in 8 16; do
  S=$(date +%s)
  gmx mdrun -rerun frames.xtc -s rerun_seg.tpr -deffnm rerun_seg_nt$NT -nb cpu -ntomp $NT \
    > mdrun_seg_nt$NT.out 2>&1
  echo "$(basename "$RUN") mdrun nt$NT: $(( $(date +%s) - S )) s"
done
