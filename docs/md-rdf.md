# MD analysis RDF (first-peak heights of the existing segment RDFs)

Status: reading rule fixed 2026-12-10, before any g(r) value of the files below was read in
this project. Owner's "ok" (2026-12-10) to Table S7 with the global-maximum peak rule and the
v14 comparison, then (2026-12-10) to the additions (v22 values, δ_sym ordering test,
`legacy-rdf` with 64 files) and to the pending claims RDF-1/RDF-2. RDF-1 and RDF-2 closed
(final) 2026-12-10; RDF-3 fixed afterwards, see below. Disclosure: manuscript v22 already prints
peak heights at x_C16 = 0.60 (values read by others; tested below as RDF-2); the curves of
v22 Figure 3 (x_C16 = 0.60) have been seen as an image.

## Question
- RDF-1 (descriptive): first-peak height and position of g(r) between hexane carbons and
  the C16 carbons C1, C2, C4, C6, C8, for x_C16 = 0.2, 0.4, 0.6, 0.8 at 298 K and 370 K
  (coauthor's request 4a; SI Table S7 and Figure S1). Does the ordering "first peak higher
  for C1 and C2 than for C4, C6, C8" (v24 §4.3) hold in each system?
- RDF-2 (comparison): do the peak heights printed in v14 and v22 for x_C16 = 0.60 agree with
  the files?

## Design
### Data (read-only, ADR-0008)
`~/aveiro/murilo/<T>/c_XX/rdf_segs/` (298 K) and `rdf_segs_370K/` (370 K), files
`rdf_<group>.xvg`; index `~/aveiro/murilo/<T>/c_XX/rdf_segments*.ndx`. Registered verbatim
as `results/legacy-rdf/` (64 xvg: groups C1_term, C2, C4, C6, C8_center, C11, C13, C15;
8 ndx). `rdf_C16_term.xvg` is not used (its group is H46, not C16).

What the files are (headers and index checked 2026-12-10, no g(r) value read):
- Command (all 72 files): `gmx rdf -ref COM_HEX -sel HDX_<group> -rmax 1.5 -bin 0.005`,
  GROMACS 2024.1, with `-b 10000` (10–20 ns) at 298 K and `-b 1000` (1–20 ns) at 370 K.
- `COM_HEX` holds the six carbon atoms of every hexane (6 N_C6 atoms; local atoms C1, C6,
  C2, C3, C4, C5 of `HEX_lopls.itp`), and no `-selrpos` is given, so the reference
  positions are atoms. g(r) is the site–site RDF between hexane carbons (all six, averaged)
  and one C16 carbon; it is **not** the RDF of the hexane centre of mass, as v14, v22 and
  v24 state.
- `HDX_C1_term`, `HDX_C2`, `HDX_C4`, `HDX_C6`, `HDX_C8_center`, `HDX_C11`, `HDX_C13`,
  `HDX_C15` hold local atoms 1, 5, 11, 17, 23, 32, 38, 44 of `HDX_lopls.itp`: carbons C1,
  C2, C4, C6, C8, C11, C13, C15, one per C16 molecule. `HDX_C16_term` holds atom 46 (H46).
- One average per file: no uncertainty. The two temperatures use different windows.

### Fair comparison
Same command, bin and r range in every file; the windows differ between temperatures, so
no comparison between 298 K and 370 K is read.

## Reading rule (fixed before the result; 2026-12-10)
- Peak: in each file, g_peak = the largest g over all bins (first bin on ties), r_peak its
  r. Check: no local maximum (g_i > g_(i−1) and g_i ≥ g_(i+1)) with g > 1 at r < r_peak.
  A file that fails the check gets no value in Table S7 and is listed; no other peak
  definition is used afterwards.
- Rounding: from the printed value, half up (`decimal.ROUND_HALF_UP`). Table S7: g_peak to
  2 decimals, r_peak in nm to 3 decimals (bin 0.005 nm).
- Symmetric-pair spread (noise indicator, not a σ): C_k and C_(17−k) are equivalent, so
  δ_sym(x, T) = max over k = 2, 4, 6 of |g_peak(C_k) − g_peak(C_(17−k))| (pairs C2/C15,
  C4/C13, C6/C11), from the unrounded values.
- RDF-1 ordering, per (x, T): gap = min(g_peak C1, C2) − max(g_peak C4, C6, C8).
  "Resolved" if gap > δ_sym; "not resolved" if 0 < gap ≤ δ_sym; "reversed" if gap ≤ 0.
  The v24 §4.3 statement ("at both temperatures and all compositions") holds only if all
  eight are resolved; otherwise the text is changed to what the table shows.
- RDF-2, per printed value at x_C16 = 0.60: agrees if the file value, rounded to the
  printed number of decimals, equals the printed value or lies inside the printed range.
  - v14 (§4.3): C1 1.25–1.30 and C8 1.15–1.20, read as 298 K values (the v14 text states
    the 370 K intensities are lower).
  - v22 (§4.3): 298 K C2 1.42, C1 1.32, C4, C6, C8 1.2 each; 370 K C2 1.33, C1 1.27, C4,
    C6, C8 within 1.13–1.16.
  - Verdict per version: yes if every value of that version agrees; no otherwise;
    inconclusive if a file needed fails the peak check. The v22 shoulder (r ≈ 4.2 Å) is
    not tested.
- Claims: `docs/claims.md` RDF-1, RDF-2 (pending).

## RDF-3: rule fixed after the RDF-1 output was seen (owner's ok 2026-12-10)
- Why: under the rule above 15 of the 64 files fail the peak check (`results/rdf/`, claim
  RDF-1): local maxima at r = 0.415–0.510 nm for C1 (shoulder and rising flank) and one or
  two bins (0.010–0.025 nm) before the global maximum for C2, C4, C6, C11; the global
  maximum lies at r = 0.510–0.545 nm in every file. The check was meant to catch a distinct
  earlier peak and has no tolerance for bin noise (agent's design error). RDF-1 and RDF-2
  are closed with that outcome.
- Rule: the reading rule above without the peak check. Every file gets g_peak and r_peak
  (global maximum, first bin on ties); Table S7 rounding, δ_sym, gap, the verdicts and the
  treatment of the v24 §4.3 statement unchanged. Local maxima before the global maximum
  are reported in words (C1 shoulder), without a value. RDF-2 is not retested.
- Not blind: the 64 global maxima were in the RDF-1 output (`results/rdf/peaks_all.csv`),
  most of them printed, before this rule was fixed; claim RDF-3 is provisional at most.
- SI Table S7 and the manuscript take their peak values from RDF-3.

## How to run
- `python3 src/rdf/rdf_peaks.py results/legacy-rdf runs/rdf` (stdlib): Table S7 csv, the
  RDF-1 and RDF-2 verdicts, `checks.txt`. Figure S1: `python src/rdf/plot_figS1.py
  results/legacy-rdf runs/rdf-figS1` (env `analysis`). Clean tree, commit recorded; interactive
  on the headnode, no job.
- RDF-3: `python3 src/rdf/rdf_peaks.py --rule rdf3 results/legacy-rdf runs/rdf3` (same
  outputs without the peak check and without the RDF-2 section).

## Results
- RDF-1, RDF-2: `results/rdf/` (commit `b4d9413`); claims RDF-1, RDF-2 (final).
- RDF-3: `results/rdf3/`; claim RDF-3.
