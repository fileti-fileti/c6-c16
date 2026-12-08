#!/bin/bash
#SBATCH --job-name=abc-A-test
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --cpus-per-task=16
#SBATCH -p EPYC_9734
#SBATCH --output=slurm-%j.out
#SBATCH --error=slurm-%j.err
#SBATCH --time=00:30:00
# A, technical test on n12 with the AVX-512 build of production job 3274 (docs/md-abc.md, A).
# Submit from the run dir: cd runs/abc/A/<test_dir> && sbatch <repo>/src/abc/a_test_n12.sbatch <repo> <data_dir>
set -euo pipefail
REPO=$1; DATA=$2
type module > /dev/null 2>&1 || source /etc/profile.d/lmod.sh
module purge
module load gromacs/2024.1-epyc-avx512-parallel
echo "Job started on $(hostname) at $(date)"
cd "$REPO"
src/abc/a_test.sh "$DATA" "$SLURM_SUBMIT_DIR" 8 16
echo "Job ended on $(date)"
