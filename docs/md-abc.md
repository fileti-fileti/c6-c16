# MD analyses A, B, C (C16 chain segments, orientation, conformations)

Status: reading rule fixed 2026-12-08 (owner: "ok pra tudo" to decisions 1–5 as proposed:
common parameters, A, B, C, barostat deviation). No output of A, B or C had been produced or
seen when it was fixed.

## Question
Do the existing L-OPLS-AA trajectories of n-hexane (C6) + n-hexadecane (C16) show, at the
level of C16 chain segments, the signature of the orientational-order (CMO) mechanism that
the manuscript invokes for H^E? Three post-processing analyses asked for by the coauthors
(manuscript v14, comment JC1); no new MD.
- A. Where along the C16 chain does mixing with C6 change the intermolecular energy?
- B. Is the orientational correlation between neighbouring C16 molecules in pure C16
  weaker at 370 K than at 298 K?
- C. Does mixing with C6 change the trans/gauche populations of the C16 backbone?

## Design
### Data (read-only, ADR-0008)
`~/aveiro/murilo/<T>/c_XX/<job>/`: `topol.tpr`, `traj_comp.xtc` (0–20 ns every 5 ps,
4001 frames), `ener.edr`, `topol.top`, `HDX_lopls.itp` (C16), `HEX_lopls.itp` (C6).
Inventory 2026-12-08 (journal): all ten runs finished; density stable after 1 ns.

| x_C16 | N_C16 / N_C6 | 298 K job | 370 K job |
|---|---|---|---|
| 0.2 | 159 / 636 | 3270 | 3677 |
| 0.4 | 266 / 398 | 3274 | 3678 |
| 0.6 | 341 / 228 | 3275 | 3679 |
| 0.8 | 398 / 100 | 3260 | 3680 |
| 1.0 | 442 / 0 | 3265 | 3695 |

- Model: GROMACS 2024.1, L-OPLS-AA, NPT at 1 bar, dt 2 fs, 10^7 production steps.
- Topology: C16 molecules come first, then C6. In the C16 itp, carbon C_k is local atom 1
  (k = 1) or 3k − 1 (k = 2..16); its hydrogens follow it (C1: 2–4; C_k: 3k, 3k + 1;
  C16: 48–50). Every CH3 and CH2 unit is neutral (C −0.222 or −0.148, H +0.074).

