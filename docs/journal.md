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

## 2026-12-14 — neumann — Replica check: 16 of 18 runs done; ledger updated
- Goal: check replica jobs 4627–4644.
- Done:
  - `/start-session`: clone in sync with `origin/main` at `90f96bc`, no pull; 12 results
    checksums OK; no purge.
  - Jobs 4627–4642 COMPLETED (exit 0:0, ends 2026-12-13 15:33:14 to 2026-12-14 06:59:12);
    each `run.log` ends with "all stages done". Elapsed 15486 s (4629) to 18819 s (4642),
    none near the 10 h limit; no resubmission.
  - Jobs 4643 (c_100_r2, start 06:06:27) and 4644 (c_100_r3, start 06:30:05) running on n12
    at 07:29; last `run.log` line "npt_eq: start".
  - Ledger: 16 rows added (4627–4642, 8644.0978 core-hours in total); 5 ended jobs outside
    the project skipped (4618–4620 `seed-1-*`, 4624 `pB-T2`, 4625 `pB-T2b`).
- Results (exempt: run monitoring): no replica output read; the HV-4/HV-5 rule is not yet
  approved.
- Decisions: none.
- Problems:
  - Ledger unit: n12 has ThreadsPerCore=2 (`scontrol show node n12`), so each 56-core
    replica job has AllocCPUS=112 and the ledger's "core-hours" (ElapsedRaw × AllocCPUS,
    `configs/machines/neumann.yaml`) are logical-CPU-hours, 2× physical core-hours. Rule
    not changed; question to the owner.
  - HV-4/HV-5 rule (`docs/md-hv-rep.md`): agent noted that with 3 runs (2 degrees of
    freedom) a 2σ margin covers ~82% (P(|t₂| < 2) = 2/√6), and proposed 4.30σ (Student t,
    97.5%) as the alternative. Owner's answer pending.
- Next: when 4643/4644 end (estimate ~11:20/~11:45, from the 5:13:39 elapsed of 4642),
  check each `run.log` ends with "all stages done"; owner's ok on the HV-4/HV-5 margin before
  any replica output is read; then pending claims (diff first), analysis, `results/hv-rep`.

## 2026-12-13 — neumann — Replica layout 28×2 from benchmark 4626; 18 replica jobs submitted
- Goal: read benchmark job 4626, choose the layout, submit the 18 replica runs on n12.
- Done:
  - `/start-session`: clone in sync with `origin/main` at `6215637`, no pull; 12 results
    checksums OK; job 4626 COMPLETED (exit 0:0, end 09:51:58); n12 448/448 CPUs free (job
    4625, outside the project, ended).
  - `063b0db`: `docs/md-hv-rep.md`, Benchmark section (results of 4626, chosen layout, time
    limit, `mpirun` slot check); diff shown, owner's ok.
  - `setup_hv_rep.py jobs runs/hv_rep --ranks 28 --cores-per-rank 2 --omp 2 --npme 4 --time
    10:00:00` at `063b0db`; `setup_hv_rep.py check`: 18 run dirs, 0 failure(s).
  - Jobs 4627–4644 submitted with the owner's ok by `setup_hv_rep.py submit runs/hv_rep`:
    c_00 r1–r3 4627–4629, c_20 4630–4632, c_40 4633–4635, c_60 4636–4638, c_80 4639–4641,
    c_100 4642–4644; job ID and `submit_commit` in each `manifest.json`. 4627–4630 running
    on n12 since 11:15:08, 14 pending (Priority); n12 CPUAlloc=448/448.
  - Ledger: 1 row added (4626, 26.2756 core-hours), 44 ended jobs outside the project skipped.
- Results (exempt: benchmark and run monitoring):
  - Benchmark 4626: best on 56 cores 28×2 `-npme -1` 132.333 ns/day (mdrun chose 4 PME
    ranks); best on 64 cores 32×2 `-npme 5` 150.369 ns/day; all layouts in `docs/md-hv-rep.md`.
  - Job 4627 startup: 28 MPI processes, DD grid 4×6×1, 4 separate PME ranks. EM took
    1.5–2 min in 4627–4630 (`run.log`: npt_eq started 11:16:41–11:17:26).
  - npt_eq speed with 4 concurrent runs, 300 s window ending 11:29:05, after the density
    settled (LJ(SR) of c_00_r1 flat from ~500 ps): c_00 r1/r2/r3 182.6/168.2/165.9, c_20_r1
    169.3 ns/day. A first window ending 11:23:14 (still densifying) gave 160.7–180.9.
  - Estimate, not a measurement (4 at a time, start 11:15): the 18 runs end on 2026-12-14
    between 08:35 (all at 170 ns/day) and 14:41 (all at 132, the benchmark); 11:13 if the
    speed falls linearly from 172 (c_00) to 132 (c_100). Speeds of c_40–c_100 are assumed.
- Decisions:
  - Owner: layout 28 ranks × 2 OpenMP threads, 2 cores per rank (56 cores), `-npme 4`, time
    limit 10:00:00. Agent's reasons: same ns/day per core as 32×2 on 64 cores (2.36 vs 2.35),
    4 jobs fit n12 instead of 3; `-npme 4` is mdrun's choice, fixed for all 18 runs.
  - Time limit kept after the owner asked why: `EPYC_9734` has `DefaultTime=NONE`,
    `MaxTime=UNLIMITED`; the limit guards against a hung job holding 56 cores with 14 jobs
    queued behind it and lets Slurm plan the queue; the ledger charges elapsed time, not the
    limit; `run_one.sh` resumes from the checkpoint after a resubmission. Only an admin can
    raise the limit of a submitted job (`scontrol update JobId=<id> TimeLimit=...`).
- Problems:
  - Headnode: Lmod does not know `openmpi/5.0.3-gcc-12.2.0-q4l6toi` (MODULEPATH
    `/opt/ohpc/pub/modulefiles`); the slot check ran the spack install
    `/opt/spack/opt/spack/linux-oracle8-x86_64/gcc-12.2.0/openmpi-5.0.3-q4l6toiozfsspf4jfnpy3wyhxttkohqs`
    directly: `--host localhost:4 -np 4 --map-by slot:PE=2` runs with 4 slots.
  - Job 4627 npt_eq log at step 2999: "DD load balancing is limited by minimum cell size in
    dimension Y", load imbalance 19.7% (Packmol box shrinking from 7.0 nm); not a failure.
- Next: on 2026-12-14 check jobs 4627–4644 (`squeue`; each `run.log` ends with "all stages
  done"); resubmit by hand any job that hits 10 h. Owner: ok on the HV-4/HV-5 rule before
  any replica output is analysed; then pending claims (diff first), analysis, `results/hv-rep`.

## 2026-12-13 — neumann — Replica boxes packed and checked; benchmark job 4626 submitted
- Goal: finish the replica setup (Packmol, `check`), submit the benchmark, then the 18 runs.
- Done:
  - `/start-session`: clone in sync with `origin/main` at `025a283`, no pull; 12 results
    checksums OK; no project job in the queue; n12 224/448 CPUs free (job 4625, outside the
    project, holds the other 224).
  - Packmol of the 18 boxes ended 09:38:13 (started 09:26:53): 18/18 `start.gro`, every
    `pack.log` with "Success!". It was "running" in the status block only because the
    end-of-session commit `025a283` (09:32) came minutes after the launch.
  - `setup_hv_rep.py check ~/aveiro/murilo runs/hv_rep`: 18 run dirs, 0 failure(s).
  - `runs/hv_rep/bench` regenerated at `025a283`: `submit` refuses a job script whose commit
    is not HEAD, and it had been generated at `19c1121`. `git diff 19c1121 025a283 -- src/
    configs/` empty; `diff -r` old vs new: only the commit line of `bench.sh` and
    `manifest.json`. Old dir kept as `runs/hv_rep/.bench_19c1121`.
  - Job 4626 (`hvr-bench`, `EPYC_9734`, n12, 64 cores / 128 CPUs, limit 1:30:00) submitted
    with the owner's ok by `setup_hv_rep.py submit runs/hv_rep --bench`; started 09:39:39;
    job ID and `submit_commit` in `runs/hv_rep/bench/manifest.json`. Running at this entry.
  - Ledger: 0 rows added, 43 ended jobs outside the project skipped.
- Results (benchmark, exempt; partial, job 4626 still running):
  - `grompp_checks.txt`: 36 OK, 0 FAILED (`em` and `npt_eq` of the 18 run dirs, `-maxwarn 0`).
  - `bench_summary.txt` so far, ns/day, c_100 box of job 3265, 30000 steps: 1×56 106.042;
    4×14 84.160; 8×7 121.349; 14×4 `-npme -1` FAILED; 14×4 `-npme 2` 102.134.
  - Estimate, not a measurement: at 121.349 ns/day a replica (30 ns) takes ~5.9 h of mdrun;
    2 at a time on the 112 free cores → 9 rounds, ~2.2 days, if n12 stays as it is.
- Decisions:
  - Owner: keep the new Packmol boxes, not the production final frames. Agent's reasons
    (chat): replicas started from the production boxes inherit their C16 structure (slow
    relaxation is a candidate cause of the HV-2 offsets), so HV-5 would tend to agree by
    construction and the spread between the 3 runs would be underestimated; Packmol costs
    ~11 min on the headnode, the real cost is the 10 ns NPT equilibration (1/3 of each run).
    `docs/md-hv-rep.md` unchanged.
  - Owner: v27 (Table 4 to the SI) waits for the replica results.
- Problems:
  - Job 4626, layout 14×4 `-npme -1`: GROMACS "Fatal error: The number of ranks selected
    for particle-particle work (14) contains a large prime factor 7 ... set the decomposition
    (option -dd) manually." Root cause: the layout list of the benchmark (mdrun chose no PME
    ranks, 14 PP ranks). The next layouts ran.
  - In chat the agent said 56-core runs would likely be slower than production (86–90
    ns/day) and gave ≥ ~3 days for the 18 runs; the partial benchmark contradicts it
    (8×7: 121.349 ns/day); corrected above.
