#!/bin/bash
# H^E/V^E replicas at 298 K (docs/md-hv-rep.md): one run in the current directory (a run dir
# made by setup_hv_rep.py): energy minimisation -> NPT equilibration (10 ns, discarded) ->
# NPT production (20 ns). Restartable: a finished stage leaves <stage>.gro and is skipped; an
# interrupted MD stage continues from its checkpoint. No Python, no git (compute node);
# gmx_mpi and mpirun must be in PATH (job.sh loads the modules of the machine YAML).
# Usage: run_one.sh <ranks> <cores_per_rank> <omp_threads> <npme>
set -euo pipefail
R=$1; PE=$2; OMP=$3; NPME=$4
export OMP_NUM_THREADS=$OMP
MDRUN=(mpirun -np "$R" --map-by "slot:PE=$PE" --bind-to core
       gmx_mpi mdrun -ntomp "$OMP" -npme "$NPME")

log() { echo "$(date '+%F %T') $*" | tee -a run.log; }

stage() { # <stage> <coordinates> [<checkpoint of the previous stage>]
  local s=$1 c=$2 t=${3:-}
  if [ -f "$s.gro" ]; then log "$s: done before, skipped"; return 0; fi
  if [ ! -f "$s.tpr" ]; then
    gmx_mpi grompp -f "$s.mdp" -c "$c" ${t:+-t "$t"} -p topol.top -o "$s.tpr" \
      -po "${s}_out.mdp" -maxwarn 0 > "grompp_$s.log" 2>&1
  fi
  if [ -f "$s.cpt" ]; then
    log "$s: restart from $s.cpt"
    "${MDRUN[@]}" -deffnm "$s" -cpi "$s.cpt" >> "mdrun_$s.out" 2>&1
  else
    log "$s: start"
    "${MDRUN[@]}" -deffnm "$s" > "mdrun_$s.out" 2>&1
  fi
  if [ ! -f "$s.gro" ]; then log "$s: no $s.gro, stopping"; exit 1; fi
  log "$s: end. $(grep -h '^Performance:' "$s.log" | tail -n 1)"
}

log "start: $R ranks x $OMP OpenMP threads ($PE cores per rank), npme $NPME, $(hostname)"
stage em start.gro
stage npt_eq em.gro
stage prod npt_eq.gro npt_eq.cpt
log "all stages done"
