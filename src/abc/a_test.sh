#!/bin/bash
# A, technical test on 10 frames of one system (docs/md-abc.md, A): GROMACS part only
# (no Python, no git: compute nodes have no git). Steps:
#   1. headnode: python src/abc/a_prepare.py <data_dir> <run_dir>     (env `analysis`; clean tree)
#   2. node:     this script, via src/abc/a_test_n12.sbatch (gmx 2024.1 in PATH)
#   3. headnode: python src/abc/a_check.py <run_dir> <omp_a> <omp_b>
# Usage: a_test.sh <data_dir> <run_dir> <omp_a> <omp_b>
# Reruns: two groups at omp_a and omp_b threads, 9 groups at omp_a.
set -euo pipefail
DATA=$1; RUN=$2; NTA=$3; NTB=$4
gmx --version 2>/dev/null | grep -E "GROMACS version|SIMD instructions|Precision"
gmx --version 2>/dev/null | grep -q "GROMACS version: *2024.1" || { echo "gmx 2024.1 not loaded"; exit 1; }
cd "$RUN"
test -f prepare.json || { echo "run a_prepare.py first"; exit 1; }
echo 0 | gmx trjconv -f traj_comp.xtc -s topol.tpr -b 1000 -e 1180 -dt 20 -o frames10.xtc > trjconv.log 2>&1
for V in two seg; do
  gmx grompp -f rerun_$V.mdp -c "$DATA/confout.gro" -p topol.top -n index.ndx \
    -o rerun_$V.tpr -po mdout_$V.mdp > grompp_$V.log 2>&1
done
grep -h "Excluding" grompp_seg.log
for VN in "two $NTA" "seg $NTA" "two $NTB"; do
  set -- $VN
  S=$(date +%s)
  gmx mdrun -rerun frames10.xtc -s rerun_$1.tpr -deffnm rerun_$1_nt$2 -nb cpu -ntomp "$2" \
    > mdrun_$1_nt$2.out 2>&1
  echo "mdrun $1: $(( $(date +%s) - S )) s for 10 frames, $2 OpenMP threads"
done
