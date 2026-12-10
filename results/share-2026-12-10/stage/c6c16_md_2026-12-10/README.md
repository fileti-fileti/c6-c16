# c6c16_md_2026-12-10

Molecular dynamics of n-hexane (C6, residue HEX) + n-hexadecane (C16, residue HDX),
L-OPLS-AA, at 298 K and 370 K; x_C16 = 0, 0.2, 0.4, 0.6, 0.8, 1.
The 12 production runs used in the manuscript, the segment RDF files computed from
them (`gmx rdf`), and the analysis code. Every table below is read from the files in this package by
`make_package.py` (commit `af22c1e552bb1c61d490e8b2986b233fdd29f74c`); nothing in them was typed by hand.

## Layout

- `<T>/c_XX/<job>/`: one production run; XX = 100 x_C16; `<job>` is the Slurm job
  ID of the run. Same layout as the original directories, so the analysis code can
  take the unpacked package as its data root.
- Per run: `topol.tpr`, `traj_comp.xtc`, `ener.edr` (production), `topol.top`,
  `HEX_lopls.itp`, `HDX_lopls.itp`, `oplsaa.ff/`, `confout.gro` (last frame), `md.log`
  (production log), and the input files `steep.mdp`, `equil.mdp`, `grompp.mdp`
  (production) and, at 298 K only, `equil-npt.mdp`.
- `<T>/c_XX/rdf_segs*/` and `<T>/c_XX/rdf_segments*.ndx`: RDF files (below).
- `analysis/`: code and method notes (below).
- `MANIFEST.sha256`: checksums of every file. Check with `sha256sum -c MANIFEST.sha256`
  (Linux) or `shasum -a 256 -c MANIFEST.sha256` (macOS).
- Not included: checkpoints, `traj.trr` (last frame only), energy-group rerun files,
  job scripts and Slurm outputs.

## Systems

| T | x_C16 | directory | N_C16 | N_C6 | atoms | md.log finished |
|---|---|---|---|---|---|---|
| 298K | 0.0 | `298K/c_00/3271` | 0 | 989 | 19780 | yes |
| 298K | 0.2 | `298K/c_20/3270` | 159 | 636 | 20670 | yes |
| 298K | 0.4 | `298K/c_40/3274` | 266 | 398 | 21260 | yes |
| 298K | 0.6 | `298K/c_60/3275` | 341 | 228 | 21610 | yes |
| 298K | 0.8 | `298K/c_80/3260` | 398 | 100 | 21900 | yes |
| 298K | 1.0 | `298K/c_100/3265` | 442 | 0 | 22100 | yes |
| 370K | 0.0 | `370K/c_00/3694` | 0 | 989 | 19780 | yes |
| 370K | 0.2 | `370K/c_20/3677` | 159 | 636 | 20670 | yes |
| 370K | 0.4 | `370K/c_40/3678` | 266 | 398 | 21260 | yes |
| 370K | 0.6 | `370K/c_60/3679` | 341 | 228 | 21610 | yes |
| 370K | 0.8 | `370K/c_80/3680` | 398 | 100 | 21900 | yes |
| 370K | 1.0 | `370K/c_100/3695` | 442 | 0 | 22100 | yes |

## Protocol

Phases, from the `grompp -f` lines of the job script of every run (`script-epyc*`): steep.mdp -> equil.mdp -> grompp.mdp.
`equil-npt.mdp` is present in the 298 K directories but is not called by the job
script.

### Production (from `md.log`)

Same in all 12 runs: integrator = md; dt = 0.002; nsteps = 10000000; nstxout-compressed = 2500; nstenergy = 500; tcoupl = V-rescale; pcoupltype = Isotropic; coulombtype = PME; rcoulomb = 1.7; vdw-type = Cut-off; vdw-modifier = Potential-shift; rvdw = 1.7; DispCorr = EnerPres; constraint-algorithm = Lincs; constraints = h-bonds; compressibility = 4.5e-05.

| T | x_C16 | job | version | pcoupl | tau-p | ref-t | tau-t | ref-p |
|---|---|---|---|---|---|---|---|---|
| 298K | 0.0 | 3271 | 2024.1 | Parrinello-Rahman | 2 | 298 | 0.1 | 1 |
| 298K | 0.2 | 3270 | 2024.1 | Parrinello-Rahman | 2 | 298 | 0.1 | 1 |
| 298K | 0.4 | 3274 | 2024.1 | Parrinello-Rahman | 2 | 298 | 0.1 | 1 |
| 298K | 0.6 | 3275 | 2024.1 | C-rescale | 5 | 298 | 0.1 | 1 |
| 298K | 0.8 | 3260 | 2024.1 | C-rescale | 5 | 298 | 0.5 | 1 |
| 298K | 1.0 | 3265 | 2024.1 | C-rescale | 5 | 298 | 0.5 | 1 |
| 370K | 0.0 | 3694 | 2024.1-spack | Parrinello-Rahman | 5 | 370 | 0.5 | 6 |
| 370K | 0.2 | 3677 | 2024.1-spack | Parrinello-Rahman | 2 | 370 | 0.1 | 1 |
| 370K | 0.4 | 3678 | 2024.1-spack | Parrinello-Rahman | 2 | 370 | 0.1 | 1 |
| 370K | 0.6 | 3679 | 2024.1-spack | C-rescale | 5 | 370 | 0.1 | 1 |
| 370K | 0.8 | 3680 | 2024.1-spack | C-rescale | 5 | 370 | 0.5 | 1 |
| 370K | 1.0 | 3695 | 2024.1-spack | Parrinello-Rahman | 5 | 370 | 0.5 | 1 |

