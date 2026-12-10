# MD excess enthalpy and volume (H^E, V^E) from the production energy files

Status: reading rule fixed 2026-12-10 (owner: "ok. aprovo." to the proposal in chat). No
output of this analysis had been produced or seen when it was fixed. The values of the old
method (manuscript tables; `~/aveiro/murilo/MD_excess_properties.csv`) were known before:
they are the comparison target of HV-3, not output of this analysis.

Scope: reverses the 2026-12-08 scope ("no recomputation of H^E/V^E") for H^E and V^E only,
because the corresponding author asked for them with uncertainties (v22, journal
2026-12-10); owner's ok, 2026-12-10.

## Question
What are H^E and V^E of the L-OPLS-AA model, with uncertainties, at 298 K and 370 K, when
computed from the full potential energy of the production runs? Are they distinguishable
from zero, and do the values printed in manuscript v22 agree with them?

Why recompute: the manuscript's H^E was obtained as H^E ≈ ΔU_inter (energy-group sums of
LJ-SR, Coul-SR, LJ-14 and Coul-14 from a rerun; owner's notes, `data/manuscript/
md_context_chat.md` §5). That leaves out the PV term, the bonded terms, the PME
reciprocal-space energy and the dispersion correction, so it is not the H^E of the model;
the bonded (dihedral) energy changes on mixing (claim C-1). The production `ener.edr`
holds the full potential energy.

## Design
### Data (read-only, ADR-0008)
`~/aveiro/murilo/<T>/c_XX/<job>/`: `ener.edr` (production, every 1 ps: nstenergy 500,
nstcalcenergy 100), production `md.log` (job 3271: `#md.log.1#`, because `md.log` was
overwritten by a failed rerun; journal 2026-12-10), `topol.top`.

| x_C16 | N_C16 / N_C6 | 298 K job | 370 K job |
|---|---|---|---|
| 0.0 | 0 / 989 | 3271 | 3694 |
| 0.2 | 159 / 636 | 3270 | 3677 |
| 0.4 | 266 / 398 | 3274 | 3678 |
| 0.6 | 341 / 228 | 3275 | 3679 |
| 0.8 | 398 / 100 | 3260 | 3680 |
| 1.0 | 442 / 0 | 3265 | 3695 |

- Model: GROMACS 2024.1, L-OPLS-AA, NPT, dt 2 fs, 10^7 production steps; rvdw 1.7 nm,
  DispCorr EnerPres (all twelve production mdp files, checked 2026-12-10).
- Reference pressure: 1 bar in every run except 370 K pure C6 (job 3694), 6 bar
  (journal 2026-12-10).

### Fair comparison
Same force field, run length, output interval and analysis parameters for every system.
Known deviations: the barostat differs between jobs (as in `docs/md-abc.md`; both
Parrinello–Rahman and C-rescale sample the NPT ensemble), and the pure-C6 reference at
370 K is at 6 bar instead of 1 bar; its effect enters the margin δ_P below.

## Reading rule (fixed before the result; 2026-12-10)
### Method
- Frames: every `ener.edr` frame with t from 1 ns to 20 ns (1 ps apart, 19001 frames).
- Error: 5 consecutive blocks of 3.8 ns; block of a frame b = min(floor((t − 1 ns) /
  3.8 ns), 4), so the frame at t = 20 ns joins the last block; σ = sample standard
  deviation (n − 1) of the 5 block means / √5. Same as `docs/md-abc.md`.
- Value of a system quantity: mean over all frames in the window.
- Per mole of molecules, N = N_C6 + N_C16 (from `topol.top`):
  - h = (U_pot + p_ref·V) / N, per frame, with U_pot the `Potential` term (kJ/mol), V the
    `Volume` term (nm³) and p_ref the reference pressure read from the production `md.log`;
    1 bar·nm³ = 0.0602214076 kJ/mol. The kinetic energy is left out: classically it is the
    same per molecule of each species at equal T, so it cancels in H^E.
  - v = V·N_A / N; 1 nm³ per molecule = 602.214076 cm³/mol.
- Excess quantities, with x_C6 = N_C6/N and x_C16 = N_C16/N of each mixture (actual
  counts, not the nominal x):
  H^E = h_mix − x_C6·h_C6 − x_C16·h_C16 and V^E = v_mix − x_C6·v_C6 − x_C16·v_C16, with
  the pure liquids at the same T. The runs are independent:
  σ² = σ_mix² + x_C6²·σ_C6² + x_C16²·σ_C16².
- 370 K pressure margin δ_P (pure C6 at 6 bar): from the same window of job 3694,
  κ_T = ⟨δV²⟩ / (k_B T ⟨V⟩) and α_P = ⟨δV δH⟩ / (k_B T² ⟨V⟩), with H = U_pot + p_ref·V
  (the kinetic energy is uncorrelated with V in NPT and is left out) and T = ref-t.
  First-order shift of pure C6 from 6 to 1 bar, Δp = −5 bar: Δv = −v_C6·κ_T·Δp and
  Δh = v_C6·(1 − T·α_P)·Δp. Per mixture: δ_P(V^E) = x_C6·|Δv|, δ_P(H^E) = x_C6·|Δh|.
  The reported values keep the 6 bar reference; δ_P only widens the margin. At 298 K,
  δ_P = 0.
