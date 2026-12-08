# Glossary

One line per term.

- **A, B, C**: the three post-processing analyses of `docs/md-abc.md`: per-segment
  intermolecular energy Δu_s, orientational correlation P2(r) and S, trans fraction f_trans.
- **ADR**: Architecture Decision Record, `docs/decisions/NNNN-*.md`; never edited once accepted, only superseded.
- **Bare repo**: a git repo with no working tree; `origin` of the neumann repos created before ADR-0012.
- **Claim**: a statement in `docs/claims.md` with a reading rule fixed before the result.
- **CMO**: correlated molecular orientations, the short-range orientational order of pure
  long-chain n-alkanes that the manuscript invokes for H^E.
- **c_XX**: legacy system dir, XX = 100·x_C16 (c_00 pure C6, c_100 pure C16).
- **Deploy key**: an ssh key with access to one GitHub repo only; one per (repo, machine) (ADR-0012).
- **H^E, V^E**: excess molar enthalpy and volume of mixing.
- **L-OPLS-AA**: OPLS-AA reparameterized for long hydrocarbons (Siu, Pluhackova, Böckmann
  2012); the force field of every trajectory here.
- **Ledger**: `results/cost_ledger_<machine>.csv`, one row per ended job.
- **Reading rule**: method (quantity, analysis parameters, error) and, for a comparison, when
  a difference counts (yes/no/inconclusive), fixed before the output is analysed (ADR-0017).
- **Registered result**: verbatim copy under `results/<name>/` with `PROVENANCE.json` checksums.
- **Status block**: the part of `CLAUDE.md` between the STATUS markers; current state only.
- **Teach-back**: the owner explains a research decision in their own words before it is
  adopted. Dropped by ADR-0017.
