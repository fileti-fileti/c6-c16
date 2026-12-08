#!/bin/bash
#SBATCH --job-name=abc-A
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --cpus-per-task=16
#SBATCH -p EPYC_9734
#SBATCH --output=slurm-%j.out
#SBATCH --error=slurm-%j.err
#SBATCH --time=04:00:00
# A, production reruns of the ten systems on n12 (docs/md-abc.md, A, amendment 2), with the
# AVX-512 build of production job 3274. First, on the headnode:
#   src/abc/a_prepare_all.sh <data_root> runs/abc/A
# then, from runs/abc/A:  sbatch <repo>/src/abc/a_run_n12.sbatch <repo> <data_root>
set -euo pipefail
REPO=$1; ROOT=$2
type module > /dev/null 2>&1 || source /etc/profile.d/lmod.sh
module purge
module load gromacs/2024.1-epyc-avx512-parallel
gmx --version 2>/dev/null | grep -E "GROMACS version|SIMD instructions|Precision"
gmx --version 2>/dev/null | grep -q "GROMACS version: *2024.1" || { echo "gmx 2024.1 not loaded"; exit 1; }
echo "Job started on $(hostname) at $(date)"
while read -r T X JOB; do
  "$REPO/src/abc/a_run.sh" "$ROOT/$T/$X/$JOB" "$SLURM_SUBMIT_DIR/${T}_${X}"
done < "$REPO/src/abc/systems.txt"
echo "Job ended on $(date)"
