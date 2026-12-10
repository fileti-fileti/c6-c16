# CLAUDE.md — c6-c16

Instructions for the agent working in this repo. Personal preferences (tone, name, execution
habits) live in `~/.claude/CLAUDE.md` on each machine, not here. This file holds project
rules and conventions only. Keep it under ~160 lines; history goes to `docs/journal.md`.

## Project
- `c6-c16`: the MD part of the manuscript "Athermal only in appearance" (n-hexane +
  n-hexadecane; coauthors at UFRGS and Aveiro; draft v14 in `data/manuscript/`). The owner
  is the MD author.
- Question: do the existing L-OPLS-AA trajectories give molecular-level evidence for the
  orientational-order (CMO) mechanism of H^E? Answered by three post-processing analyses
  the coauthors asked for (v14, comment JC1); no new MD:
  - A: per-segment interaction energy Δu(k) along the C16 chain, mixture vs pure C16;
  - B: orientational correlation P₂(r) of C16 end-to-end vectors, pure C16, 298 vs 370 K;
  - C: trans/gauche dihedral populations along C16, pure vs mixture, 298 and 370 K.
- Out of scope (owner, 2026-12-08): recomputing H^E/V^E; the v14 MD text issues listed in
  the journal (2026-12-08).
- Data (neumann, read-only, ADR-0008): `~/aveiro/murilo/{298K,370K}/c_XX/<jobid>/`
  (`topol.tpr`, `traj_comp.xtc`, `ener.edr`), XX = 100·x_C16 ∈ {00,20,40,60,80,100};
  GROMACS 2024.1, L-OPLS-AA, dt 2 fs, 10^7 production steps in each mdp. 472 K not used.
