# H^E/V^E at 298 K: three independent runs per system with one barostat

Experiment doc (ADR-0017). Method and reading rule below are fixed before any output of the
18 runs is analysed; benchmarks are exempt.

## Question
Are the 298 K H^E and V^E of the model (HV-1: one run per system; Parrinello–Rahman for
x_C16 = 0, 0.2, 0.4 and C-rescale for 0.6, 0.8, 1) reproduced by three independent runs per
system with one protocol? In particular, is H^E at x_C16 = 0.4 (0.28579 ± 0.02300 kJ/mol)
above its neighbours (0.11008 ± 0.01188 at 0.2; 0.09036 ± 0.02889 at 0.6), or an offset of
that run (HV-2, status note)?

Asked by João (corresponding author) in his reply to v26 (2026-12-13): leave the 298 K
points, or recompute? Re-analysis of the same trajectories cannot change them (HV-1 is
already computed from the production `ener.edr`), so new runs are needed.

## Decision
- Owner, 2026-12-13: option C, "vamos de C!": the six 298 K systems, three independent
  runs each, one barostat; submit on n12; protocol details left to the agent ("protocolo
  robusto e consistente"); MPI × OpenMP layout efficient for GROMACS (owner: usually
  ~64 cores for small boxes), chosen by the benchmark below.

## Design
- Systems: the six 298 K rows of `src/hv/systems.txt` (N_C16 / N_C6 = 0/989, 159/636,
  266/398, 341/228, 398/100, 442/0; x_C16 = 0, 0.2000, 0.4006, 0.5993, 0.7992, 1).
- Model: L-OPLS-AA; `topol.top`, `HDX_lopls.itp`, `HEX_lopls.itp` and `oplsaa.ff/` copied
  byte-identical from each system's production job dir (`check` verifies the sha256).
  GROMACS 2024.1, the AVX-512 build of the production runs (`modules.gromacs` of the
  machine YAML); n12 only (the headnode lacks AVX-512).
- Starting configurations: a new Packmol box per run (Packmol 21.2.1, periodic box
  7.0 nm ≈ 63% of the liquid density, tolerance 2.0 Å, the `HDX.pdb`/`HEX.pdb` of the
  production dirs, molecules in topology order), atom names taken from the itp. The runs
  are independent of the production trajectories and of each other.
- Protocol, identical in all 18 runs except the seed (`src/hv_rep/mdp/`, `run_one.sh`):
  1. Energy minimisation: steepest descent, settings of the production `steep.mdp`.
  2. NPT equilibration, 10 ns, 298 K, 1 bar, new Maxwell–Boltzmann velocities; discarded.
  3. NPT production, 20 ns (10^7 steps): physics identical to the production mdp of job
     3275 (V-rescale τ_T = 0.1 ps; C-rescale isotropic τ_P = 5 ps, compressibility
     4.5e-5 1/bar; PME and LJ cut-off 1.7 nm, potential-shift; DispCorr EnerPres; h-bond
     constraints, LINCS order 8; dt 2 fs; energies every 1 ps; xtc every 5 ps). Only
     differences (checked by `setup_hv_rep.py check`): no `energygrps`; explicit `ld-seed`.
- Seeds: seed = 29800 + 100 r + i (r = 1..3 replica, i = 0..5 row in `systems.txt`); the
  same seed for Packmol, `gen_seed` and `ld-seed` of the run.
- Why C-rescale: it samples the NPT ensemble including the volume fluctuations, and it is
  stable far from equilibrium (the Packmol box starts at ~63% density). In the production
  runs the C-rescale κ_T vary smoothly with x, the Parrinello–Rahman ones are 2.5–3 times
  larger (`results/hv/diag_hv.txt`, HV-2).
- Why 10 ns of NPT equilibration: the production runs went from 1–3 ns of NVT straight to
  the NPT production and discarded its first 1 ns; slow C16 relaxation at 298 K is one of the
  two candidate causes of the offsets (HV-2).
- Fair comparison: same model, protocol, length and analysis in all 18 runs. Not compared
  with the 370 K runs (their barostats stay mixed).
- Compute: n12 (partition `EPYC_9734`), one run per job, layout from the benchmark below.

## Reading rule (proposed 2026-12-13, owner's ok pending; fixed before any output is analysed)
### Method
- Per run: h and v exactly as `docs/md-hv.md`, Method: production `ener.edr` frames with
  t = 1–20 ns, h = (U_pot + p_ref·V)/N, v = V·N_A/N, p_ref from the production log, N from
  `topol.top`. The 5-block σ of each run is reported as a check, not used below.
- Per system: value = mean of its 3 run values; σ = sample standard deviation (n − 1) of the
  3 run values / √3.
