# B-3/B-4: orientational correlation of C16 in the mixtures

## Question
João's update of the manuscript (`data/manuscript/manuscript_v22_tracked_PCSAFT_update_JC.docx`,
sha256 d1c5306f00ab149a…, received 2026-12-12) states in §4.4, abstract and introduction that
the short-range orientational correlation between hexadecane chains weakens on dilution
with hexane, with S and P₂(r) values for the eight mixtures computed by his team with our
`src/abc/b_p2.py`. We had computed them only for pure C16 (B-1, B-2). Two questions:
- B-3: does mixing with C6 lower S between C16 molecules, at 298 K and at 370 K, and is the
  lowering at x_C16 = 0.2 larger at 298 K than at 370 K?
- B-4: do the values and statements printed in his §4.1 (element 74) and §4.4 (element
  101) agree with the recomputed ones?

Decision (owner, 2026-12-12): verify before v26 states them ("Verificar antes (B-3)").

## Design
- Data (read-only, ADR-0008): the ten runs of `docs/md-abc.md` (Data table), x_C16 = 0.2,
  0.4, 0.6, 0.8, 1.0 at 298 K and 370 K.
- Code: `src/abc/b_p2.py` unchanged since `31b3466` (the commit of B-1/B-2); every
  parameter as in `docs/md-abc.md`, B: e_i from C1 to C16, r_ij between centres of mass of
  whole molecules, bins of 0.05 nm up to 2.5 nm, S over pairs with r_ij < 1.0 nm. In the
  mixtures only C16–C16 pairs enter (the script selects the C16 residues only).
- Frames and error: as `docs/md-abc.md`, "Common to A, B and C" (1–20 ns every 20 ps, 951
  frames; five blocks of 3.8 ns; σ = sample sd of the block means / √5; σ_c = √(σ₁² + σ₂²)).
- Fair comparison: as `docs/md-abc.md` (same force field, length, analysis parameters; the
  barostat difference between jobs is the accepted deviation recorded there).
- Pure C16 is rerun too; check: its `b_p2.json` data equal those registered in
  `results/abc-b/` (B-1).

## Reading rule (fixed before the result; 2026-12-12)
### B-3 (directional; outcome rule of `docs/md-abc.md`, common section)
- (a) Per temperature T and mixture x: d(x) = S(1.0) − S(x); hypothesised direction d > 0;
  yes / no / inconclusive at 2σ_c. The claim at one temperature is yes if all four mixtures
  are yes, no if any is no, inconclusive otherwise. Each temperature is read separately.
- (b) D = d_298K(0.2) − d_370K(0.2), σ_D = √ of the sum of the four σ²; hypothesised
  direction D > 0; yes / no / inconclusive at 2σ_D.
- P₂(r) per bin for all ten systems is descriptive only (as B-2): value = sum over the five
  blocks / count over the five blocks, σ by block averaging; a bin with no pair in some
  block is left out.

### B-4 (agreement with the printed values)
Printed values transcribed into `src/abc/b4_jc_printed.csv` before the run.
- A number printed with k decimals agrees if the recomputed value, rounded half up to k
  decimals, equals it (means and σ alike).
- "about N" (pairs per frame with r < 1.0 nm = total S count / 951): agrees if the
  recomputed value, rounded half up to the significant digits of N (trailing zeros of an
  integer are not significant), equals N.
- First maximum of P₂(r): the kept bin with the largest value (global maximum, no peak
  check). Its value and σ follow the decimals rule; the printed position agrees if it equals
  the centre of that bin. Tested for the systems whose value is printed (x = 1.0 and 0.2
  at each T).
- "S changes by −0.032 and −0.011 between x_C16 = 1 and 0.2": S(0.2) − S(1.0), decimals
  rule.
- "S decreases monotonically with the hexane content at both temperatures": agrees if
  S(0.2) < S(0.4) < S(0.6) < S(0.8) < S(1.0) in the means, at each T.
- "The decrease relative to the pure liquid exceeds 2σ_c at every composition except
  x_C16 = 0.8 at 298 K, where it is within the uncertainty": agrees if B-3(a) gives yes
  for the seven other mixtures and inconclusive for x = 0.8 at 298 K.
- "|P₂(r)| is below 0.01 beyond 1.2 nm in all the systems": agrees if every kept bin with
  lower edge ≥ 1.2 nm, in all ten systems, has |P₂| < 0.01 (point values).
- "The effect is larger at 298 K than at 370 K": agrees if B-3(b) is yes.
- Overall: yes if every item agrees, no if any differs; the items that differ are listed.

### Claims
`docs/claims.md` B-3 and B-4 (pending).

## How to run
- Interactive on the headnode, env `analysis` activated by the script; clean tree, the
  commit is recorded in every `b_p2.json`:
  `setsid nohup src/abc/run_b3.sh ~/aveiro/murilo > logs/run_b3_<stamp>.log 2>&1 < /dev/null &`
- Outputs: `runs/abc/B3/<T>_c_XX/b_p2.json`. Report:
  `python src/abc/report_b3.py runs/abc/B3 results/abc-b/B src/abc/b4_jc_printed.csv`.

## Results
- Registered in `results/abc-b3/` (2026-12-12); readings in `docs/claims.md` B-3, B-4.