- Next: when job 4626 ends, read `runs/hv_rep/bench/bench_summary.txt`, propose the layout
  (2 runs at a time on 112 cores) and the time limit → `docs/md-hv-rep.md` (diff, commit) →
  `jobs` → `check` → submit the 18 (owner's ok). Owner: ok on the HV-4/HV-5 rule before any
  replica output is analysed.

## 2026-12-13 — neumann — João on v26: 298 K H^E; 18 replica runs prepared, not submitted
- Goal: answer João's reply to v26 (Table 4 to the SI; what to do with the 298 K H^E points);
  after the owner chose option C, prepare and submit 18 replica runs at 298 K on n12.
- Done:
  - `/start-session`: clone in sync with `origin/main` at `7e3a68a`, no pull; 12 results
    checksums OK; v26 docx sha256 match the previous entry; no project job in the queue.
  - Diagnosis for João from HV-1/HV-2, `results/hv/diag_hv.txt` and the production mdp:
    options A (keep, sign only), B (re-analysis: changes nothing), C (new runs). Reply to
    João drafted in chat (pt-BR); not saved, not sent.
  - Timing facts: production jobs 3265, 3274, 3275 ran on n12 with 224 CPUs, 05:40:17 to
    06:06:26 elapsed (sacct); 20 ns production at 86.114–90.109 ns/day (md.log, 1 MPI rank ×
    128 OpenMP threads). 370 K jobs 3677 and 3694 on n09: 1-08:49:36 and 1-05:55:57.
  - n12: `CR_CORE`, 2 threads per core; job 4625 (outside the project) holds CPU_IDs
    224–447, 112 cores free; 8 jobs of another user on `EPYC_9734` held (JobHeldUser).
  - `19c1121`: `configs/machines/neumann.yaml` (`modules.gromacs` =
    `openmpi/5.0.3-gcc-12.2.0-q4l6toi gromacs/2024.1-epyc-avx512-parallel`, env `packmol`;
    diff shown before the edit), `docs/md-hv-rep.md`, `src/hv_rep/` (`setup_hv_rep.py`,
    `run_one.sh`, `mdp/{em,npt_eq,prod}.mdp`, `test_hv_rep.py`). Tests: `src/hv_rep` 8 OK
    and repo 52 OK with `/usr/bin/python3` 3.6.8.
  - `runs/hv_rep/`: 18 run dirs prepared at `19c1121` (seeds 29900–29905, 30000–30005,
    30100–30105); `runs/hv_rep/bench` ready (15 layouts on 64 cores, grompp `-maxwarn 0`
    checks of every run dir), not submitted.
  - Packmol of the 18 boxes running detached (`setsid nohup`, xargs PID 391746, started
    09:26:53, log `logs/hv_rep_pack_20261213_092653.log`); 4 of 18 `start.gro` written when
    this entry was made.
  - Ledger: 0 rows added, 43 ended jobs outside the project skipped. No job submitted.
- Results: no run output. Packmol tests in the scratchpad, c_100 (442 C16), tolerance 2.0 Å:
  periodic 6.3 nm box 692 s, 7.0 nm box 218 s, both "Success!"; 7.0 nm chosen.
- Decisions:
  - Owner, "vamos de C!": the six 298 K systems × 3 independent runs, one barostat, submit
    on n12; protocol details left to the agent; efficient MPI × OpenMP layout (owner: usually
    ~64 cores for small boxes).
  - Agent, in `docs/md-hv-rep.md`: new Packmol box per run (7.0 nm); EM → NPT 10 ns
    (discarded) → NPT 20 ns; C-rescale τ_P = 5 ps, V-rescale τ_T = 0.1 ps; physics of the
    production mdp of job 3275 without `energygrps`, explicit `ld-seed`; layout from the
    benchmark, including 56-core layouts (two runs per 112-core socket).
  - Reading rule HV-4 (sign, 2σ, σ between the 3 runs) and HV-5 (HV-1 vs replicas, 2σ_d)
    proposed; owner's ok pending; not yet in `docs/claims.md`.
  - Table 4 to the SI (João): agent agreed in chat, owner did not object; not applied.
- Problems:
  - The headnode (AMD Opteron 6344) lacks AVX-512: every grompp/mdrun runs on n12, so the
    grompp checks went into the benchmark job.
  - Slurm 22.05.2 lists no pmix plugin and `gmx_mpi` links Open MPI 5.0.3: multi-rank runs
    need that module's `mpirun`; not yet tested on n12 (the benchmark tests it).
  - The production 298 K runs were not one protocol beyond the barostat: NVT 1 ns (c_60) or
    3 ns (c_40); τ_T 0.5 ps (c_80, c_100) or 0.1 ps; `energygrps` differ; grompp
    `-maxwarn 10`; `HDX.pdb` atom names differ from `HDX_lopls.itp` (same element order).
    The `pack.inp` files in the data dirs do not match the production systems (c_40: 118 HEX
    + 79 HDX in 4 nm against 398 + 266); how the production boxes were built is unknown.
  - The owner asked to submit; the session ended before packing finished, so neither the
    benchmark nor the 18 jobs were submitted.
- Next: after packing, `setup_hv_rep.py check` → submit the benchmark → choose the layout
  (record it in `docs/md-hv-rep.md`, commit) → `jobs` → `check` → submit the 18 (approved
  2026-12-13). Owner: ok on the HV-4/HV-5 rule (then pending claims, diff first); reply to
  João; v27 with Table 4 in the SI; references.bib.
## 2026-12-12 — neumann — v26 copy to the laptop; cover e-mail to João drafted
- Goal: the owner asked for a download link for v26, how v26 was built, and the message to
  send João with it.
- Done:
  - `/start-session`: clone in sync with `origin/main` at `7300b8e`, no pull; 12 results
    checksums OK; no project job in the queue.
  - No web link (ADR-0101): `scp 'eudes@172.20.22.62:c6-c16/data/manuscript/manuscript_v26_*.docx' .`
    and the full sha256 of both docx given to the owner (they match the previous entry).
  - Cover e-mail to João drafted and saved (agent-created, not in git):
    `data/drafts/v26_build/email_joao_v26.md`. No commit before this one; no job.
  - Ledger: 0 rows added, 42 ended jobs outside the project skipped.
- Results: how v26 was built, as told to the owner (from `build_v26_spec.py`,
  `build_v26_draft.py`): base = João's docx; only §4 rewritten, from the v25 text, keeping
  his Table 4, Figure 2, Tancrède–Patterson and S/P₂ paragraphs; tracked revisions by
  "Claude (MD, Eudes)"; outside §4 comments only; his assistant's 23 pending revisions left
  as they were except the nested deletion in element 104; SI MD separate, numbered after his.
- Decisions: owner on the e-mail: "escreva em português brasileiro e seja ainda mais
  sucinto" (applied to this e-mail).
- Problems:
  - The first e-mail draft used "tu" forms (not Brazilian Portuguese); rewritten with "você".
  - Idle-node hook (n12 224/448 CPUs free): no job in Now/Later; the only job candidates
    (replicates with a common barostat; pure C6 at 370 K and 1 bar) are owner decisions and
    new MD; agent recommended not filling n12; owner did not answer.
  - The e-mail describes v26 as built; the owner has not reviewed it yet.
- Next: owner reviews both v26 docx and the two defaults; adjust the e-mail if v26 changes;
  send; João's SI file to merge; references.bib (diff first).


## 2026-12-12 — neumann — B-3/B-4 run and read; JC3 reply; v26 main and SI MD built
- Goal: the three Now tasks: run B-3/B-4 and apply the rule; redraft the JC3 reply; build v26
  on João's docx and the v26 SI MD.
- Done:
  - B-3 run interactively on the headnode (owner: "sim, lança"): `setsid nohup
    src/abc/run_b3.sh ~/aveiro/murilo`, PID 315943, log `logs/run_b3_20261212_113232.log`,
    11:32:33–11:35:54, ten systems, no error; run commit `0088ae7`. Report
    `runs/abc/report_b3.txt` from `python src/abc/report_b3.py runs/abc/B3 results/abc-b/B
    src/abc/b4_jc_printed.csv` (env `analysis`). Registered `results/abc-b3` (11 files,
    `--check` OK); claims B-3, B-4 and `docs/md-b3.md` Results updated (owner: "aplica o
    diff"). No job; ledger 0 rows added, 42 ended jobs outside the project skipped.
  - JC3 reply redrafted and approved ("ok, siga"), saved in `data/drafts/v26_build/jc3_reply.md`.
  - v26 built (in `data/`, not in git): `data/manuscript/manuscript_v26_draft.docx` (sha256
    975432e7c2557286…) and `manuscript_v26_SI_MD.docx` (sha256 5d2dfcddc23294cd…); builders
    `data/drafts/v26_build/` (`build_v26_spec.py`, `build_v26_draft.py`, `verify_v26_draft.py`,
    `build_v26_SI.py` derived from `build_v25_SI.py` by `make_si_builder.py`).
  - Commit: this end-of-session commit (claims, md-b3, `results/abc-b3`, glossary, journal).
- Results:
  - B-3 (final): rerun of pure C16 equal to the registered B-1 data at both T. (a) 370 K yes
    (d / 2σ_c: 0.01128 / 0.00334, 0.00894 / 0.00139, 0.00589 / 0.00216, 0.00237 / 0.00213);
    298 K inconclusive (yes at x_C16 = 0.2, 0.4, 0.6; 0.8: 0.00623 / 0.01245). (b) D =
    0.02051, 2σ_D = 0.00974: yes.
  - B-4 (final, negative): 42 of 43 items agree; differs S(298 K, x_C16 = 0.8), printed
    0.1015, recomputed 0.101561.
  - v26 main, §4 on the v25 text with his Table 4, Figure 2 and S/P₂ paragraph kept: 4.1 lean
    (m = 2σ + δ_P kept; kinetic-energy sentence out); 4.2 as v25 citing Table 4; 4.3 hexane
    carbons, his peak comparison and "three levels" out, his Tancrède–Patterson paragraph
    kept; 4.4 as v25 plus his mixture paragraph (0.1015 → 0.1016, "first coordination shell"
    out, 298 vs 370 K difference with 2σ added); meta sentence deleted inside his assistant's
    insertion. Comments 951–957 (Table 4 text vs SI open; Figure 3 image title "COM"; the
    0.1016 fix; "form"; §5.3 "−2.0 to −2.5"; Discussion "not measured"; Conclusions "remains
    to be demonstrated"); replies 958 (C10) and 959 (C13, JC3). `verify_v26_draft.py`: all
    OK (accepted text = spec; rejecting our revisions restores his accepted text; 12 comments
    anchored; 108 number tokens found in the sources, 3 checked roundings 0.1016, 0.021,
    0.010; XML parses).
  - v26 SI MD = v25 SI renumbered (Tables S6–S11, Figure S2, Eq. S1–S10) plus his title, two
    references to Table 4 of the main text, a paragraph on P₂ in the mixtures (C16–C16 pairs,
    pair counts as printed by him and agreed in B-4, curves in his Figure S1), H^E/V^E table
    left out; checked by a diff against the renumbered v25 dump.
- Decisions:
  - Owner: launch B-3; apply the B-3/B-4 claims diff and register `abc-b3`; JC3 reply with
    the agent's options (replicate sentence kept; legacy `excess_properties_final.csv` not
    cited; no conformational sentence).
  - Agent's defaults, not answered (the owner rejected the question dialog and said
    "continuemos"): SI MD without the H^E/V^E table and comment 901 only in the SI; switch
    `KEEP_SI_HV` in `build_v26_spec.py`.
  - Agent's choices, stated in chat, not answered: McGlashan and Morcom (1961) "predicted",
    Holleman (1965) "observed at 349 K"; V^E ranges at Table 4 precision; new comments in
    English, replies to João in Portuguese; comment initials CME.
- Problems:
  - The Monitor on the B-3 log never ended: its `pgrep -f 'src/abc/run_b3.sh'` matched its
    own command line; stopped by the agent (task b73sr6e7p). Test the PID (`kill -0`) instead.
  - First SI build failed on a placeholder check (`'@'`) that matched the corresponding
    author's e-mail in the title block; narrowed to the placeholders.
  - Neither docx rendered (no LibreOffice on neumann); the deletion nested in another
    author's pending insertion (element 104) is untested in Word.
  - The agent said the JC3 reply could cite B-3/B-4; it does not (JC3 is about H^E); the
    B-4 fix went to §4.4 with comment 953.
- Next: owner reviews both v26 docx in Word and confirms the two defaults; João's SI file
  to merge (check its Eq. S numbers); then send; references.bib.

## 2026-12-12 — neumann — João's docx; v26 decisions; B-3/B-4 rule fixed (not run)
- Goal: build v26 on João's docx (owner: "Agora trabalhe na versão v26. E me pergunte se
  houver ainda alguma dúvida ou decisão").
- Done: the owner copied his docx from the laptop (scp, command given by the agent) to
  `data/manuscript/manuscript_v22_tracked_PCSAFT_update_JC.docx` (sha256
  d1c5306f00ab149a…). Accepted and marked text of it, v22, v25 and v25 SI dumped with the
  v23_build helpers (scratchpad, not kept) and compared. `ce5a26a`: pending claims B-3/B-4,
  `docs/md-b3.md` (rule), `src/abc/{b4_jc_printed.csv,run_b3.sh,report_b3.py,test_b3.py}`;
  pushed. Tests: `src/abc` 22 OK (env `analysis`). Transcription check: all 38 CSV values
  occur in elements 74 and 101 of his accepted text. No job; B-3 not run (owner: next
  session). Ledger: 0 rows added, 42 ended jobs outside the project skipped. v26 not built.
- Results:
  - His docx carries no revision of his: the §4 edits are accepted text, matching the PDF
    read earlier today (every error listed in the previous entry is present). 23 pending
    revisions authored "Claude", dated 2026-12-11 (1 at 15:00, 22 at 17:00), are his
    Claude's: Figure 2 image (element 78, anchor of his comment C13), the future-work
    paragraph with the meta sentence (104), §5.2–5.4 text and Figures 5–6 captions
    (116–129). Comments: C6 (temperatures in K, not °C), C10 (simplify §4.1), C13 (JC3).
    v25 comments 900/901 are not in his file (he worked on v22).
  - SI citations in his text: Tables S1, S2, S4, S5, Figure S1 (P₂ in the mixtures). v25 SI
    Table S6 has the content of his Table 4.
  - `src/abc/b_p2.py` selects the C16 residues only, so in the mixtures it averages C16–C16
    pairs as his text says; about 25 s per pure-C16 system (`logs/run_bc.log`).
- Decisions (owner, 2026-12-12, chat dialog):
  - S/P₂ in the mixtures: verify before v26 states them (B-3/B-4, rule first). On the
    claims diff: "aplica o diff, commita e pusha. deixa pra rodar na próxima sessão".
  - SI numbering: ours after his (his S1–S5 and Figure S1 untouched; MD tables from S6,
    MD RDF figure as S2); the v26 SI MD is built with it now.
  - §4 lean on the v25 text: barostat, τ and method details to the SI (answers C10); meta
    sentence dropped, both future-work items kept; the §4 errors of his text corrected.
  - Author of our v26 revisions: "Claude (MD, Eudes)".
  - Table 4 and Figure 2: left as in his file, with a comment that text vs SI is open
    (proposal "Table 4 e Figura 2 dele" not ticked).
  - Figure 3: image kept, with a comment that its internal title reads "COM" (redraw not
    ticked).
  - Outside §4: comments only, no tracked edits (Discussion and Conclusions "not
    measured" / "remains to be demonstrated", §5.3 MD V^E "−2.0 to −2.5", "form").
  - JC3: reply as a comment in the C13 thread of v26; the agent redrafts it from this
    journal and shows it first.
- Problems:
  - The JC3 reply drafted in the previous chat was never recorded; it has to be redrafted.
  - With Table 4 left in the text, the v26 SI MD would repeat it as a table of H^E/V^E;
    whether to keep that SI table is not decided.
  - Unticked proposals were read as "leave as is + comment" only after a second question;
    the answers above are the owner's, not the agent's reading.
- Next: run B-3 (`setsid nohup src/abc/run_b3.sh ~/aveiro/murilo >
  logs/run_b3_<stamp>.log 2>&1 < /dev/null &`), report, register `abc-b3`, apply the rule
  to B-3/B-4; JC3 reply draft; then v26 main on his docx and v26 SI MD; references.bib.

## 2026-12-12 — neumann — João's PC-SAFT update vs v25; the x = 0.4 H^E point explained
- Goal: compare João's new version (v22 with his tracked PC-SAFT and §4 edits, PDF) with
  v25, propose how to resolve divergences, answer his comment JC3 (H^E at x_C16 = 0.4
  differs from his), build v26 (+ SI) if the changes were simple.
- Done: no job, no commit before this one. PDF copied to
  `data/manuscript/manuscript_v22_tracked_PCSAFT_update_JC.pdf` (sha256 05fe534bbeb44424…).
  Accepted text of v22, v24, v25 and v25 SI dumped with the v23_build helpers (scratchpad,
  not kept). Read-only look at `~/aveiro/murilo/298K/excess_properties*.csv` and
  `~/aveiro/murilo/MD_excess_properties.csv`. Ledger: 0 rows added, 42 ended jobs outside
  the project skipped. v26 not built; the Now task (references.bib) not started.
- Results:
  - João's version is v22 + his tracked changes; he had not seen v25. His §4 = v22 MD text
    plus barostat/τ_T/NVT/δ_P details, Table 4 (H^E, V^E ± σ, δ_P) in the main text, a new
    Figure 2 (MD from HV-1; PC-SAFT k_ij = 0 at 298, 313, 349, 370 K; bars σ and
    m = 2σ + δ_P) and S/P₂ in the mixtures computed by his team with our `b_p2.py`
    (journal 2026-12-10: "P2 in the mixtures left to the coauthors' team").
  - Every number of his §4 that comes from this project matches: Table 4 (16 values, 8 δ_P)
    = HV-1 rounded; A (d ranges, 2σ_c < 0.018, u₁ − u₈); B pure C16 (S; P₂ maximum
    0.273358 ± 0.009553 in the 0.50–0.55 nm bin and 0.175155 ± 0.002388 in 0.55–0.60 nm,
    `results/abc-figs/figs/table_b.csv`; 1641.6 and 1489.2 pairs per frame with r ≤ 1.0 nm
    from its n_pairs / 951); C (f_trans). The mixture S values are not ours; checked only
    for internal consistency (monotonic in x; his 2σ_c statements and the changes −0.032 and
    −0.011 recomputed from his printed values).
  - JC3: `298K/excess_properties_final.csv` (2026-05-18, gmx Enthalpy) gives H^E 0.2812 at
    x = 0.4 (0.1015 at 0.2, 1.8211 at 0.6, 0.0270 at 0.8), close to HV-1; the v22 values
    (0.0303, 0.0889, 0.1116, 0.0808) are `MD_excess_properties.csv` (2026-07-18), the
    inter-energy estimate (`data/manuscript/md_context_chat.md` §5); a third set is in
    `excess_properties_inter.csv` (0.0172, 0.1083, 0.0223, 0.0008). Legacy files, not
    registered; not claims. Remaining question (why 0.4 ≫ 0.6) = HV-2 barostat offsets.
  - Errors listed in his §4: kinetic-energy argument ("same number of degrees of freedom
    per molecule"); V^E at 370 K "about five times more negative" (ratio 3.1–5.1 from HV-1);
    "resolved to about ±0.1 kJ mol⁻¹" and "maximum … at x_C16 = 0.4" (no claim); "crossover
    temperature is shifted" (two temperatures); RDF reference "centre of mass" (also in the
    Figure 3 image title, v25 included); 298 vs 370 K peak comparison (windows differ);
    "three distinct levels" listing two; "first coordination shell" for the 1 nm cut-off;
    meta sentence "proposed in an earlier version"; Discussion and Conclusions ("not
    measured", "remains to be demonstrated") contradict his abstract, introduction and
    §4.4; "form" for "from" (introduction); §5.3 MD V^E "−2.0 to −2.5" (HV-1: −1.36 to
    −2.49). SI clash: he cites Tables S4 (PC-SAFT parameters), S5 (472 K) and Figure S1
    (P₂ in the mixtures); v25 SI uses Tables S3–S9 and Figure S1 (RDF).
  - His PC-SAFT curve at 298 K is positive (maximum about +0.10 kJ mol⁻¹), so h^E: the
    v22 g^E question to Edgar is moot if his Figure 2 is used.
- Decisions: none from the owner. Proposed (chat labels D1–D6, unrelated to the open D2):
  (1) verify S/P₂ in the mixtures with `src/abc/b_p2.py` on the 8 mixtures, rule first,
  claim B-3 pending; (2) keep his Table 4, drop SI Table S6; (3) answer JC3 with the
  drafted reply, no new analysis; (4) redraw Figure 3 from `results/legacy-rdf` (no
  "COM", r in nm); (5) keep the two future-work items, drop the meta sentence; (6) number
  the SI by order of citation once his SI file is in hand. §4 base for v26 = v25 text.
- Problems:
  - Only a PDF of his version: v26 cannot be built on his docx; no PDF tool on neumann
    (no pdftotext, pypdf, fitz), so the comparison used the PDF text as read by the agent.
  - Status said the package was not sent; his message says he used "a informação que me
    enviou": what was sent, and when, is unrecorded.
  - v25 Figure 2 is still the v22 image with the old MD values; v25 Figure 3 image title
    reads "COM(hexane)".
- Next: owner sends his docx (and SI) and answers (1)–(6); then v26 on his docx with our
  §4 as tracked revisions, v26 SI, the JC3 reply; references.bib.

## 2026-12-10 — neumann — RDF Table S9 (RDF-1/2 closed, RDF-3); v25 draft and separate MD SI
- Goal: the RDF first-peak table under the fixed rule (claims RDF-1, RDF-2), Figure S1, then
  `manuscript_v25_SI.docx` and `manuscript_v25_draft.docx` (Now tasks).
- Done: no job. Commits: `33c6c4d` (claims RDF-1/RDF-2 pending, redrafted from
  `docs/md-rdf.md`); `5303a4f` (`results/legacy-rdf`, 64 xvg + 8 ndx); `607d02c`
  (`src/rdf/rdf_peaks.py` + tests), `b4d9413` (fix: each missing carbon listed once),
  `4c23ce3` (`results/rdf`); `b9487e6` (`--rule rdf3`), `06987ce` (`plot_figS1.py` + smoke
  test), `705301c` (`results/rdf-figs1`); `06a6b43` (RDF-1/RDF-2 final, RDF-3 pending),
  `8a5a151` (`results/rdf3`), `e17a7c0` (RDF-3 provisional). Outside git (ADR-0101):
  `data/manuscript/manuscript_v25_draft.docx` and `manuscript_v25_SI.docx`; builders,
  verifiers and the Crossref records in `data/drafts/v25_build/`. Tests: `src/rdf` 17 with
  `/usr/bin/python3` (1 skipped without matplotlib), 19 in env `analysis`. Ledger: 0 rows;
  22 ended jobs outside the project skipped.
- Results:
  - RDF-1 (final): 15 of 64 files fail the peak check, so the ordering is undetermined in
    all eight (x, T) and the v24 §4.3 statement is not supported under that rule. RDF-2
    (final): inconclusive for v14 (1 of 2 values) and v22 (7 of 10); no tested value
    disagrees. Global maximum at r = 0.510–0.545 nm in all 64 files.
  - RDF-3 (provisional, rule fixed after the RDF-1 output): Table S9 complete; ordering
    resolved in 8 of 8 (gap 0.091358–0.116323 against δ_sym ≤ 0.010164); C2 > C1 in all
    eight. Figure S1 (x_C16 = 0.2, 0.4, 0.8, both T): `results/rdf-figs1`.
  - v25 draft (from v22, tracked, author Claude), checks all OK: rejecting the new
    revisions gives v22's text; accepting gives the specified text; parts other than
    document and comments byte-identical to v22; comment anchors 1/1/1; 8 drawings and 11
    equations unchanged; no "S-MD", hexane centre of mass or "≤ 0.017" left; accepted text
    differs from v24 (before its appendix) only in elements 63, 76, 78, 80, 81, 84, 86, 93,
    96, 102; v24 appendix gone.
  - v25 SI, checks all OK: XML, content types and relationships; comments 0 and 1 anchored;
    Tables S3–S9 shapes; Table S9 = `results/rdf3/table_s7.csv`; 187 number tokens in the
    text all traced to claims, method docs or registered results; 13 references match
    Crossref (year, volume, first page); versions = env `analysis` record (pyedr 0.8.0,
    MDAnalysis 2.10.0, NumPy 2.4.6, Matplotlib 3.11.0); Eq. S1–S10. Neither docx rendered
    (no LibreOffice on neumann), no XSD validation (no lxml).
- Decisions (owner, 2026-12-10):
  - "ok" to RDF-1/RDF-2 and to "carbon atoms of hexane" for "centre of mass of hexane".
  - SI numbering: first "only the MD SI" (S1 ...); after the agent showed that v22 already
    cites Tables S1 and S2 of the Supporting Information (elements 39, 110, 111), option 1:
    MD tables S3–S9, Figure S1, Eq. S1–S10, MD headings without S numbers, a Word comment
    asking the holder of the SI with Tables S1–S2 to merge.
  - SI: the v22 PACKMOL sentence kept with a Word comment on the discrepancy.
  - Close RDF-1/RDF-2 as final and open RDF-3 (global maximum, no peak check, post hoc,
    provisional at most): "ok"; RDF-3 filled as provisional: "ok".
  - "commit, push and /end-session".
  - Agent's choices (stated, not answered): v25 draft rebuilt from v22 like v24; "2σ_c ≤
    0.017" (false, A-1 maximum 0.01711) corrected to "< 0.018" in draft and SI; comment 901
    on the PACKMOL sentence of the main text too (beyond the SI decision); Figure S1 in an
    ordinal blue ramp with dash patterns (dataviz validator not run: no node on neumann);
    Figure S1 written to `runs/rdf-figS1` (the doc pointed to `runs/rdf`, where it would
    overwrite `checks.txt`).
- Problems:
  - The RDF-1 peak check (agent's design) had no tolerance for bin noise (0.005 nm bins):
    it fired on the C1 shoulder (local maxima at r = 0.415–0.510 nm, 7 of 8 systems) and
    on one or two bins 0.010–0.025 nm before the peak for C2, C4, C6, C11. RDF-1/RDF-2
    closed undetermined/inconclusive; the replacement RDF-3 is not blind.
  - The status block said the RDF-1/RDF-2 diff was in the journal; it was only in the
    previous chat. Redrafted from `docs/md-rdf.md` and shown again.
  - `rm` is `rm -i` in the login profile: a background command waited for input and was
    stopped (task bjccu78v5; nothing removed).
  - `register_result.py` refuses upper-case names: `rdf-figS1` registered as `rdf-figs1`.
  - v24 printed "2σ_c ≤ 0.017 kJ mol⁻¹" (A-1 maximum 0.01711); fixed in v25 only.
- Next: owner reviews both v25 docx in Word; keep or drop comment 901 in the main text; the
  13 Crossref-checked references into `docs/references.bib` (diff first); text and package
  to the coauthors (promised 2026-12-11); Figure 2 decision; find who holds the SI with
  Tables S1–S2.

## 2026-12-10 — neumann — SI_MD checked; conventional SI planned; RDF reference is hexane carbons
- Goal: check `data/manuscript/manuscript_v24_SI_MD.docx` (Now task); then, at the owner's
  request, plan a conventional SI (main text stays lean) that covers the four requests of
  the coauthor João (pasted by the owner: trajectories; P2 definition; statistics and
  uncertainties; RDF peak values and per-segment energies).
- Done: no commit before this one, no job, no file in `data/` changed. New file
  `docs/md-rdf.md` (draft reading rule for SI Table S7; no g(r) value read). Read-only checks:
  - `manuscript_v24_SI_MD.docx`: its 55 body elements equal the SI appendix of
    `manuscript_v24_draft.docx` (elements 203–257) with the revisions accepted, line by line,
    except the heading (without "(to be moved to the SI file)"); no tracked changes, no
    comments (901 and 902 dropped); its 8 media parts are byte-identical to v24's Figures 1,
    2 (old, with the PC-SAFT line), 3, 4a–c, 5, 6, and none is referenced in its body
    (orphans, 972312 bytes); no reference list (cites Martínez 2009 and Hess 1997, both in
    v24's list); docProps identical to v22/v24, so built by a script from v24, not saved in
    Word; no builder in `data/drafts/v23_build/` makes it. Author unknown.
  - Coverage of João's four requests against v24, the SI appendix and the data package
    (`results/share-2026-12-10` README): covered except (i) the frame-saving interval
    (`nstxout-compressed` 2500 × 2 fs = 5 ps, from the package README) is not in the SI;
    (ii) S uses a fixed 1.0 nm centre-of-mass cutoff, not a first-shell definition; (iii) P2
    in the mixtures and segment-resolved is not computed; (iv) the RDF peak values printed
    in v14 and v22 were never checked against the files. Every MD number in v24 §4.2, §4.4
    and §6 carries σ or 2σ_c; v24 cites no RDF number.
  - RDF files (`~/aveiro/murilo/{298K,370K}/c_XX/rdf_segs*/`, 72 xvg; 8 ndx): all made by
    `gmx rdf -ref COM_HEX -sel HDX_<group> -rmax 1.5 -bin 0.005`, `-b 10000` at 298 K and
    `-b 1000` at 370 K, no `-selrpos`. `COM_HEX` holds the six carbon atoms of every hexane
    (6 N_C6 atoms in all eight ndx), so g(r) is site–site (hexane carbons – one C16 carbon),
    not hexane centre of mass as v14, v22, v24 and S-MD4 state. Groups C1, C2, C4, C6, C8,
    C11, C13, C15 hold the right carbons; `HDX_C16_term` holds H46 (known).
  - Ledger: 0 rows added; 22 ended jobs outside the project skipped.
- Results (checks, not claims): above. v22 had already replaced the v14 RDF values (v14:
  C1 ≈ 1.25–1.30, C8 ≈ 1.15–1.20; v22, x_C16 = 0.60: 298 K C2 1.42, C1 1.32, C4/C6/C8 1.2;
  370 K 1.33, 1.27, 1.13–1.16); both are tested by the draft RDF-2. Owner's question "does
  the MD text alone guarantee reproducibility?": answered no in chat — the analyses are
  reproducible from the package, an independent rerun from the text is limited by the
  initial-configuration history (PACKMOL sentence vs files) and by the 298 K run-to-run
  scatter (HV-2/HV-3).
- Decisions (owner, 2026-12-10):
  - "nada disso" to the agent's proposals of a data-availability sentence with a public
    deposit and of rewriting the PACKMOL sentence after asking Murilo.
  - A basic, conventional SI; the main text stays lean as in v24; details, programs and
    extra figures go to the SI. Roadmap approved ("tudo ok"), then with the coverage
    additions ("ok, prossigamos com o roteiro atualizado"): S1 Computational details (S1.1
    model; S1.2 systems, Table S1; S1.3 protocol incl. 5 ps saving interval, Table S2); S2
    Property calculations (S2.1 H^E/V^E incl. δ_P and the 298 K scatter note; S2.2 Δu_s;
    S2.3 P2(r), S, with the 1.0 nm cutoff stated as not a first-shell definition; S2.4
    dihedrals; S2.5 RDF; S2.6 software), Eq. S1–S10; S3 Tables S3 (box statistics), S4
    (H^E, V^E, δ_P), S5 (Δu_s, `table_a.csv`), S6 (f_trans, `table_c.csv`), S7 (RDF first
    peaks, rule first); S4 Figure S1 (RDFs, x_C16 = 0.2, 0.4, 0.8, both T); own reference
    list after a Crossref check (closes comment 901). Out: time series, densities vs
    experiment. P2 in the mixtures left to the coauthors' team (João: "queremos aplicar").
  - Agent's choices (stated, not answered): new files `manuscript_v25_SI.docx` and
    `manuscript_v25_draft.docx`, v24 and SI_MD untouched; numbering S1/Table S1/Figure S1;
    equations as numbered text; the v22 PACKMOL sentence kept with a Word comment on the
    discrepancy. Agent's recommendation: do not send SI_MD.
- Problems:
  - RDF reference mislabelled as hexane centre of mass in every version (above). Proposed
    wording "between the carbon atoms of hexane and individual hexadecane carbons" for v25
    §4.3, Figure 3 caption and SI; not applied (owner's ok pending).
  - Draft claims RDF-1/RDF-2 (diff shown in chat, not applied; rule in `docs/md-rdf.md`)
    await the owner's ok; the session ended before the answer.
- Next: owner's ok to RDF-1/RDF-2 and the wording; then register `legacy-rdf` (64 xvg + 8
  ndx), `src/rdf/` with tests, run from a clean tree, register `results/rdf`; build
  `manuscript_v25_SI.docx` and `manuscript_v25_draft.docx`; Crossref check of the SI
  references. Text and package promised to the coauthors for 2026-12-11.

## 2026-12-10 — neumann — Figure 2 redrawn from HV-1; open items before sending audited
- Goal: say what each open item of the text needs before sending (owner's question, comment
  900 as example); then redraw Figure 2 (owner's "ok").
- Done: `96e3847` `src/hv/plot_fig2.py` (env `analysis`): MD H^E and V^E of HV-1 with ±σ
  bars, all experimental points of `data/uploads/2026-12-08/HexaneHexadecaneDataProfEudes.csv`
  (x_C16 = 1 − x₁, grouped by T rounded to 1 K), no PC-SAFT line, legend below both panels.
  Run from the clean tree at `96e3847`, output `runs/fig2/` (`fig2.{png,pdf,svg}`,
  `table_fig2.csv`, `checks.txt`, `exp_groups.txt`); registered `results/fig2`
  (`table_fig2.csv`, `checks.txt`; `--check` OK). Figure and `exp_groups.txt` not
  registered: they carry the coauthors' data (ADR-0101); figure sha256 in `checks.txt`.
  Rendered and looked at (no label collisions). v24 docx not changed. No job. Ledger: 0
  rows; 22 ended jobs outside the project skipped.
- Results (checks, not claims):
  - `results/fig2/checks.txt`: 16 MD values parsed, x_C16 = N16/(N16+N6) of the HV-1
    table, same x for H^E and V^E, CSV headers and units as expected, x₁ + x₂ = 1, groups
    H^E 298/313/349 K and V^E 293/303/313 K as in v22 Figure 2: all True.
  - In v22 Figure 2 the experimental points use x_C16 = 1 − x₁ correctly (checked on the 5
    Holleman 349 K and 14 V^E 313 K points). The dashed "PC-SAFT 472 K / 8 bar" curve,
    read by eye (min ≈ −0.058 kJ mol⁻¹ near x ≈ 0.38, max ≈ +0.025 near x ≈ 0.9), matches
    the CSV's PC-SAFT g^E column (−57.9 J mol⁻¹ at x₁ = 0.371, +25.1 J mol⁻¹ at x₁ =
    0.911) plotted against x₁; the CSV's h^E column at that condition reaches
    −1341 J mol⁻¹ (x₁ = 0.731). Unconfirmed; for the PC-SAFT coauthor.
  - PACKMOL sentence: each `~/aveiro/murilo/{298K,370K}/c_XX/pack.inp` packs fewer
    molecules in a 40 Å box (c_20: 47 C16 + 189 C6) than production (`topol.top` of
    298K/c_20: 159 + 636); the production `script` starts from `confout.gro`. How the
    production configurations were built is not in the files checked.
- Decisions (owner, 2026-12-10, "ok"): Figure 2 redrawn here, by script, without the
  PC-SAFT line until its source is confirmed, δ_P in the caption only (bars ±σ). Agent's
  choices: same palette as `src/abc/plot_abc.py` (MD 298/370 K in categorical slots 1–2),
  experimental points in grey open markers, shape by temperature; MD points joined by lines
  with the pure components at 0, as in v22.
- Problems:
  - Missed at `/start-session`: `data/manuscript/manuscript_v24_SI_MD.docx` (14:31, after
    the 13:47 end-of-session commit `77494cb`) is in no journal entry; it begins
    "Supporting Information: MD sections" (295 paragraphs) and holds 8 media files, not
    checked for use. To check before sending.
  - The source of the v22 PC-SAFT curve is unknown (above).
- Next: with the owner's ok, put `runs/fig2/fig2.png` into v24, new caption (no PC-SAFT;
  δ_P stated), drop "and PC-SAFT predictions" from §4.2, resolve comment 900; owner settles
  D2, 901 (references, Crossref check), 902 (SI numbering), the PACKMOL sentence (cut or ask
  Murilo), C11/C14 replies; ask Edgar about the PC-SAFT curve; then send.

## 2026-12-10 — neumann — Corrected MD text: v23 and lean v24 drafts (tracked against v22)
- Goal: the corrected v22 MD text promised for 2026-12-11 (§4 trim, uncertainties, K, real
  protocol incl. barostat, τ_T and the 370 K pure-C6 pressure), after the H^E/V^E decision.
- Done: pushed `af22c1e` and `4097ff0` (left unpushed by the previous end-of-session).
  Outside git (ADR-0101): `data/drafts/v22_md_text_corrected.md` (rewritten §4, SI sections,
  MD sentences outside §4, owner's notes, number map);
  `data/manuscript/manuscript_v23_draft.docx` (v22 + 875 tracked revisions and comments
  900–902, author "Claude"); `data/manuscript/manuscript_v24_draft.docx` (lean §4, details
  in an SI appendix, built again from v22: 805 revisions, comments 900–902); builders in
  `data/drafts/v23_build/` (stdlib). Checks on both docx: XML parses, other parts
  byte-identical; rejecting the new revisions gives v22's text in every paragraph; the
  accepted text equals the intended text; no nested revisions; equation (6) and figures
  untouched; comment anchors 1/1/1; the three SI tables equal, cell by cell, the tables
  generated from `results/hv/report_hv.txt` and the registered README of
  `results/share-2026-12-10`; every new number traces to `docs/claims.md` or those files,
  except r_max = 1.5 nm (header of all 72 RDF xvg). Not rendered (no Word or LibreOffice on
  neumann). No commit before this one, no job. Ledger: 0 rows; 22 ended jobs outside the
  project skipped.
- Results (checks, not claims):
  - Words in §4, accepted docx text with captions, v22 / v23 / v24: 4.1 664/443/197, 4.2
    427/564/321, 4.3 594/270/163, 4.4 753/630/305, total 2438/1907/986 (−22% and −60%);
    SI appendix 811 (v23), 1526 (v24).
  - RDF windows (xvg headers, 36 files each): `-b 10000` (10–20 ns) at 298 K, `-b 1000`
    (1–20 ns) at 370 K; `-rmax 1.5 -bin 0.005` in all 72. The v22 comparison of RDF peak
    heights between temperatures used different windows; removed from the text.
  - V^E against experiment: the coauthors' file
    (`data/uploads/2026-12-08/HexaneHexadecaneDataProfEudes.csv`, V^E at 293.14 and
    303.14 K; it does not hold the Aucejo 1995 set cited in v22), read by eye at the MD
    compositions: the MD values at 298 K are more negative than experiment at x_C16 = 0.2,
    0.6 and 0.8 and less negative at 0.4. The note "MD 2–4 times the experimental
    magnitude" (`data/manuscript/md_context_chat.md` §8.5) is not borne out by that file.
  - Comment C7 (K, not °C): §4 and Figures 3–4 already use K; °C remains in the Abstract
    and §3 (not MD text).
- Decisions (owner, 2026-12-10): push the two commits ("ok"); H^E/V^E to the coauthors as
  recomputed values with σ, HV-2/HV-3 kept provisional with their limits stated in the text
  (offsets between runs at 298 K; barostat and slow C16 relaxation as candidates; replicate
  runs as the test), no barostat run now ("ok" to the start-of-session proposal); draft
  choices D3 (RDF peak heights without σ removed, no RDF recomputation) and D4 (MD tables to
  the SI, main tables not renumbered) as drafted; a lean v24 with the details in the SI
  (owner's request). D2: the owner chose "the simulated V^E magnitude is larger than
  experiment"; not applied, because the check above contradicts it; both docx state the
  sign agreement only; pending. Agent's choices: v24 built from v22, not v23 (one revision
  layer against the coauthors' version); SI as an appendix of the docx, labels S-MD1–S-MD4
  provisional; comments to the coauthors on Figure 2, the missing references (PME,
  V-rescale, Parrinello–Rahman, C-rescale) and the SI numbering; the PACKMOL sentence kept
  from v22, unverified.
- Problems:
  - The v23 reduction was first reported in chat as −29% (markdown count without the
    Figure 3–4 captions); measured on the docx it is −22%.
  - The D2 recommendation rested on the owner's notes, not on the data; caught by the check
    before it was applied.
  - Figure 2 still shows the v22 MD values; the script that made it is not in the repo.
  - The v24 trim drops the future-work items "runs at intermediate temperatures" and
    "branched C16 isomer" from §4 (their references stay cited elsewhere; no orphans).
  - `/end-session` cannot be started by the agent (disabled for model invocation).
- Next: owner reviews v24 (v23 as fallback) in Word, settles D2, decides who redraws
  Figure 2, answers comments C11 and C14, then sends the text with the package link
  (promised 2026-12-11); then the P2-in-mixtures decision.

## 2026-12-10 — neumann — Data package for the coauthors (12 runs, RDF, analysis code)
- Goal: build the package the corresponding author asked for (v22 email): trajectories and
  inputs of the 12 production systems, RDF files, and the analysis code he suggested we
  send; a download command for the owner; an informal message to him (owner's text).
- Done: `src/share/make_package.py` (`af22c1e`): stages the 12 systems of
  `src/hv/systems.txt` from `~/aveiro/murilo` (read-only) by symlinks, writes a README whose
  tables are read from md.log, mdp files and job scripts, a `MANIFEST.sha256`, then
  `tar | pigz`; `--verify` reads the archive as a stream against the manifest. Run
  interactive (nohup) on the headnode: `runs/share-2026-12-10/c6c16_md_2026-12-10.tar.gz`,
  4019928370 bytes, sha256
  `deb4269fcf4d99a11f0b22c258431ce6eddc77a1eabb040e74c977b8c4660fb5`; 538 files + manifest;
  verify OK (538 members, 0 missing, 0 extra, 0 mismatched); `sha256sum -c` OK; owner
  downloaded it to the laptop, checksum OK. `results/share-2026-12-10` registered (README,
  manifest, tarball checksum, build log; `--check` OK). Message to the coauthor drafted in
  chat. No job. Ledger: 0 rows; 21 ended jobs outside the project skipped.
- Results (checks, not claims):
  - 298 K c_00 (3271): the production tpr is `#topol.tpr.1#` (2026-05-17 18:06; one energy
    group; `gmx dump` parameters equal to the production `#md.log.1#`); `topol.tpr`
    (2026-05-18 11:35, two energy groups) was written for the energy-group rerun. The
    package ships the production files as `topol.tpr` and `md.log`. No analysis of this
    project read the tpr of 3271.
  - Job scripts `script-epyc*` (md.log hosts: n12 at 298 K, n09–n11 at 370 K): steep.mdp →
    equil.mdp → grompp.mdp in all 12; `equil-npt.mdp` (298 K dirs) is called by none.
  - τ_T (md.log): 0.1 ps in 3271, 3270, 3274, 3275, 3677, 3678, 3679; 0.5 ps in 3260, 3265,
    3694, 3680, 3695. Version string 2024.1 at 298 K, 2024.1-spack at 370 K.
  - RDF index group `HDX_C16_term` holds local atom 46 of each C16 (H46, on C15); C16 is
    atom 47. Header of 298 K c_20 `rdf_C16_term.xvg`: `gmx rdf ... -ref COM_HEX
    -sel HDX_C16_term -b 10000 -rmax 1.5 -bin 0.005`.
  - `module load gromacs/2024.1-gcc-12.2.0-lalm24n` now gives `gmx` in the agent's shell
    (the previous entry found none); used for `gmx dump`.
- Decisions (owner's ok, 2026-12-10): send the package as proposed: per run `topol.tpr`,
  `traj_comp.xtc`, `ener.edr`, `topol.top`, both `*_lopls.itp`, `oplsaa.ff/` (without `._*`),
  `steep/equil/grompp.mdp`, `equil-npt.mdp` (298 K), `confout.gro`, `md.log`; RDF xvg + ndx
  (x_C16 0.2–0.8, both T); `src/abc`, `src/hv`, `docs/md-abc.md`, `docs/md-hv.md` by
  `git archive` at the commit; README from the files; sha256 manifest; registered results
  (abc, hv) left out, to go with the corrected text; `.tar.gz` with pigz in
  `runs/share-2026-12-10/`; register the record as `results/share-2026-12-10`. Message: the
  corrected version by 2026-12-11, the link, and the offer to repeat their analyses as a
  double check (parameters agreed first). The data went before the H^E/V^E content
  decision, which now gates the corrected text only. Agent's choices: 3271 ships the
  backups renamed; job scripts, checkpoints, trr and rerun files not shipped.
- Problems:
  - First launch of the build (background tool call) aborted before it started ("Tool
    permission stream closed"); nothing was created; relaunched with nohup.
  - md.log does not print `constraints`; the builder reads it from `grompp.mdp` (fixed
    before `af22c1e`).
  - Python 3.6 `tarfile` warns on extracting the git archive (CVE-2007-4559 filter); the
    execute bits of the `.sh` files were checked in the archive and are kept.
  - The coauthor's email is not in the repo; the request list is the one of the previous
    entry. Per-segment energies go as code only until the corrected text.
  - `runs/share-2026-12-10/stage/` (symlinks only) left in place.
- Next: owner uploads to Drive and sends the link and the message; decide H^E/V^E (barostat
  test or provisional with limits), then the corrected v22 MD text promised for 2026-12-11.

## 2026-12-10 — neumann — H^E/V^E recomputed from the production edr (HV-1 to HV-3)
- Goal: recompute H^E and V^E from the production `ener.edr` with block σ, as the
  corresponding author asked (v22), with the reading rule fixed first.
- Done: reading rule `docs/md-hv.md` and pending claims HV-1..3 (`47a8a19`); code
  `src/hv/` (check, extract, report, runner) with synthetic tests, units checked against an
  independent SI route (`8f87c83`); v22 MD values transcribed before the run, from the
  owner's `data/manuscript/manuscript_v22_tracked.docx` §4.2 (`f4e43b9`); run interactive
  on the headnode (`src/hv/run_hv.sh ~/aveiro/murilo all src/hv/v22_reference.csv`, log
  `logs/run_hv.log`): all checks passed in the 12 systems (edr 0–20 ns every 1 ps; 15
  parameters equal within each T; ref-p 1 bar except 3694, 6 bar; molecule counts);
  `src/hv/diag_hv.py` (`01eb4ef`); `results/hv` registered (15 files, `--check` OK; report
  and checks regenerated from the registered files are identical); claims HV-1 final, HV-2
  and HV-3 provisional. 17 tests pass. No job. Ledger: 0 rows; 21 ended jobs outside the
  project skipped.
- Results (`docs/claims.md`, HV-1 to HV-3): HV-2: H^E positive at 298 K for x_C16 = 0.2,
  0.4, 0.6 and indistinguishable from zero at 0.8; negative at 370 K in all four mixtures;
  V^E negative in all eight. HV-3: 3 of the 8 v22 values differ: H^E at 298 K, x = 0.2
  (0.11008 against +0.030) and x = 0.4 (0.28579 against +0.089), and the most negative V^E
  at 298 K (−0.68132 against −0.57).
- Decisions (owner's ok, 2026-12-10): recompute H^E/V^E (reverses the 2026-12-08 scope for
  H^E/V^E only; memory note updated); the reading rule as proposed (h = (U_pot + p_ref·V)/N,
  kinetic energy left out, block σ as in A/B/C, δ_P from the NPT fluctuations of 3694,
  claims HV-1 descriptive, HV-2 sign, HV-3 agreement with v22); v22 as the HV-3 reference;
  register `results/hv` with HV-1 final and HV-2, HV-3 provisional. Agent's choices recorded
  in `docs/md-hv.md` before the run: check field names (`vdw-type`; `constraints` from
  `grompp.mdp`); transcription of v22 approximations (370 K "≈ −0.23 near x = 0.4–0.6"
  compared at both x; the 298 K V^E range compared with the extremes of the new values).
- Problems:
  - 298 K: H^E and V^E are not smooth in x by several σ (H^E 0.28579 at x = 0.4 against
    0.09036 at x = 0.6): per-system offsets larger than the block σ of one trajectory.
    Cause not established.
  - NPT volume fluctuations group by barostat (`results/hv/diag_hv.txt`): at 298 K
    κ_T = 2.508e-04 to 3.133e-04 1/bar in the Parrinello–Rahman runs against 9.703e-05 to
    1.125e-04 1/bar in the C-rescale runs. `docs/md-abc.md` states that both sample the NPT
    ensemble; for fluctuations these runs do not show it. δ_P (from PR run 3694) is likely
    overestimated: α_P = 7.041e-03 1/K by fluctuation against 1.933e-03 1/K by finite
    difference between 298 and 370 K.
  - The manuscript's H^E (ΔU_inter from energy-group sums, owner's notes
    `data/manuscript/md_context_chat.md` §5) leaves out the PV, bonded, PME
    reciprocal-space and dispersion-correction terms; HV uses the full potential.
  - Permissions: `sed` on a file in `~/aveiro` and `rm -rf` of `src/hv/__pycache__` are
    denied by the settings; grep was used instead, and `__pycache__/` is gitignored.
- Next: owner decides the barostat test and what goes to the coauthors on H^E/V^E (status
  block); then the data package and the §4 trim.

## 2026-12-10 — neumann — Coauthor's v22 and data request: inventory, nothing sent
- Goal: answer the corresponding author's email on manuscript v22 (tracked, received as a
  PDF in chat): shorter §4, uncertainties of every MD number, and a request for the
  trajectories, the P2 method, box statistics and the RDF/segment-energy data.
- Done: read-only session; no commit before this one, no job. Measured the sharing package
  and checked each production `md.log` and mdp against v22 §4.1 (`~/aveiro/murilo/`,
  read-only). Ledger: 0 rows; 21 ended jobs outside the project skipped.
- Results (checks, not claims):
  - Package (xtc, tpr, edr, top/itp, mdp, confout.gro, md.log): 3491884190 bytes for the ten
    systems x_C16 ≥ 0.2, 4128446248 bytes with pure C6 at both T; `oplsaa.ff` 387155 bytes.
    nstxout-compressed 2500 (5 ps), nsteps 10000000; trr holds the last frame only.
  - Molecules HDX/HEX: c_20 159/636, c_40 266/398, c_60 341/228, c_80 398/100, c_100 442/0,
    c_00 0/989; 19780–22100 atoms; confout box 5.97279–5.99215 nm (298 K),
    6.14486–6.27541 nm (370 K).
  - md.log: ref-p 6 bar only in 370 K c_00 (3694), 1 bar elsewhere. Barostat: PR τ_P 2 ps
    (3270, 3271, 3274, 3677, 3678), PR 5 ps (3694, 3695), C-rescale 5 ps (3260, 3265, 3275,
    3679, 3680). equil.mdp NVT nsteps 150000, 500000 (c_60) or 1500000 (c_40);
    equil-npt.mdp (PR, 1500000 steps) at 298 K only.
- Decisions: none. Proposed to the owner, in order: H^E/V^E from the edr with block σ, rule
  first; package of the 12 systems with sha256 manifest and README of the real protocol;
  P2 of C16 in the mixtures by us, rule first (per-pair ⟨P2⟩ as the test, per-molecule sum
  descriptive), sent before the coauthors' result is seen; 370 K pressure; trim §4 last.
- Problems:
  - v22 §4.1 still says 370 K / 6 bar, Parrinello–Rahman τ_P = 2 ps and NVT 10 ns; the files
    above disagree (known since 2026-12-08 for v14).
  - H^E/V^E were never recomputed from these edr; once shared, the coauthors can, and the
    v22 values are untested against them.
  - Email: the RDF values it quotes differ from v22 §4.3, and it calls the RDF figure
    Figure 4 (it is Figure 3). RDF xvg exist (`rdf_segs*/`, c_20–c_80, both T): one
    average, no σ, "C16_term" = H46.
  - 298 K c_00 (3271): `md.log` overwritten by a failed `mdrun -rerun` ("the name of the
    input trajectory file traj_comp.xtc cannot be identical to the name of an output
    file"); the production log is `#md.log.1#` (Finished mdrun).
  - `module load gromacs/2024.1-gcc-12.2.0-lalm24n` in the agent's shell gives no `gmx`;
    parameters were read from md.log instead of `gmx dump`.
  - `~/aveiro/murilo/c6-c16.tar` (19M, 2026-05-07) holds short test runs, not production.
  - Only the v22 PDF is available; editing §4 needs the .docx.
- Next: owner decides the order above and puts the v22 .docx in `data/manuscript/`.

## 2026-12-08 — neumann — A done, figures, v15 draft of the MD section for JC1
- Goal: finish A (job 4580) and answer the coauthors' comment JC1 (manuscript v14) with
  figures and text.
- Done: Later task closed with no file change: the `analysis` block of
  `envs/neumann.environment.yml` is identical to a fresh `conda env export`. Job 4580
  COMPLETED (n12, 00:07:56); `a_extract.py` on the ten run dirs, `report_a.py` →
  `runs/abc/report_a.txt`; `results/abc-a` registered (22 files); ledger row 4580
  (`160bbe3`). Method of the figures and pending B-2, C-2 fixed before any curve or
  profile was looked at; `src/abc/plot_abc.py`, `src/abc/test_plot.py` (`160bbe3`,
  `a8e636b`, `5849b55`); `results/abc-figs` registered (7 files: tables, `checks.txt`, svg;
  `16ef195`); A-1 limit and path fix (`15e1fbb`). Outside git (ADR-0101):
  `data/drafts/abc_draft_JC1.md` (superseded) and `data/manuscript/manuscript_v15_draft.docx`
  (47 revision marks and comments 12–17 by "Claude" on the owner's
  `manuscript_v14.docx`, which is unchanged). Ledger: 1 row (4580), 2.1156 core-hours.
- Results: A-1 final, yes at 298 K and 370 K: d from 0.04039 (x_C16 = 0.8) to 0.31004
  (x_C16 = 0.2) at 298 K and from 0.06297 to 0.44959 at 370 K, 2σ_c + δ ≤ 0.01711
  (`docs/claims.md`). B-2, C-2 final (descriptive). `plot_abc.py` reproduces the
  registered reports in 20 of 20 checks. Cost of A: 2.1556 core-hours (4578, 4579, 4580).
- Decisions (owner's ok, 2026-12-08): A-1 update; figures with descriptive claims B-2 and
  C-2; English draft for JC1; tracked-change edit of the docx; in the text, the A caveat
  and the integration into §4.4, Discussion and Conclusions; as comments, the tensions
  with v14 and the missing comparison of B with experiment; ΔU_mix by pair type and P2 in
  the mixtures left to the owner.
- Problems:
  - `report_a.py` prints δ = 0.00000 (`%.5f`). Check: |mean D(16) − mean D(8)| ≤ 2.44e-06
    kJ/mol per system; per-frame |u_s(16) − u_s(8)| ≤ 7.15e-06 kJ/mol, while group terms
    differ by up to 0.883 kJ/mol (298 K c_20), so the spread sits in a term u_s does not
    use (C6–C6 by elimination, not checked term by term).
  - `register_result.py` refuses binaries ("figs/fig_a.pdf: binary"): `plot_abc.py` also
    writes svg, the registered copy; pdf/png stay in `runs/abc/figs`.
  - Claims pointed to `results/abc-figs/` instead of `results/abc-figs/figs/` (fixed,
    `15e1fbb`).
  - A text: the first draft said the chain ends are perturbed more. Relative to the
    pure-liquid energy of each unit (check, not a claim), (Δu_1/|u_1|)/(Δu_8/|u_8|) =
    0.920–0.950 at 298 K and 1.008–1.021 at 370 K; text and A-1 limits corrected.
  - v14 (comments in the docx): Figure 3 is the PC-SAFT activity-coefficient plot, not the
    segment RDFs the text describes; §4.3 cites C1–C8 only, so the C16 = H46 bug does not
    reach the v14 text; P2(r) is within 2σ of zero from 2.0 to 2.5 nm, against the
    system-size explanation of §4.2; d is larger at 370 K than at 298 K, against the
    "reduction in contrast at 370 K" of §4.3 (not a tested comparison).
  - neumann has no pandoc, LibreOffice, poppler, node or lxml: the PDF was read and the docx
    edited with the Python standard library; the docx was checked (XML parses, reject-all
    view equals v14, accept-all view has the new text once) but not rendered.
  - Job 4580 stderr: "The following dependent module(s) are not currently loaded:
    gcc-runtime/13.2.0-gcc-13.2.0-ct4ttdd (required by: python/3.11.7-gcc-13.2.0-yfk3fy7)";
    harmless, the job runs GROMACS only.
- Next: owner reviews the docx in Word and sends it to the coauthors; owner decides on
  ΔU_mix by pair type and on P2 in the mixtures.

## 2026-12-08 — neumann — A: rule amended (precision margin), production job on n12
- Goal: carry out the owner's choice for A (option 1 of the previous entry).
- Done: amendment 2 of A in `docs/md-abc.md` and claim A-1, before any A output; A
  production code: `systems.txt`, `a_prepare_all.sh`, `a_run.sh`, `a_run_n12.sbatch`,
  `a_extract.py`, `report_a.py`, tests (`353f33c`); `a_prepare.py` handles pure C16 (no C6
  group; HEX itp copied unchanged). The ten systems prepared on the headnode into
  `runs/abc/A/<T>_c_XX/` (commit `353f33c`; N_C16 and N_C6 as in the doc's table). Job 4580
  (abc-A, n12, 16 CPUs) submitted from `runs/abc/A/`; RUNNING at end of session. Ledger:
  0 rows added.
- Results: none yet (A output not produced or seen).
- Decisions (owner's ok, 2026-12-08, option 1): A on n12 with
  `gromacs/2024.1-epyc-avx512-parallel`; each system rerun with 8 and 16 OpenMP threads;
  δ = max |d(16) − d(8)| over the eight comparisons; yes if d > 2σ_c + δ, no if
  d < −(2σ_c + δ); D = u_1 − u_8 per frame, block-averaged, d and σ_c from 16 threads.
- Problems: none new. Check (technical, test6 edr, 10 frames): Σ 2N·u_s vs
  2E(C16,C16) + E(C16,C6) of the two-group rerun differs by up to 3.155 kJ/mol of about
  −40733, the float error already measured.
- Next: when 4580 ends: `a_extract.py` on each `runs/abc/A/<T>_c_XX`, then
  `python src/abc/report_a.py runs/abc/A`, register `results/abc-a`, apply the A-1 rule;
  ledger.

## 2026-12-08 — neumann — B and C done; A blocked on energy-group precision
- Goal: B and C code, tests and runs; A's technical test. Scope (owner): only the analyses
  the coauthors asked for, no new calculations.
- Done: reading-rule clarifications before any output (block of the t = 20 ns frame; σ with
  n − 1) and B/C code with synthetic tests (`31b3466`); B (2 systems) and C (10 systems)
  run interactively on the headnode (`src/abc/run_bc.sh`, log `logs/run_bc.log`);
  registered `results/abc-b`, `results/abc-c`; claims B-1, C-1 final. A: preparation,
  test and check code (`1c7e6c5`, `47c084d`, `1d62cfc`, `6799e01`, `0698c52`); A amended
  to LJ-SR only before any output (`5e4300b`); test jobs 4578 (FAILED) and 4579
  (COMPLETED) on n12. Ledger: 2 rows (4578, 4579), 0.0222 + 0.0178 core-hours.
- Results: B-1 yes: S(298 K) = 0.10779 ± 0.00336, S(370 K) = 0.07062 ± 0.00060,
  d = 0.03717 > 2σ_c = 0.00683. C-1 yes at 370 K, inconclusive at 298 K (x_C16 = 0.8:
  d = −0.00111, 2σ_c = 0.00170); largest |d| 0.00959 (298 K, x_C16 = 0.2). A test: FAIL
  (Problems). Details in `docs/claims.md`.
- Decisions (owner's ok, 2026-12-08): the t = 20 ns frame joins the last block; σ with
  n − 1; A uses LJ-SR only, rerun with coulombtype = Cut-off (option 1); A test as a job on
  n12 with `gromacs/2024.1-epyc-avx512-parallel` (the build of production job 3274);
  deletion of six cache files the agent wrote in `~/aveiro`.
- Problems:
  - MDAnalysis writes `.traj_comp.xtc_offsets.{npz,lock}` next to the xtc it opens: six such
    files were written in read-only `~/aveiro` (298K/c_100/3265, 370K/c_100/3695,
    370K/c_20/3677) during inspection; deleted with the owner's ok. The code now opens
    inputs through symlinks in the run dir; 0 such files left after the runs.
  - grompp refuses the full intramolecular exclusions with PME: "The largest distance
    between excluded atoms is 2.019 nm between atom 12452 and 12499, which is larger than
    the cut-off distance" (ERROR, not a warning) → LJ-SR only. Coul-SR C16–C6 in production
    run 3274 is +91.5 kJ/mol against LJ-SR −15585 kJ/mol (check, t ≥ 1 ns).
  - Rerun setup: the index lacked `System` used by tc-grps (`47c084d`); the lalm24n `gmx` is
    an MPI build without thread-MPI, `-ntmpi` refused (`1d62cfc`).
  - Energy-group LJ sums are not exact in mixed precision. Headnode (AMD Opteron 6344, no
    AVX2; only no-SIMD builds run): total LJ (SR) of frame 0 is −32369.41 kJ/mol with 1
    OpenMP thread, −32736.55 with 8, −32775.12 with 24. n12, AVX-512 build (job 4579), 10
    frames: max |9 groups − 2 groups| 1.812 kJ/mol, max |16 − 8 threads| 1.344 kJ/mol,
    tolerance 1e-5 relative (0.3266) → FAIL. No double-precision GROMACS is installed.
  - Job 4578 failed in 5 s: n12 has no `git` ("FileNotFoundError: [Errno 2] No such file or
    directory: 'git'") and the job's Python used a spack 3.11.7 standard library. Fix: the
    job runs GROMACS only; `a_prepare.py` and `a_check.py` run on the headnode (`0698c52`).
  - `rm -rf` is denied to the agent: failed test dirs `runs/abc/A/test_298K_c_40`,
    `test2_298K_c_40`, `test3_298K_c_40`, `test5_n12` were kept. `test4_298K_c_40`
    (headnode) and `test6_n12` (job 4579) hold the precision evidence.
- Next: the owner chooses A's path: (1) AVX-512 on n12 with a precision margin measured by
  two thread counts added to the A-1 rule, (2) intermolecular LJ in Python, double
  precision, (3) drop A. B and C results go to the coauthors (owner).

## 2026-12-08 — neumann — Trajectory inventory, A/B/C reading rule, context alert
- Goal: check the legacy trajectories and fix the reading rule of A/B/C before any analysis.
- Done: first push to origin (`beb9e9d`); read-only inventory of the ten trajectories A/B/C
  use (scripts and outputs in the session scratchpad, not kept); experiment doc
  `docs/md-abc.md` and pending claims A-1, B-1, C-1 (`1898631`); glossary terms (this
  commit). Outside the repo: user-level Stop hook `~/.claude/hooks/context-alert.sh` in
  `~/.claude/settings.json` (backup `settings.json.bak-2026-12-08`) that warns once at 150k
  and once at 300k tokens of context. Ledger: 0 project jobs.
- Results: inventory check, not a claim: all ten runs finished (`Finished mdrun`); every
  xtc has 4001 frames, 0–20 ns every 5 ps; every edr 20001 frames; density after 1 ns has
  block means (4 blocks) within ~1 kg/m³ and drift ≤ 0.06 kg/m³ per ns in every system,
  298 K c_60 (job 3275) included.
- Decisions: reading rule of A/B/C, decisions 1–5 of `docs/md-abc.md` incl. the accepted
  barostat deviation (owner's ok, 2026-12-08); context alert at 150k/300k tokens, user-level
  (owner's ok, 2026-12-08).
- Problems (legacy, out of scope, reported to the owner):
  - Both segment-RDF scripts (`298K/06_rdf_segments.sh`, `370K/06_rdf_segments_370K.sh`)
    take local atom 46 as "C16_term"; atom 46 is H46 (on C15), C16 is atom 47. Curves
    labelled C16 are wrong; C1–C15 are right. The context notes say C16=46 too.
  - `MD_excess_properties.csv` (sent to a coauthor): its `rho_298K` column equals the
    `rho_exp` column of `298K/excess_properties_final.csv`, not the densities of the current
    298 K trajectories; its 370 K column matches the trajectories.
  - The c_60 298 K densities of the older tables do not come from production run 3275.
  - Tooling: `module load` inside a bash script does not reach `gmx` on the headnode; load
    the module in the calling shell. `/usr/bin/python3` (3.6) has no `statistics.fmean`.
- Next: B and C code in `src/abc/` with technical tests, then run them; A's technical
  test (10 frames); A's production reruns only with the owner's ok.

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