### Fair comparison
Same force field, temperatures, run length, output interval and analysis parameters for
every system compared. Known deviation, accepted (owner's ok, 2026-12-08): the barostat differs
between jobs — Parrinello–Rahman τ_P = 2 ps (3270, 3274, 3677, 3678), Parrinello–Rahman
τ_P = 5 ps (3695), C-rescale τ_P = 5 ps (3260, 3265, 3275, 3679, 3680). Both sample the NPT
ensemble; A, B and C are ensemble averages, not fluctuation quantities.

## Reading rule (fixed before the result; 2026-12-08)
### Common to A, B and C
- Frames: t from 1 ns to 20 ns, every 20 ps (951 frames per system).
- Error: block averaging over 5 consecutive blocks of equal length (3.8 ns);
  σ = standard deviation of the 5 block means / √5. For a difference d of two independent
  values, σ_c = √(σ_1² + σ_2²).
- Block of a frame at time t: b = min(floor((t − 1 ns) / 3.8 ns), 4), b = 0..4, so the
  frame at t = 20 ns joins the last block (190, 190, 190, 190, 191 frames); clarification
  before any output (owner's ok, 2026-12-08).
- σ uses the sample standard deviation of the 5 block means (n − 1 in the denominator);
  clarification before any output (owner's ok, 2026-12-08).
- Outcome of a directional comparison: yes if d is beyond 2σ_c in the hypothesised
  direction; no if beyond 2σ_c in the opposite direction; inconclusive if |d| ≤ 2σ_c.
- A claim tested on the four mixtures at one temperature is yes if all four are yes, no if
  any is no, inconclusive otherwise. Each temperature is read separately.

### A. Per-segment intermolecular energy Δu_s
- Groups: each C16 carbon with its hydrogens is a unit; units k and 17 − k form segment
  group s = min(k, 17 − k), s = 1..8 (s = 1: the two CH3 ends; s = 8: C8 and C9). C6 is one
  group (whole molecules).
- Quantity: u_s = intermolecular Lennard-Jones energy (LJ-SR) of one unit of
  group s with all other molecules, kJ/mol per unit:
  u_s = [2 E(s,s) + Σ_{X≠s} E(s,X)] / (2 N_C16), with E the energy-group pair energies.
  Δu_s(x, T) = u_s(x, T) − u_s(x = 1.0, T).
- Implementation: `gmx mdrun -rerun` with a tpr built from a copy of the topology whose
  nrexcl excludes every intramolecular non-bonded pair (group energies are then
  intermolecular only); energygrps as above; coulombtype = Cut-off; other mdp settings as
  in the production run. The dispersion correction is not split by groups and is left out
  (limit).
- Amendment before any output of A (owner's ok, 2026-12-08, option 1): the technical test
  showed that grompp refuses these exclusions with PME (ERROR: excluded atoms up to
  2.019 nm apart, beyond the 1.7 nm cut-off). A therefore uses LJ-SR only; the rerun's
  Coulomb term (plain cut-off, needed only for grompp to accept the exclusions) is
  discarded. Size of what is left out (check, not a claim; ener.edr of job 3274, 298 K,
  x = 0.4, t ≥ 1 ns): intermolecular C16–C6 LJ-SR −15585 kJ/mol, Coul-SR +91.5 kJ/mol.
- Amendment 2 before any output of A (owner's ok, 2026-12-08, option 1 of the journal):
  energy-group sums are not exact in mixed precision (technical test, job 4579: up to
  1.8 kJ/mol on totals of about 3.3·10^4 kJ/mol). A runs on n12 with module
  `gromacs/2024.1-epyc-avx512-parallel` (the build of production job 3274); each system is
  rerun twice, with 8 and with 16 OpenMP threads. Per system, D = u_1 − u_8 per frame;
  value = mean over the 951 frames; σ by block averaging of D. d = D(x) − D(1.0) and σ_c
  come from the 16-thread reruns. Precision margin δ = the largest |d(16) − d(8)| over the
  eight comparisons (four mixtures × two temperatures). Outcome: yes if d > 2σ_c + δ, no if
  d < −(2σ_c + δ), inconclusive otherwise. Limit: δ is the spread between thread counts,
  not the absolute accumulation bias.
- Technical test before any production rerun (exempt; 10 frames of one mixture): grompp
  and mdrun accept the topology; the C16–C6 energy summed over the 8 groups equals the
  C16–C6 energy of a two-group rerun of the same frames. If mdrun refuses the exclusions
  with PME, the owner chooses the alternative before any production rerun.
- Claim A-1 (hypothesis: C6 perturbs the chain ends most): d = Δu_1 − Δu_8 per mixture
  and temperature; hypothesised direction d > 0 (the ends lose more interaction energy on
  mixing than the centre). Δu_s for all s is reported, descriptive only.

### B. Orientational correlation in pure C16
- Systems: x_C16 = 1.0 at 298 K (3265) and 370 K (3695).
- e_i: unit vector from C1 to C16 (local atoms 1 → 47) of molecule i, molecules made whole
  across periodic boundaries. r_ij: minimum-image distance between the centres of mass of
  molecules i and j.
- P2(r) = ⟨(3 (e_i·e_j)² − 1) / 2⟩ over pairs with r_ij in the bin; bins of 0.05 nm from
  0 to 2.5 nm; reported as a curve, descriptive only.
- Scalar S: mean of (3 (e_i·e_j)² − 1) / 2 over all pairs with r_ij < 1.0 nm.
- Claim B-1 (hypothesis: the orientational order weakens with temperature):
  d = S(298 K) − S(370 K); hypothesised direction d > 0.

### C. Trans/gauche populations of the C16 backbone
- Dihedrals: the 13 backbone dihedrals C_j–C_(j+1)–C_(j+2)–C_(j+3), j = 1..13, folded into
  7 classes m = min(j, 14 − j).
- trans if |φ| > 120° (φ in (−180°, 180°], trans at 180°); gauche otherwise.
- Quantities: f_trans(m) per class (descriptive) and f_trans over all 13 dihedrals, over
  all C16 molecules and frames.
- Claim C-1 (hypothesis: mixing with C6 makes C16 less extended):
  d = f_trans(x, T) − f_trans(x = 1.0, T) per mixture and temperature; hypothesised
  direction d < 0.

### Figures and descriptive tables (B-2, C-2; owner's ok, 2026-12-08)
- Fixed before any curve or profile was looked at. Nothing is compared on them; the tested
  comparisons stay A-1, B-1 and C-1.
- B: P2(r) per bin, C: f_trans(m) per class, A: Δu_s for s = 1..8 (16-thread reruns).
  Value = sum over the five blocks / count over the five blocks; σ by block averaging as
  in the common section (A: σ_c of the difference, as in `report_a.py`). B: a bin with no
  pair in some block is left out.
- Inputs: the registered results only (`results/abc-{a,b,c}/`); code
  `src/abc/plot_abc.py`; tables and figures registered in `results/abc-figs/`.
- Checks: S from the curve bins below 1.0 nm equals S of B-1; f_trans from the class sums
  equals f_trans of C-1; Δu_1 − Δu_8 equals d of A-1.

## How to run
- Code in `src/abc/`. Python in the conda env `analysis` on neumann (MDAnalysis 2.10.0,
  numpy 2.4.6), activated explicitly.
- Run dirs `runs/abc/{A,B,C}/<T>_c_XX/`; each records `git rev-parse HEAD` and refuses a
  dirty tree.
- B and C: interactive on the headnode (`src/abc/run_bc.sh`).
- A (amendment 2): `a_prepare.py` on the headnode; the GROMACS part (trjconv, grompp,
  two reruns) as one Slurm job on n12 with module `gromacs/2024.1-epyc-avx512-parallel`
  (compute nodes have no git); energies and report on the headnode.

## Results
- Registered in `results/abc-a/`, `results/abc-b/`, `results/abc-c/`; the B and C table is
  `report_bc.txt` in both, printed by `python src/abc/report_bc.py runs/abc` (env
  `analysis`, commit `31b3466`); the A table is `report_a.txt`, printed by
  `python src/abc/report_a.py runs/abc/A` (env `analysis`, commit `d3b17ec`).
- Jobs: B and C none (interactive on the headnode). A: technical tests 4578, 4579 and
  production 4580 (n12); cost in `results/cost_ledger_neumann.csv`.