Units: dt, tau-t, tau-p in ps; ref-t in K; ref-p in bar; compressibility in
1/bar; rcoulomb, rvdw in nm. ref-p and compressibility are isotropic (diagonal).
`constraints` is read from `grompp.mdp` (md.log does not print it).

### `steep.mdp` (input file; 12 runs)

Same in these runs: integrator = steep; nsteps = 50000; emtol = 10.0; continuation = no; constraints = h-bonds.

### `equil.mdp` (input file; 12 runs)

Same in these runs: integrator = md; dt = 0.002; tcoupl = V-rescale; gen-vel = yes; continuation = no; constraints = h-bonds.

| T | x_C16 | job | nsteps | tau-t | ref-t | pcoupl | gen-temp |
|---|---|---|---|---|---|---|---|
| 298K | 0.0 | 3271 | 150000 | 0.1 | 298 | no | 298 |
| 298K | 0.2 | 3270 | 150000 | 0.1 | 298 | no | 298 |
| 298K | 0.4 | 3274 | 1500000 | 0.1 | 298 | no | 298 |
| 298K | 0.6 | 3275 | 500000 | 0.1 | 298 | no | 298 |
| 298K | 0.8 | 3260 | 150000 | 0.5 | 298 | - | 298 |
| 298K | 1.0 | 3265 | 150000 | 0.5 | 298 | - | 298 |
| 370K | 0.0 | 3694 | 150000 | 0.1 | 370 | no | 370 |
| 370K | 0.2 | 3677 | 150000 | 0.1 | 370 | no | 370 |
| 370K | 0.4 | 3678 | 1500000 | 0.1 | 370 | no | 370 |
| 370K | 0.6 | 3679 | 500000 | 0.1 | 370 | no | 370 |
| 370K | 0.8 | 3680 | 150000 | 0.5 | 370 | - | 370 |
| 370K | 1.0 | 3695 | 150000 | 0.5 | 370 | - | 370 |

### `equil-npt.mdp` (input file; 6 runs)

Same in these runs: integrator = md; dt = 0.002; nsteps = 1500000; tcoupl = V-rescale; tau-t = 0.1; ref-t = 298; pcoupl = Parrinello-Rahman; tau-p = 2.0; ref-p = 1.0; compressibility = 4.5e-5; gen-vel = no; continuation = yes; constraints = h-bonds.

Values hold where a comment in an mdp file disagrees with them (some `nsteps`
comments do).

## Notes

- Job 3271 (298 K, x_C16 = 0): `topol.tpr` and `md.log` here are the production
  files. In the original directory they were overwritten on 2026-05-18 while an
  energy-group rerun was prepared; the production files were the GROMACS backups
  `#topol.tpr.1#` and `#md.log.1#` (checked with `gmx dump`: one energy group and the
  same parameters as the production log).
- The barostat and ref-p differ between runs (production table above).

## RDF files

As produced for the manuscript with `gmx rdf`; the command line (reference group,
selection, start time, bin, rmax) is in the header of each `.xvg`. One average over
the analysed time, no uncertainty.
Index group `HDX_C16_term` holds local atom 46 of each C16 molecule, which is H46 on
C15 in `HDX_lopls.itp`; C16 is local atom 47. `HDX_C1_term` holds atom 1 (C1).

| T | directory | xvg files | index |
|---|---|---|---|
| 298K | `298K/c_20/rdf_segs` | 9 | `rdf_segments.ndx` |
| 298K | `298K/c_40/rdf_segs` | 9 | `rdf_segments.ndx` |
| 298K | `298K/c_60/rdf_segs` | 9 | `rdf_segments.ndx` |
| 298K | `298K/c_80/rdf_segs` | 9 | `rdf_segments.ndx` |
| 370K | `370K/c_20/rdf_segs_370K` | 9 | `rdf_segments_370K.ndx` |
| 370K | `370K/c_40/rdf_segs_370K` | 9 | `rdf_segments_370K.ndx` |
| 370K | `370K/c_60/rdf_segs_370K` | 9 | `rdf_segments_370K.ndx` |
| 370K | `370K/c_80/rdf_segs_370K` | 9 | `rdf_segments_370K.ndx` |

## Analysis code (`analysis/`)

Exported with `git archive` from commit `af22c1e552bb1c61d490e8b2986b233fdd29f74c` (also in `analysis/COMMIT`).
- `src/abc/`: A, per-segment intermolecular LJ energy along C16 (energy-group
  rerun); B, orientational correlation P2(r) of C16 end-to-end vectors; C,
  trans/gauche populations of the C16 backbone. Method: `docs/md-abc.md`.
- `src/hv/`: H^E, V^E and box statistics from `ener.edr`, with block-averaging
  errors. Method: `docs/md-hv.md`.
- Python: MDAnalysis 2.10.0, numpy 2.4.6, pyedr 0.8.0 (the versions used). A also
  needs GROMACS 2024.1 (`gmx grompp`, `gmx mdrun -rerun`).
- Run from `analysis/` (it plays the repository root); the run scripts take the data
  root as an argument (`src/hv/run_hv.sh <root> check|all`, `src/abc/run_bc.sh <root>`,
  `src/abc/a_prepare_all.sh <root> <run_dir>`): give the unpacked package. Outputs go
  to `runs/` under `analysis/`.
- The scripts record `git rev-parse HEAD` and refuse uncommitted changes, so they need
  a git repository: `git init && git add -A && git commit -m import` inside
  `analysis/` is enough.
- Module names and Slurm scripts (`*.sbatch`) are specific to our cluster.
- The method notes refer to project files that are not included (claims, journal,
  decision records); the method itself is complete in the notes.
- Tests: `test_*.py` in each folder (synthetic data).
