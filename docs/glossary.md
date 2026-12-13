# Glossary

One line per term.

- **A, B, C**: the three post-processing analyses of `docs/md-abc.md`: per-segment
  intermolecular energy Δu_s, orientational correlation P2(r) and S, trans fraction f_trans.
- **ADR**: Architecture Decision Record, `docs/decisions/NNNN-*.md`; never edited once accepted, only superseded.
- **Barostat (PR, C-rescale)**: Parrinello–Rahman or C-rescale pressure coupling of a legacy
  production job (per job: journal 2026-12-10); their NPT volume fluctuations differ
  (`results/hv/diag_hv.txt`).
- **Bare repo**: a git repo with no working tree; `origin` of the neumann repos created before ADR-0012.
- **Block averaging**: σ = sample standard deviation (n − 1) of the means of 5 consecutive
  3.8 ns blocks, divided by √5 (`docs/md-abc.md`).
- **Claim**: a statement in `docs/claims.md` with a reading rule fixed before the result.
- **CMO**: correlated molecular orientations, the short-range orientational order of pure
  long-chain n-alkanes that the manuscript invokes for H^E.
- **Cn (Word comment)**: the Word comment with id n in a manuscript docx (e.g. C10, C13 of the
  JC update); not a hexadecane carbon C_k.
- **c_XX**: legacy system dir, XX = 100·x_C16 (c_00 pure C6, c_100 pure C16).
- **Deploy key**: an ssh key with access to one GitHub repo only; one per (repo, machine) (ADR-0012).
- **Descriptive claim**: a claim with a method fixed in advance and no comparison read
  from it (B-2, C-2); the tested comparisons stay in other claims.
- **Dihedral class m**: C16 backbone dihedrals j and 14 − j together, m = min(j, 14 − j);
  m = 1 the terminal dihedrals, m = 7 the central one.
- **Energy group**: a GROMACS atom group whose pair energies mdrun reports separately; A
  uses s1..s8 and C6.
- **First peak g_peak, r_peak**: the largest g(r) of a segment RDF (first bin on ties) and its
  r; RDF-3 reads it without the peak check (`docs/md-rdf.md`); SI Table S9 in v25.
- **h, v**: enthalpy (U_pot + p_ref·V) and volume per mole of molecules of one system, from
  its production `ener.edr`, t = 1–20 ns (`docs/md-hv.md`).
- **H^E, V^E**: excess molar enthalpy and volume of mixing.
- **HV**: the recomputation of H^E and V^E from the production energy files,
  `docs/md-hv.md`, claims HV-1 to HV-3.
- **Inter-energy H^E (legacy)**: the MD H^E printed in v22, ΔU of the non-bonded group
  energies from reruns with PV neglected (`~/aveiro/murilo/MD_excess_properties.csv`); not
  the same quantity as h in HV (journal 2026-12-12).
- **JC update**: João's version of v22 with his PC-SAFT and §4 edits, received 2026-12-12 as
  PDF and then docx (`data/manuscript/manuscript_v22_tracked_PCSAFT_update_JC.{pdf,docx}`);
  his §4 edits are accepted text; its pending revisions authored "Claude" (2026-12-11) are
  his Claude's, not this project's (journal 2026-12-12, v26 decisions).
- **JCn**: label of a request by the coauthor João Coutinho (JC1: v14 request for A/B/C;
  JC3: his Word comment C13 in the JC update, on H^E at x_C16 = 0.4).
- **L-OPLS-AA**: OPLS-AA reparameterized for long hydrocarbons (Siu, Pluhackova, Böckmann
  2012); the force field of every trajectory here.
- **Layout R×T, PE, npme (hv_rep)**: R MPI ranks × T OpenMP threads, PE cores per rank
  (`mpirun --map-by slot:PE`), npme separate PME ranks; the 18 replicas use 28×2, PE 2, npme 4.
- **Ledger**: `results/cost_ledger_<machine>.csv`, one row per ended job.
- **MD SI numbering (v25)**: Tables S3–S9, Figure S1, Eq. S1–S10, after the coauthors' Tables
  S1–S2 cited in the main text; MD SI headings carry no S number (owner, 2026-12-10).
- **MD SI numbering (v26)**: MD tables numbered after João's Tables S1–S5 (from S6), the MD RDF
  figure as Figure S2; his numbers untouched (owner, 2026-12-12).
- **Mixed precision**: GROMACS build that computes and accumulates in single precision;
  its energy-group sums failed A's 1e-5 test (journal 2026-12-08).
- **Ordering gap (RDF)**: min(g_peak C1, C2) − max(g_peak C4, C6, C8) in one system;
  "resolved" if it exceeds δ_sym (`docs/md-rdf.md`).
- **Peak check (RDF-1)**: a file with a local maximum g > 1 before its global maximum gets no
  value; fired on 15 of 64 files (C1 shoulder, bin noise), so RDF-3 drops it.
- **Precision margin δ**: in A-1, the largest |d(16 threads) − d(8 threads)| over the eight
  comparisons, added to 2σ_c (`docs/md-abc.md`, A, amendment 2).
- **Pressure margin δ_P**: in HV-2 and HV-3 at 370 K, x_C6 times the first-order shift of
  pure C6 from 6 to 1 bar (κ_T, α_P from its NPT fluctuations), added to 2σ (`docs/md-hv.md`).
- **Printed-value agreement (B-4)**: a printed number agrees if the recomputed value rounded
  half up to its decimals equals it; "about N" by the significant digits of N (`docs/md-b3.md`).
- **Reading rule**: method (quantity, analysis parameters, error) and, for a comparison, when
  a difference counts (yes/no/inconclusive), fixed before the output is analysed (ADR-0017).
- **Registered result**: verbatim copy under `results/<name>/` with `PROVENANCE.json` checksums.
- **Replica (hv_rep)**: one of three independent 298 K runs of a system, own Packmol box and seed, one protocol for all 18 (`docs/md-hv-rep.md`).
- **Revision author "Claude (MD, Eudes)"**: author of this project's tracked changes and
  comments from v26 on (owner, 2026-12-12); "Claude" alone in v26 marks João's assistant.
- **S-MD1 to S-MD4**: provisional labels of the MD Supporting Information sections drafted in
  the v23/v24 manuscript drafts (settings; box statistics, H^E and V^E; molecular-level
  analyses; RDFs), kept as an appendix of the docx until they move to the SI file;
  replaced in v25 by the separate SI (MD SI numbering).
- **Segment group s**: C16 units k and 17 − k together, s = min(k, 17 − k); s = 1 the two
  CH3 ends, s = 8 C8 and C9.
- **Site–site RDF (segment RDFs)**: the existing `gmx rdf` files of the manuscript; reference
  group `COM_HEX` = the six carbon atoms of every hexane (atom positions), not the hexane
  centre of mass (`docs/md-rdf.md`).
- **Status block**: the part of `CLAUDE.md` between the STATUS markers; current state only.
- **Symmetric-pair spread δ_sym**: largest |g_peak(C_k) − g_peak(C_17−k)| over k = 2, 4, 6
  in one system; a noise indicator for RDFs without σ (`docs/md-rdf.md`).
- **Teach-back**: the owner explains a research decision in their own words before it is
  adopted. Dropped by ADR-0017.
