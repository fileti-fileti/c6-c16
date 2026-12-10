# Claims

A number that is not here is not stated. Status: final, provisional or pending; add
"negative" when the result went against the hypothesis. The rule is fixed before the
result and never changed afterwards; a changed rule makes a new claim.

```
### ID-1. <the claim, as a question or a statement> (status)
- Rule, fixed before the result: ...
- Numbers: copied from the registered files or from a report script run on them, never from memory
- Reading: what the rule says the numbers mean
- Limits: seeds, sizes, what was not tested
- Evidence: results/<name>/ and the command that prints the table
- Method: link to the doc section. Jobs: IDs. Cost: from the ledger
```

### A-1. Mixing with C6 changes the intermolecular LJ energy of the C16 chain ends more than that of the chain centre (final)
- Rule, fixed before the result: `docs/md-abc.md`, A: d = Δu_1 − Δu_8 per mixture and
  temperature, Δu_s from LJ-SR only; yes if d > 2σ_c + δ, no if d < −(2σ_c + δ), else
  inconclusive, with δ the precision margin from reruns at 8 and 16 OpenMP threads (both
  amendments before any output of A, owner's ok 2026-12-08); per temperature yes if all
  four mixtures yes, no if any no.
- Numbers (`results/abc-a/report_a.txt`, 16-thread reruns, kJ/mol per unit), d and
  2σ_c + δ for x_C16 = 0.2 / 0.4 / 0.6 / 0.8:
  - 298 K (D(1.0) = u_1 − u_8 = −4.08643 ± 0.00477): 0.31004 (0.01659) yes; 0.19921
    (0.01709) yes; 0.10295 (0.01578) yes; 0.04039 (0.01037) yes.
  - 370 K (D(1.0) = −3.62800 ± 0.00369): 0.44959 (0.01711) yes; 0.27171 (0.01661) yes;
    0.14688 (0.01064) yes; 0.06297 (0.00823) yes.
  - δ prints as 0.00000 (below 5·10⁻⁶ kJ/mol): the 8-thread d agree with the 16-thread d
    to every printed digit.
- Reading: yes at 298 K and at 370 K. Descriptive (same report): Δu_s > 0 for every s and
  every mixture, largest at s = 1 in every mixture.
- Limits: one trajectory per system; LJ-SR only (Coulomb and dispersion correction left
  out); mixed-precision energy groups (δ covers the thread-count spread only); L-OPLS-AA.
  d compares absolute energies per unit; CH3 units already interact more strongly than CH2
  units in pure C16 (D(1.0) < 0), so d > 0 does not by itself mean that the ends are
  perturbed more than the centre in relative terms (owner informed, 2026-12-08).
- Evidence: `results/abc-a/` (per-system `a_us_nt{8,16}.json`, `report_a.txt`,
  `slurm-4580.out`); table printed by `python src/abc/report_a.py runs/abc/A` (env
  `analysis`, commit `d3b17ec`; systems prepared at `353f33c`). Δu_s ± σ_c table and
  figure: `results/abc-figs/figs/table_a.csv`, `fig_a.svg` (check: Δu_1 − Δu_8 equals d in all
  eight comparisons).
- Method: `docs/md-abc.md` (A). Jobs: legacy 3260, 3270, 3274, 3275, 3265, 3677–3680,
  3695; reruns on n12: 4578 (failed test), 4579 (test), 4580 (production). Cost: 2.1556
  core-hours over the three (`results/cost_ledger_neumann.csv`).

### B-1. In pure C16, the orientational correlation between neighbouring molecules is weaker at 370 K than at 298 K (final)
- Rule, fixed before the result: `docs/md-abc.md`, B: d = S(298 K) − S(370 K), S over
  pairs with r_COM < 1.0 nm; yes if d > 2σ_c, no if d < −2σ_c, else inconclusive.
- Numbers (`results/abc-b/report_bc.txt`): S(298 K) = 0.10779 ± 0.00336,
  S(370 K) = 0.07062 ± 0.00060; d = 0.03717, 2σ_c = 0.00683.
- Reading: yes (d > 2σ_c).
- Limits: one trajectory per temperature; end-to-end vector only.
- Evidence: `results/abc-b/` (per-system `b_p2.json` and `report_bc.txt`); table printed by
  `python src/abc/report_bc.py runs/abc` (env `analysis`, commit `31b3466`).
- Method: `docs/md-abc.md` (B). Jobs: legacy 3265, 3695. Cost: interactive on the
  headnode, no new jobs.

### B-2. P2(r) of the C16 end-to-end vectors in pure C16, 298 K and 370 K (final)
- Rule, fixed before the curves were looked at: descriptive, no comparison
  (`docs/md-abc.md`, Figures and descriptive tables; owner's ok 2026-12-08). The tested
  comparison is B-1.
- Numbers: `results/abc-figs/figs/table_b.csv` (P2 ± σ and pair count per 0.05 nm bin; bins
  empty in some block left out); figure `fig_b.svg`. Check: S from the bins below 1.0 nm
  equals S of B-1 at both temperatures (`checks.txt`).
- Reading: descriptive only; no comparison is read from the curves (B-1 is the test).
- Limits: as B-1; bins of 0.05 nm, σ per bin from five blocks.
- Evidence: `results/abc-figs/`, printed by `python src/abc/plot_abc.py results
  runs/abc/figs` (env `analysis`, commit `5849b55`).
- Method: `docs/md-abc.md` (B; Figures and descriptive tables). Jobs: legacy 3265, 3695.
  Cost: interactive on the headnode, no new jobs.

### C-1. Mixing with C6 lowers the trans fraction of the C16 backbone (final)
- Rule, fixed before the result: `docs/md-abc.md`, C: d = f_trans(mixture) − f_trans(pure),
  yes if d < −2σ_c; per temperature yes if all four mixtures yes, no if any no.
- Numbers (`results/abc-c/report_bc.txt`), d and 2σ_c for x_C16 = 0.2 / 0.4 / 0.6 / 0.8:
  - 298 K (f_trans pure = 0.64306 ± 0.00038): −0.00959 (0.00329) yes; −0.00724 (0.00275)
    yes; −0.00389 (0.00151) yes; −0.00111 (0.00170) inconclusive.
  - 370 K (f_trans pure = 0.60666 ± 0.00031): −0.00255 (0.00122) yes; −0.00257 (0.00100)
    yes; −0.00164 (0.00069) yes; −0.00086 (0.00075) yes.
- Reading: yes at 370 K; inconclusive at 298 K (x_C16 = 0.8 inconclusive, none no). The
  largest |d| is 0.00959 (298 K, x_C16 = 0.2).
- Limits: one trajectory per system; trans/gauche cut at |φ| = 120°.
- Evidence: `results/abc-c/` (per-system `c_dihedrals.json` and `report_bc.txt`); table
  printed by `python src/abc/report_bc.py runs/abc` (env `analysis`, commit `31b3466`).
- Method: `docs/md-abc.md` (C). Jobs: legacy 3260, 3270, 3274, 3275, 3265, 3677–3680,
  3695. Cost: interactive on the headnode, no new jobs.

### C-2. Trans fraction per backbone dihedral class of C16, pure and mixtures, 298 K and 370 K (final)
- Rule, fixed before the profiles were looked at: descriptive, no comparison
  (`docs/md-abc.md`, Figures and descriptive tables; owner's ok 2026-12-08). The tested
  comparison is C-1.
- Numbers: `results/abc-figs/figs/table_c.csv` (f_trans(m) ± σ, m = 1..7, every system);
  figure `fig_c.svg`. Check: f_trans from the class sums equals f_trans of C-1 in all ten
  systems (`checks.txt`).
- Reading: descriptive only; no comparison is read from the profiles (C-1 is the test).
- Limits: as C-1; classes m = min(j, 14 − j) fold the two halves of the chain.
- Evidence: `results/abc-figs/`, printed by `python src/abc/plot_abc.py results
  runs/abc/figs` (env `analysis`, commit `5849b55`).
- Method: `docs/md-abc.md` (C; Figures and descriptive tables). Jobs: legacy 3260, 3270,
  3274, 3275, 3265, 3677–3680, 3695. Cost: interactive on the headnode, no new jobs.

### HV-1. H^E, V^E and box statistics of the model, 298 K and 370 K, with block σ (pending)
- Rule, fixed before the result: descriptive, no comparison (`docs/md-hv.md`, Claims;
  owner's ok 2026-12-10). h = (U_pot + p_ref·V)/N and v from the production `ener.edr`,
  t = 1–20 ns, σ from 5 blocks; H^E, V^E with σ² = σ_mix² + x_C6²σ_C6² + x_C16²σ_C16²;
  δ_P at 370 K (pure C6 at 6 bar).
- Numbers: none yet.
- Method: `docs/md-hv.md`. Jobs: legacy 3260, 3265, 3270, 3271, 3274, 3275, 3677–3680,
  3694, 3695. Cost: interactive on the headnode, no new jobs.

### HV-2. Sign of H^E and V^E per mixture and temperature (pending)
- Rule, fixed before the result: `docs/md-hv.md`, Claims: m = 2σ + δ_P; positive if the
  value > m, negative if < −m, indistinguishable from zero otherwise; each (quantity, x, T)
  read separately (owner's ok 2026-12-10).
- Numbers: none yet.
- Method: `docs/md-hv.md`. Jobs: as HV-1.

### HV-3. The MD values of H^E and V^E printed in manuscript v22 agree with the recomputed ones (pending)
- Rule, fixed before the result: `docs/md-hv.md`, Claims: d = new − v22; agrees if
  |d| ≤ 2σ + δ_P, differs otherwise (owner's ok 2026-12-10). v22 values transcribed into
  `docs/md-hv.md` before the run (TODO(owner): v22 file in `data/manuscript/`).
- Numbers: none yet.
- Method: `docs/md-hv.md`. Jobs: as HV-1.