- H^E and V^E per mixture from the system values, with the actual x of the mixture;
  σ² = σ_mix² + x_C6²·σ_C6² + x_C16²·σ_C16² (independent runs).
### Claims
- HV-4 (pending): sign of H^E and V^E at 298 K from the replicas. Positive if the value
  > 2σ, negative if < −2σ, indistinguishable from zero otherwise; each (quantity, x) read
  separately.
- HV-5 (pending): do the HV-1 single-run values at 298 K agree with the replicas?
  d = HV-1 value − replica value, σ_d² = σ² + σ_HV1² (σ_HV1 the block σ of HV-1); agrees if
  |d| ≤ 2σ_d, differs otherwise; each (quantity, x) read separately. x = 0.4 answers the
  question above.
### Limits (fixed now)
- Three runs per system: each σ has 2 degrees of freedom, so 2σ is not a 95% interval
  (Student t at 97.5% with 2 degrees of freedom is 4.30); the 2σ margin is kept for
  consistency with HV-2 and HV-3.
- One force field (L-OPLS-AA), 298 K only, 1 bar.

## How to run (headnode, repo root; each step checked)
1. `python3 src/hv_rep/setup_hv_rep.py prepare ~/aveiro/murilo runs/hv_rep` (clean tree).
2. Packmol, in parallel: `ls -d runs/hv_rep/298K_* | xargs -P 6 -n 1 python3
   src/hv_rep/setup_hv_rep.py pack` (detached with `setsid nohup`, log in `logs/`).
3. `python3 src/hv_rep/setup_hv_rep.py bench ~/aveiro/murilo runs/hv_rep`, then
   `python3 src/hv_rep/setup_hv_rep.py submit runs/hv_rep --bench`: grompp `-maxwarn 0`
   checks of every run dir and the MPI × OpenMP layouts on n12.
4. `python3 src/hv_rep/setup_hv_rep.py jobs runs/hv_rep --ranks R --cores-per-rank PE
   --omp T --npme P --time HH:MM:SS` (layout from step 3).
5. `python3 src/hv_rep/setup_hv_rep.py check ~/aveiro/murilo runs/hv_rep` (0 failures).
6. `python3 src/hv_rep/setup_hv_rep.py submit runs/hv_rep`; job IDs in each
   `manifest.json` with the commit.

## Benchmark (exempt; filled before the 18 jobs are submitted)
- Job 4626 (`runs/hv_rep/bench`, commit `025a283`), n12, 64 cores: production mdp on the
  equilibrated c_100 box of job 3265 (22100 atoms; the replica boxes have 19780–22100),
  30000 steps, `-resethway`, one run per layout. `grompp_checks.txt`: 36 OK, 0 FAILED.
- ns/day (`bench_summary.txt`; ranks × OpenMP threads, cores per rank in brackets):
  - 56 cores: 1×56 106.042; 4×14 84.160; 8×7 121.349; 8×14 [7] 117.459; 14×4 `-npme -1`
    FAILED (large prime factor 7, journal 2026-12-13); 14×4 `-npme 2` 102.134; 28×2
    `-npme -1` 132.333 (mdrun chose 4 PME ranks, DD grid 4×6×1).
  - 64 cores: 1×64 112.954; 4×16 76.602; 8×8 70.261; 8×16 [8] 85.559; 16×4 `-npme -1`
    90.446; 16×4 `-npme 4` 112.494; 32×2 `-npme -1` 132.473; 32×2 `-npme 5` 150.369.
- Chosen (owner's ok, 2026-12-13): 28 ranks × 2 OpenMP threads, 2 cores per rank (56
  cores), `-npme 4` (mdrun's choice above, fixed so that all 18 runs use the same one):
  `jobs runs/hv_rep --ranks 28 --cores-per-rank 2 --omp 2 --npme 4 --time 10:00:00`.
  Same ns/day per core as 32×2 `-npme 5` (2.36 vs 2.35); 56-core jobs fit 4 on n12
  (224 cores), 64-core jobs fit 3.
- Time limit 10:00:00 per job. Estimate, not a measurement: 30 ns at 132.333 ns/day is
  ~5.4 h of mdrun; the margin covers 4 concurrent runs and the EM of the Packmol boxes. A job
  that hits the limit is resubmitted by hand; `run_one.sh` continues from the checkpoint.
- Check (headnode, Open MPI 5.0.3 of the module, 2026-12-13): `mpirun --host localhost:4
  -np 4 --map-by slot:PE=2 --bind-to core` runs, so PE does not consume slots: the job's
  `--ntasks=28 --cpus-per-task=4` covers 28 ranks × 2 cores.

## Results
- Pending. Jobs, cost (`scripts/cost_ledger.py`) and the registered result go here.
