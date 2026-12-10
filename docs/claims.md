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

### HV-1. H^E, V^E and box statistics of the model, 298 K and 370 K, with block σ (final)
- Rule, fixed before the result: descriptive, no comparison (`docs/md-hv.md`, Claims;
  owner's ok 2026-12-10). h = (U_pot + p_ref·V)/N and v from the production `ener.edr`,
  t = 1–20 ns, σ from 5 blocks; H^E, V^E with σ² = σ_mix² + x_C6²σ_C6² + x_C16²σ_C16²;
  δ_P at 370 K (pure C6 at 6 bar).
- Numbers (`results/hv/report_hv.txt`), x_C16 = 0.2000 / 0.4006 / 0.5993 / 0.7992:
  - H^E (kJ/mol), 298 K: 0.11008 ± 0.01188; 0.28579 ± 0.02300; 0.09036 ± 0.02889;
    0.01901 ± 0.04674. 370 K: −0.15461 ± 0.02033; −0.15836 ± 0.02326; −0.20212 ± 0.03597;
    −0.16746 ± 0.03979; δ_P 0.09709, 0.07274, 0.04863, 0.02437.
  - V^E (cm³/mol), 298 K: −0.63346 ± 0.01816; −0.48526 ± 0.02723; −0.68132 ± 0.04873;
    −0.43511 ± 0.07474. 370 K: −2.06456 ± 0.06965; −2.48519 ± 0.05280; −2.18146 ± 0.09270;
    −1.36112 ± 0.09103; δ_P 0.82249, 0.61625, 0.41197, 0.20645.
  - 370 K pure C6, 6 → 1 bar: κ_T = 1.3597e-03 1/bar, α_P = 7.0407e-03 1/K,
    Δv = 1.02812 cm³/mol, Δh = 0.12136 kJ/mol.
  - Per system ρ, ⟨L⟩, v and h ± σ: the HV-1 table of the same report.
- Reading: descriptive only; the tested readings are HV-2 and HV-3.
- Limits: one trajectory per system; σ covers the statistics of that trajectory only, and
  at 298 K the profiles are not smooth in x at the level of several σ (see HV-2); L-OPLS-AA;
  the 370 K pure-C6 reference is at 6 bar and δ_P is likely overestimated (see HV-3).
- Evidence: `results/hv/` (per-system `hv.json`, `checks.txt`, `report_hv.txt`,
  `diag_hv.txt`); table printed by `python src/hv/report_hv.py results/hv
  src/hv/v22_reference.csv` (env `analysis`; `hv.json` written at `f4e43b9`, registered at
  `01eb4ef`; regenerated from the registered files, identical).
- Method: `docs/md-hv.md`. Jobs: legacy 3260, 3265, 3270, 3271, 3274, 3275, 3677–3680,
  3694, 3695. Cost: interactive on the headnode, no new jobs.

### HV-2. Sign of H^E and V^E per mixture and temperature (provisional)
- Rule, fixed before the result: `docs/md-hv.md`, Claims: m = 2σ + δ_P; positive if the
  value > m, negative if < −m, indistinguishable from zero otherwise; each (quantity, x, T)
  read separately (owner's ok 2026-12-10).
- Numbers (`results/hv/report_hv.txt`), m for x_C16 = 0.2 / 0.4 / 0.6 / 0.8 (values in HV-1):
  - H^E 298 K: 0.02377 positive; 0.04601 positive; 0.05779 positive; 0.09349
    indistinguishable from zero. H^E 370 K: 0.13775, 0.11926, 0.12058, 0.10395, all negative.
  - V^E 298 K: 0.03632, 0.05446, 0.09746, 0.14948, all negative. V^E 370 K: 0.96179,
    0.72184, 0.59737, 0.38850, all negative.
- Reading: H^E positive at 298 K for x_C16 = 0.2, 0.4 and 0.6, indistinguishable from zero
  at 0.8; H^E negative at 370 K in all four mixtures; V^E negative in all eight. The 370 K
  readings hold for any δ_P between 0 and the computed one (|value| > 2σ in all eight).
- Status provisional (owner, 2026-12-10): σ covers the statistics of one trajectory only,
  and the checks in `results/hv/diag_hv.txt` (not claims) show offsets between systems
  larger than σ: at 298 K H^E is 0.28579 at x = 0.4 against 0.09036 at x = 0.6, and V^E
  alternates (−0.63346, −0.48526, −0.68132, −0.43511). The NPT volume fluctuations group
  by barostat: at 298 K κ_T = 2.508e-04 to 3.133e-04 1/bar in the Parrinello–Rahman runs
  (x_C16 = 0, 0.2, 0.4) against 9.703e-05 to 1.125e-04 1/bar in the C-rescale runs
  (0.6, 0.8, 1.0); at 370 K pure C16 (Parrinello–Rahman, 3.532e-04) is above the
  C-rescale mixtures 0.6 and 0.8 (2.217e-04, 1.888e-04). Cause not established (barostat
  or slow C16 relaxation at 298 K are candidates); the 298 K readings are the ones at risk.
- Limits: as HV-1.
- Evidence: as HV-1; checks printed by `python src/hv/diag_hv.py runs/hv` (commit
  `01eb4ef`; needs the `md.log` links of `runs/hv`).
- Method: `docs/md-hv.md`. Jobs: as HV-1.

### HV-3. The MD values of H^E and V^E printed in manuscript v22 agree with the recomputed ones (provisional)
- Rule, fixed before the result: `docs/md-hv.md`, Claims: d = new − v22; agrees if
  |d| ≤ 2σ + δ_P, differs otherwise (owner's ok 2026-12-10). v22 values transcribed into
  `docs/md-hv.md` and `src/hv/v22_reference.csv` before the run (`f4e43b9`).
- Numbers (`results/hv/report_hv.txt`), new / v22 as printed / d / m:
  - H^E 298 K: x = 0.2: 0.11008 / +0.030 / 0.08008 / 0.02377 differs; x = 0.4: 0.28579 /
    +0.089 / 0.19679 / 0.04601 differs; x = 0.6: 0.09036 / +0.112 / −0.02164 / 0.05779 agrees.
  - H^E 370 K: x = 0.4: −0.15836 / −0.23 / 0.07164 / 0.11926 agrees; x = 0.6: −0.20212 /
    −0.23 / 0.02788 / 0.12058 agrees.
  - V^E 298 K: most negative (x = 0.6): −0.68132 / −0.57 / −0.11132 / 0.09746 differs;
    least negative (x = 0.8): −0.43511 / −0.35 / −0.08511 / 0.14948 agrees.
  - V^E 370 K: x = 0.4: −2.48519 / −2.4 / −0.08519 / 0.72184 agrees.
- Reading: 3 of the 8 v22 values differ (H^E at 298 K, x = 0.2 and 0.4; the most negative
  V^E at 298 K); 5 agree.
- Status provisional (owner, 2026-12-10): as HV-2. In addition, δ_P comes from the
  fluctuations of the Parrinello–Rahman run 3694 and is likely overestimated (check:
  α_P = 7.041e-03 1/K by fluctuation against 1.933e-03 1/K by finite difference between
  298 and 370 K for pure C6); the 370 K x = 0.4 H^E "agrees" holds only through δ_P
  (d = 0.07164 > 2σ = 0.04652).
- Limits: as HV-1; v22 prints 2–3 significant digits and the rule has no rounding term;
  v22's statement that the 298 K maximum is at x_C16 = 0.6 is not a value and is not tested.
- Evidence: as HV-1 and HV-2.
- Method: `docs/md-hv.md`. Jobs: as HV-1.

### RDF-1. First-peak height and position of g(r) between hexane carbons and the C16 carbons C1, C2, C4, C6, C8, x_C16 = 0.2–0.8, 298 K and 370 K; is the first peak higher for C1 and C2 than for C4, C6, C8? (pending)
- Rule, fixed before the result: `docs/md-rdf.md`, Reading rule (owner's ok 2026-12-10):
  g_peak = the largest g over all bins (first bin on ties), r_peak its r; a file with a
  local maximum g > 1 at r < r_peak gets no value and is listed. Per (x, T): gap =
  min(g_peak C1, C2) − max(g_peak C4, C6, C8), δ_sym = max over k = 2, 4, 6 of
  |g_peak(C_k) − g_peak(C_(17−k))| (unrounded); "resolved" if gap > δ_sym, "not resolved"
  if 0 < gap ≤ δ_sym, "reversed" if gap ≤ 0. The v24 §4.3 statement ("at both
  temperatures and all compositions") holds only if all eight are resolved; otherwise the
  text is changed to what the table shows. No 298 K vs 370 K comparison is read.
- Numbers: pending (`results/rdf/`).
- Reading: pending.
- Limits: one average per file, no σ (δ_sym is a noise indicator, not a σ); site–site
  g(r) (six hexane carbons – one C16 carbon), not hexane centre of mass; windows 10–20 ns
  at 298 K and 1–20 ns at 370 K; files made by the coauthors (`legacy-rdf`, ADR-0008); one
  trajectory per system; the curves of v22 Figure 3 (x_C16 = 0.60) were seen as an image
  before the rule was fixed.
- Evidence: `results/rdf/`; table printed by `python3 src/rdf/rdf_peaks.py
  results/legacy-rdf runs/rdf`.
- Method: `docs/md-rdf.md`. Jobs: none new. Cost: interactive on the headnode.

### RDF-2. The RDF first-peak heights printed in manuscripts v14 and v22 for x_C16 = 0.60 agree with the files (pending)
- Rule, fixed before the result: `docs/md-rdf.md`, Reading rule (owner's ok 2026-12-10):
  peak as RDF-1; a printed value agrees if the file value, rounded half up to the printed
  number of decimals, equals it or lies inside the printed range. Printed values: v14
  C1 1.25–1.30, C8 1.15–1.20 (read as 298 K); v22 298 K C2 1.42, C1 1.32, C4, C6, C8 1.2
  each; v22 370 K C2 1.33, C1 1.27, C4, C6, C8 within 1.13–1.16. Per version: yes if every
  value agrees, no otherwise, inconclusive if a needed file fails the peak check.
- Numbers: pending (`results/rdf/`).
- Reading: pending.
- Limits: as RDF-1; the v22 values were read by others from the same files; the v14
  temperature is inferred, not printed; the v22 shoulder (r ≈ 4.2 Å) is not tested.
- Evidence: as RDF-1.
- Method: `docs/md-rdf.md`. Jobs: none new. Cost: interactive on the headnode.