- Checks before any value is computed (a system that fails is stopped and reported, never
  substituted): the `ener.edr` frames run from 0 to 20 ns, 1 ps apart, with no gap or
  repeat; within each temperature the production `md.log` files agree on ref-t, dt,
  nsteps, nstenergy, nstcalcenergy, coulombtype, rcoulomb, vdwtype, vdw-modifier, rvdw,
  DispCorr, fourierspacing, pme-order, ewald-rtol and constraints; ref-p is 1 bar except
  3694 (6 bar); N_C16 and N_C6 in `topol.top` match the table above. Clarification before
  any output (2026-12-10): GROMACS 2024 writes `vdw-type` in `md.log`, and `constraints` is
  not written there, so it is read from the job's production `grompp.mdp`.

### Claims
- HV-1 (descriptive): per system ρ (`Density`), ⟨L⟩ (`Box-X`), v and h ± σ; per mixture
  and temperature H^E and V^E ± σ, with δ_P at 370 K. Covers the box statistics the
  corresponding author asked for. Nothing is compared on it.
- HV-2 (sign of H^E and V^E): for each quantity, mixture and temperature, with
  m = 2σ + δ_P: positive if the value > m, negative if the value < −m, indistinguishable
  from zero otherwise. Each (quantity, x, T) is read separately; no aggregate.
- HV-3 (agreement with v22): for each MD value of H^E and V^E printed in manuscript v22,
  d = new − v22 (v22 has no σ): agrees if |d| ≤ 2σ + δ_P, differs otherwise.

### Reference values of HV-3 (v22)
Transcribed 2026-12-10, before the HV run, from `data/manuscript/manuscript_v22_tracked.docx`
(put there by the owner), §4.2, paragraphs "At 298 K, the MD simulations reproduce..." (H^E)
and "At 298 K, MD gives V^E values..." (V^E). No tracked change touches these numbers. They
are this project's MD numbers (ADR-0101). Machine-readable copy: `src/hv/v22_reference.csv`.

| T | x_C16 | quantity | v22 text | compared with |
|---|---|---|---|---|
| 298 K | 0.2 | H^E | "+0.030 ... kJ mol⁻¹ at x_C16 = 0.2" | H^E(0.2) |
| 298 K | 0.4 | H^E | "+0.089 kJ mol⁻¹ at x_C16 = ... 0.4" | H^E(0.4) |
| 298 K | 0.6 | H^E | "a maximum of +0.112 kJ mol⁻¹ at x_C16 = 0.6" | H^E(0.6) |
| 370 K | 0.4–0.6 | H^E | "approximately −0.23 kJ mol⁻¹ near x_C16 = 0.4–0.6" | H^E(0.4) and H^E(0.6) |
| 298 K | not named | V^E | "approximately −0.35 to −0.57 cm³ mol⁻¹" | −0.57: most negative new V^E of the four mixtures; −0.35: least negative |
| 370 K | 0.4 | V^E | "reaching approximately −2.4 cm³ mol⁻¹ near x_C16 = 0.4" | V^E(0.4) |

- Not compared: "about five times more negative" (a ratio, not a value of V^E) and the
  sign statements (tested by HV-2).
- For an endpoint of the 298 K V^E range, σ and δ_P are those of the mixture where the
  extreme falls.
- Limit (the rule has no rounding term and is not changed): v22 prints 2–3 significant
  digits; the report prints each v22 value as printed, so a "differs" within the printed
  precision can be seen.

## How to run
- Code in `src/hv/`. Python in the conda env `analysis` on neumann (`pyedr` 0.8.0,
  numpy), activated explicitly. Interactive on the headnode (twelve files of about 15 MB);
  no job.
- Run dirs `runs/hv/<T>_c_XX/`, inputs opened through symlinks; each output records
  `git rev-parse HEAD` and the run refuses a dirty tree.
- `src/hv/run_hv.sh ~/aveiro/murilo check` runs the checks only (`runs/hv/checks.txt`, no
  value computed); `src/hv/run_hv.sh ~/aveiro/murilo all [<v22 csv>]` adds the extraction
  (`hv_extract.py`, one `hv.json` per system) and the report (`runs/hv/report_hv.txt`).
- Tests: `/home/eudes/miniforge3/envs/analysis/bin/python -m unittest discover -s src/hv -p
  'test_*.py'` (synthetic cases; units checked against an independent SI route).

## Results
- Registered in `results/hv/` (15 files: per-system `hv.json`, `checks.txt`,
  `report_hv.txt`, `diag_hv.txt`; registered at `01eb4ef`); table printed by
  `python src/hv/report_hv.py results/hv src/hv/v22_reference.csv` (env `analysis`);
  checks by `python src/hv/diag_hv.py runs/hv`. Claims HV-1 (final), HV-2 and HV-3
  (provisional), `docs/claims.md`.
- Jobs: none (interactive on the headnode).
