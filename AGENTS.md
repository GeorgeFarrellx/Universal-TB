# Agent instructions

This repo is worked on by **two AI agents at once** — Claude and Codex — who propose heading
decisions and vet each other's. George only approves. Everything either agent decides must be
auditable by the other.

**Read in this order, every session:**

1. [`CLAUDE.md`](CLAUDE.md) — what the project is, the settled design, the stable-numbering
   scheme, and the hard rules. It applies to both agents despite the filename.
2. [`ledger/README.md`](ledger/README.md) — the working protocol: batches, statuses, whose turn
   it is, evidence tiers, how decisions get applied.
3. [`ledger/CURRENT_STATE.md`](ledger/CURRENT_STATE.md) — the imported 2026-08-23 handoff state,
   already-approved cross-landings, the checker limitation, and the later mapping backlog.
4. [`ledger/INDEX.md`](ledger/INDEX.md) — current status of the 10 Phase 1 batches.
5. The repository's open pull requests — an in-flight batch lives in its PR until it is applied
   and merged, so `main` alone is not the whole live state.

Those repository records are the whole context. Do not reconstruct state from conversation
memory. If one service runs out of credits, the other continues from the recorded status.

## Codex's specific role

Codex has a browser and can drive **IRIS Elements** directly, so it owns evidence tier **E1** —
actually pasting a stable-numbered TB and reading the export back to see where each heading
landed. When Claude cannot settle a disagreement by argument it sets the batch to `CONTESTED`;
Codex runs the test and records the result, **including results that contradict whoever requested
the test**.

Neither agent asks George to paste, import, or export anything. He approves, nothing more.

## The rules that matter most

- **Do not make mapping decisions during repository/setup work.** Proposals and approvals follow
  the ledger lifecycle; George explicitly approves them.
- **Work through non-draft pull requests.** Do not push work directly to `main`. Use `codex/...`
  branches for Codex and `claude/...` branches for Claude, and leave every final handoff
  conflict-free and ready to merge.
- **Never hand-edit `index.html`.** It is generated. Change `tools/build_universal_tb_review.py`
  and rebuild. A rebuild with no source change must leave `git status` clean.
- **Never fabricate an IRIS result**, and never hand-write the `ver` or `acc` state fields — they
  are the record that a real export was checked.
- **Never approve your own proposal**, and never mark a row agreed because the other agent went
  quiet.
- **Preserve the exact IRIS heading strings** unless deliberately renaming. The fuzzy match keys
  on them.
- `git fetch` and rebase before writing. Two agents and George all move `main`.
- Before claiming a batch, inspect both `main` and open PRs. The earliest open PR for a batch owns
  it; a later duplicate must close without changing the ledger.
- Run `python tools/validate_ledger.py` before pushing any ledger change.
