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
  temperature, Δu_s from LJ-SR only (amended before any output of A, owner's ok
  2026-12-08), yes if d > 2σ_c; per temperature yes if all four mixtures yes, no if any no.
- Numbers: none yet. Reading: none yet.
- Limits: one trajectory per system; LJ-SR only (Coulomb and dispersion correction left
  out); L-OPLS-AA.
- Evidence: `results/abc-a/` (to come).
- Method: `docs/md-abc.md` (A). Jobs: legacy 3260, 3270, 3274, 3275, 3265, 3677–3680,
  3695. Cost: no new jobs.

### B-1. In pure C16, the orientational correlation between neighbouring molecules is weaker at 370 K than at 298 K (pending)
- Rule, fixed before the result: `docs/md-abc.md`, B: d = S(298 K) − S(370 K), S over
  pairs with r_COM < 1.0 nm; yes if d > 2σ_c, no if d < −2σ_c, else inconclusive.
- Numbers: none yet. Reading: none yet.
- Limits: one trajectory per temperature; end-to-end vector only.
- Evidence: `results/abc-b/` (to come).
- Method: `docs/md-abc.md` (B). Jobs: legacy 3265, 3695. Cost: no new jobs.

### C-1. Mixing with C6 lowers the trans fraction of the C16 backbone (pending)
- Rule, fixed before the result: `docs/md-abc.md`, C: d = f_trans(mixture) − f_trans(pure),
  yes if d < −2σ_c; per temperature yes if all four mixtures yes, no if any no.
- Numbers: none yet. Reading: none yet.
- Limits: one trajectory per system; trans/gauche cut at |φ| = 120°.
- Evidence: `results/abc-c/` (to come).
- Method: `docs/md-abc.md` (C). Jobs: legacy 3260, 3270, 3274, 3275, 3265, 3677–3680,
  3695. Cost: no new jobs.
