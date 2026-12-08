# 0101. neumann only; the coauthors' material stays out of git
- Status: Accepted
- Date: 2026-12-08. Decided by: owner (Eudes Fileti), proposed by the agent. Process:
  infrastructure.

## Context
The template assumes two machines and says nothing about confidential material. c6-c16
post-processes existing trajectories on neumann for an unpublished manuscript with
coauthors from other institutions.

## Decision
1. neumann only; the owner's laptop receives copies (neumann → laptop). SDumont is not
   used: no clone, no deploy key, no ledger there.
2. The manuscript, context notes and coauthors' data (experimental, PC-SAFT) stay in
   `data/` (gitignored). Docs in git may quote or paraphrase the manuscript; the only
   numbers in git are this project's MD numbers.

## Owner's approval and agent's check
- Owner, 2026-12-08: "Só usaremos a neumann nesse projeto (e o laptop). Nada de SD."; then
  "ok, pra tudo." to this proposal, point 2 included.
- Agent's justification: the analyses need only neumann data; the private GitHub repo
  still leaves the coauthors' unpublished data out of the owner's control.

## Consequences
- The template's SDumont TODO(owner) items do not apply to this project.
