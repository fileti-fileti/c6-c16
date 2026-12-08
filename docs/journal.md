# Journal

Append-only. Newest entry first, directly below the marker line.
Title: `## YYYY-MM-DD — <machine> — <short title>`.

```
## YYYY-MM-DD — <machine> — <short title>
- Goal: ...
- Done: ... (each item with its commit hash and job ID)
- Results: the conclusion and the few numbers that carry it, linked to the doc
- Decisions: proposals with the owner's ok; ADRs added or changed (ADR-0017)
- Problems: what failed, with job IDs and error lines (root cause)
- Next: concrete steps
```

<!-- NEW ENTRIES BELOW -->

## 2026-12-08 — neumann — Project start
- Goal: start c6-c16 from lab-template (`docs/new-project.md`) and fix its scope.
- Done: clone, GitHub origin `github-c6-c16`, hook and store symlinks (owner, before the
  session); interview from `data/manuscript/` (draft v14, context notes) and the owner's
  answers; `CLAUDE.md` Project and status, ADR-0101 (this commit). Coauthors' tables
  uploaded by the owner copied to `data/uploads/2026-12-08/`.
- Results: none.
- Interview summary (owner's ok, 2026-12-08):
  - Question: `CLAUDE.md` Project; analyses A, B, C on existing trajectories, no new MD.
  - Data: legacy `~/aveiro/murilo/` (read-only); manuscript, notes, coauthors' tables in `data/`.
  - Compute: neumann, core-hours; ask before any job (ADR-0005). A/B/C run interactively.
  - Machines and confidentiality: ADR-0101. Language and tone: ADR-0006 defaults;
    scientific text in English.
- Decisions: scope A/B/C only, recomputing H^E/V^E out of scope (owner, 2026-12-08);
  ADR-0101 (owner's ok, 2026-12-08).
- Problems (v14 MD part, out of scope, reported to the owner):
  - 370 K: pure C6 (job 3694) at 6 bar, mixtures and pure C16 at 1 bar (mdp copies in the
    job dirs); the pure-C6 box is not stable at 370 K with this force field, it evaporates
    (owner). v14 says "370 K and 6 bar".
  - Barostat differs between systems (Parrinello–Rahman τ_P 2 or 5 ps, C-rescale τ_P 5 ps);
    v14 says Parrinello–Rahman, τ_P = 2 ps. NVT: 10 ns in v14, ~300 ps in the context notes.
  - Four 298 K excess-property tables disagree, up to the sign of V^E at x_C16 = 0.6
    (`MD_excess_properties.csv`, `298K/excess_properties{,_final,_inter}.csv`, and the
    uploaded `excess_properties_final.csv`, a different file from the 298K one).
  - H^E as ΔU_inter from energy groups leaves out bonded terms, PME reciprocal and the
    dispersion correction (scripts not yet read).
- Next: trajectory inventory; experiment doc for A/B/C.

## 2026-11-18 — neumann — ADR-0017 carried over from hidrotopia-co2
- Goal: drop the teach-back in the template before the aimd-xgnt project starts from it.
- Done: ADR-0017 (lighter decision process) added with the number it has in
  hidrotopia-co2; ADR-0001 accepted; CLAUDE.md hard rules and task loop, experiment
  template, glossary, ADR index and the new-project ADR numbering updated (this commit).
- Results: none.
- Decisions: ADR-0017 (owner's ok, 2026-11-18); project ADRs numbered from 0101 (owner's
  ok, 2026-11-18).
- Problems: none.
- Next: `git pull template main` in aimd-xgnt before its first push.
