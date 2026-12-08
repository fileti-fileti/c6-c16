# Glossary

One line per term.

- **A, B, C**: the three post-processing analyses of `docs/md-abc.md`: per-segment
  intermolecular energy Δu_s, orientational correlation P2(r) and S, trans fraction f_trans.
- **ADR**: Architecture Decision Record, `docs/decisions/NNNN-*.md`; never edited once accepted, only superseded.
- **Bare repo**: a git repo with no working tree; `origin` of the neumann repos created before ADR-0012.
- **Block averaging**: σ = sample standard deviation (n − 1) of the means of 5 consecutive
  3.8 ns blocks, divided by √5 (`docs/md-abc.md`).
- **Claim**: a statement in `docs/claims.md` with a reading rule fixed before the result.
- **CMO**: correlated molecular orientations, the short-range orientational order of pure
  long-chain n-alkanes that the manuscript invokes for H^E.
- **c_XX**: legacy system dir, XX = 100·x_C16 (c_00 pure C6, c_100 pure C16).
- **Deploy key**: an ssh key with access to one GitHub repo only; one per (repo, machine) (ADR-0012).
- **Descriptive claim**: a claim with a method fixed in advance and no comparison read
  from it (B-2, C-2); the tested comparisons stay in other claims.
- **Dihedral class m**: C16 backbone dihedrals j and 14 − j together, m = min(j, 14 − j);
  m = 1 the terminal dihedrals, m = 7 the central one.
- **Energy group**: a GROMACS atom group whose pair energies mdrun reports separately; A
  uses s1..s8 and C6.
- **H^E, V^E**: excess molar enthalpy and volume of mixing.
- **L-OPLS-AA**: OPLS-AA reparameterized for long hydrocarbons (Siu, Pluhackova, Böckmann
  2012); the force field of every trajectory here.
- **Ledger**: `results/cost_ledger_<machine>.csv`, one row per ended job.
- **Mixed precision**: GROMACS build that computes and accumulates in single precision;
  its energy-group sums failed A's 1e-5 test (journal 2026-12-08).
- **Precision margin δ**: in A-1, the largest |d(16 threads) − d(8 threads)| over the eight
  comparisons, added to 2σ_c (`docs/md-abc.md`, A, amendment 2).
- **Reading rule**: method (quantity, analysis parameters, error) and, for a comparison, when
  a difference counts (yes/no/inconclusive), fixed before the output is analysed (ADR-0017).
- **Registered result**: verbatim copy under `results/<name>/` with `PROVENANCE.json` checksums.
- **Segment group s**: C16 units k and 17 − k together, s = min(k, 17 − k); s = 1 the two
  CH3 ends, s = 8 C8 and C9.
- **Status block**: the part of `CLAUDE.md` between the STATUS markers; current state only.
- **Teach-back**: the owner explains a research decision in their own words before it is
  adopted. Dropped by ADR-0017.
