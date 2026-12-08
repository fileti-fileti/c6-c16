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

### A-1. Mixing with C6 changes the intermolecular LJ energy of the C16 chain ends more than that of the chain centre (pending)
- Rule, fixed before the result: `docs/md-abc.md`, A: d = Δu_1 − Δu_8 per mixture and
  temperature, Δu_s from LJ-SR only; yes if d > 2σ_c + δ, no if d < −(2σ_c + δ), else
  inconclusive, with δ the precision margin from reruns at 8 and 16 OpenMP threads (both
  amendments before any output of A, owner's ok 2026-12-08); per temperature yes if all
  four mixtures yes, no if any no.
- Numbers: none yet. Reading: none yet.
- Limits: one trajectory per system; LJ-SR only (Coulomb and dispersion correction left
  out); mixed-precision energy groups (δ covers the thread-count spread only); L-OPLS-AA.
- Evidence: `results/abc-a/` (to come).
- Method: `docs/md-abc.md` (A). Jobs: legacy 3260, 3270, 3274, 3275, 3265, 3677–3680,
  3695. Cost: no new jobs.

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