- Machines and confidentiality (ADR-0101): neumann only (+ the owner's laptop); the
  manuscript and the coauthors' data stay in `data/`.

## Hard rules
- **Never fabricate** numbers, paths, versions, hyperparameters, job IDs, hashes or
  references. Unknown → `TODO(owner): <question>`, and list it in the report.
- **Fix the reading rule first** (ADR-0017). Before the output of any run that will support
  a claim or a comparison is analysed, the experiment doc fixes the method (quantity,
  analysis parameters, how the error is computed) and, for a comparison, when a difference
  counts (yes / no / inconclusive); `docs/claims.md` gets a *pending* claim with that rule.
  The rule is never changed after the results are seen; a changed rule makes a new claim.
  Benchmarks, dataset generation/labelling, tests and toy jobs are exempt (still ask-first).
- **Decisions** (ADR-0017): no teach-back. The agent proposes in 2–3 lines (what and why),
  the owner answers "ok"/"approved"; the record keeps the answer and the justification.
  ADR only for general choices on physics, protocol, analysis method or infrastructure;
  experiment-specific choices go in the experiment doc, small ones in the journal.
- **Ask first before:** submitting or cancelling **any** job (until per-machine limits are
  set, ADR-0005); deleting or overwriting files the agent did not create; force-push;
  `sudo` or any system-wide change; anything outside the repo. Existing work directories
  (Prussian blue, ZnCl2, AlCl3, ...) are **read-only**.
- **Secrets:** never ask for or write passwords, passphrases, tokens, VPN credentials or keys.
  Give the owner the command; the owner types it.
- **Explain commands:** git, SSH, VS Code and Claude Code commands get one line (what and
  why). Shell and Slurm: no explanation unless unusual.
- **Fair comparisons:** MD/AIMD: same force field or level of theory, protocol and length for
  every system compared, same analysis parameters fixed before the results are seen. MLFF:
  same model and same compute per run; validation data drawn from the training side only;
  test data never influence a choice.
- **Style:** simplest design, surgical changes, a check for every step (then run it). Show
  the diff before editing an existing file.

## Workflow
**Session loop** (one machine per session): `/start-session` (read-only recap,
fast-forward pull) → work the *Now* tasks → `/end-session` (journal, status, ledger,
results, commit, push). Skills in `.claude/skills/`; their facts come from
`python3 scripts/session_facts.py`.

**Tasks** live only in the status block (ADR-0011): *Now* (this session), *Later*
(backlog), *Waiting on owner* (blocked on the owner's decision or a fact). One line each.
A finished task leaves the block and goes to the journal entry (Done or Problems).

**Task loop** — every step has a check; run it and report its output:
1. Decision involved? Propose it in 2–3 lines; owner's "ok" before it is applied; ADR,
   experiment doc or journal as ADR-0017 says.
2. Run that will support a claim or comparison? Copy `docs/experiment-template.md`, fix
   the reading rule and add the *pending* claim before its output is analysed.
3. Job? Ask first; submit from a dir under `runs/`, clean tree, commit recorded.
4. Ended? At `/end-session`: register results, apply the fixed rule to the claim, cost
   from the ledger.

## Two machines
- `origin` is a private GitHub repo (ADR-0012): pull at `/start-session`, push at
  `/end-session`; one deploy key per (repo, machine) behind an ssh alias `github-<repo>`.
  Repos created before ADR-0012 keep their bare `origin` (`~/git/<repo>.git`) until migrated.
- Scripts detect the machine from `hostname` and read `configs/machines/<machine>.yaml`
  (strict YAML subset, unknown keys rejected; `scripts/machine_config.py detect|show|validate`).
  Paths, partitions, modules, envs and cost unit live there, never hard-coded; `unknown`
  marks an unverified fact and is never replaced by a guess.
- Scripts in `scripts/` use the Python standard library only, run on Python >= 3.6
  (neumann `/usr/bin/python3` is 3.6.8) and must not rely on the active conda env
  (neumann auto-activates `deepmd_intel` in interactive shells only).
  Job scripts activate their env explicitly, from the machine YAML.
- neumann: `/home` is NFS-exported to the nodes; `/scratch` exists on the headnode only.
- SDumont: the login node limits CPU time per process (`ulimit -t 1800`); heavy interactive
  work goes to `salloc`/`srun` on a `*_dev` partition. TODO(owner): confirm usage policy.
- CP2K: never guess MPI×threads; copy the layout of the owner's benchmarked SLURM scripts.

## Conventions
- **Journal** (`docs/journal.md`): append-only, newest first, below the marker line.
  Title: `## YYYY-MM-DD — <machine> — <short title>`; fields Goal / Done (commit hashes, job
  IDs) / Results / Decisions / Problems / Next.
- **ADRs** (`docs/decisions/NNNN-title.md`): Context → Decision (who, date) → owner's
  explanation or approval + agent's check → Consequences. Never edit an accepted ADR;
  supersede it (linked both ways). Index and template: `docs/decisions/README.md`.
- **Claims** (`docs/claims.md`): status final / provisional / pending (+ "negative").
  A number not in a claim is not stated.
- **Results** (`results/<name>/`): verbatim copies + `PROVENANCE.json`, via
  `scripts/register_result.py`; never hand-edited. Legacy results enter as `legacy-*`
  (ADR-0008).
- **Cost**: one ledger per machine, `results/cost_ledger_<machine>.csv`, appended by
  `scripts/cost_ledger.py` from scheduler accounting; failed and cancelled jobs count.
  Only jobs submitted under `runs/` (or given with `--jobs`) are charged to the project
  (ADR-0005, ADR-0009, ADR-0010).
- **Runs** record the exact commit (`git rev-parse HEAD`) and refuse a dirty tree.
- **Never in git**: `data/`, `runs/`, `logs/` (gitignored; symlinks to large storage),
  extensions in `scripts/blocked_extensions.txt` (checkpoints, arrays, archives,
  datasets, trajectories), files > 1 MiB. Enforced by `.githooks/pre-commit` →
  `scripts/check_staged_files.sh`.
- Docs in English; chat with the owner in Portuguese (ADR-0006).
- Commit messages: `<type>: <summary>` (feat, fix, docs, chore, test).

## Where things live
| Question | Place |
|---|---|
| What is true now? | status block below |
| What do we do next? | status block: Now / Later / Waiting on owner |
| What happened? | `docs/journal.md` |
| Why is it built this way? | `docs/decisions/` |
| What can we state? | `docs/claims.md` |
| What is it based on? | `results/<name>/` |
| What did it cost? | `results/cost_ledger_<machine>.csv` |
| What does this word mean? | `docs/glossary.md` |
| Who said so? | `docs/references.bib` (entry only after a Crossref/arXiv check) |
| Machine facts | `configs/machines/<machine>.yaml` |
| Python envs (record only) | `envs/<machine>.environment.yml` |
| Agent permissions | `.claude/settings.json` (ask: jobs, push; deny: force-push, `rm -rf`, edits in `results/`) |

## New clone checklist
1. `git config core.hooksPath .githooks` (turns on the pre-commit hook; per clone).
2. Create the `data`, `runs`, `logs` symlinks to the machine's storage (project repos only).
3. Run the tests: `python3 -I -m unittest discover -s tests` (stdlib only).
4. `scripts/machine_config.py detect` prints this machine's name (else add/fix its YAML).

## Status
<!-- BEGIN STATUS -->
- Updated: 2026-12-10 — neumann
- State: A, B and C done and registered (`results/abc-{a,b,c}`, figures `results/abc-figs`);
  claims A-1, B-1, B-2, C-1, C-2 final. H^E/V^E recomputed from the production edr and
  registered (`results/hv`): HV-1 final, HV-2 and HV-3 provisional (block σ misses
  per-system offsets at 298 K; volume fluctuations group by barostat), stated as limits in
  the text. Corrected MD text drafted as tracked changes on v22, not yet reviewed in Word
  nor sent: `data/manuscript/manuscript_v24_draft.docx` (lean §4, 986 words, −60%; details
  in an SI appendix) and v23 (−22%); D2 (V^E vs experiment wording) open, both state the
  sign only. Data package built and verified (`runs/share-2026-12-10/`, record
  `results/share-2026-12-10`), on the owner's laptop, not yet sent; text and package
  promised for 2026-12-11 (journal 2026-12-10). Figure 2 redrawn from HV-1 with ±σ, no
  PC-SAFT line (`results/fig2`; image `runs/fig2/fig2.png`), not yet in v24.
- Now: check `data/manuscript/manuscript_v24_SI_MD.docx` (in no journal entry; media use).
- Later: none.
- Waiting on owner:
  - Ok to put the new Figure 2 into v24 (caption without PC-SAFT, δ_P stated; §4.2 drops
    "and PC-SAFT predictions"; comment 900).
  - Review v24 (v23 as fallback) in Word; settle D2; comments C11, C14; references (901,
    Crossref check) and SI numbering (902); PACKMOL sentence: cut or ask Murilo.
  - Ask Edgar which PC-SAFT curve v22 Figure 2 shows (it matches g^E vs x₁, not h^E).
  - Send the text and the package (Drive link) with the message to the coauthor.
  - Decide: replicate runs with a common barostat to resolve the 298 K offsets (new MD,
    job); until then HV-2/HV-3 stay provisional.
  - Decide: P2 of C16 in the mixtures (asked by the coauthor): per-pair vs per-molecule
    metric, segment-resolved or not; reading rule first.
  - Decide: rerun pure C6 at 370 K and 1 bar (job) or keep 6 bar with δ_P, as the drafts
    state it.
  - Decide: ΔU_mix split by pair type (needs a pure-C6 rerun; out of scope).
- Last sync — neumann: 2026-12-10, end-of-session commit on top of `96e3847`
- Last sync — sdumont: not used (ADR-0101)
<!-- END STATUS -->
