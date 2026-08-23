# Agent instructions

This repo is worked on by **two AI agents at once** — Claude and Codex — who propose heading
decisions and vet each other's. George only approves. Everything either agent decides must be
auditable by the other.

**Read in this order, every session:**

1. [`CLAUDE.md`](CLAUDE.md) — what the project is, the settled design, the stable-numbering
   scheme, and the hard rules. It applies to both agents despite the filename.
2. [`ledger/README.md`](ledger/README.md) — the working protocol: batches, statuses, whose turn
   it is, evidence tiers, how decisions get applied.
3. [`ledger/INDEX.md`](ledger/INDEX.md) — current status of all 10 batches. This is the state.

That is the whole context. There is nothing to reconstruct from conversation history — the ledger
is written so either agent can resume cold, which is the point: if one service runs out of
credits, the other continues from the exact same place.

## Codex's specific role

Codex has a browser and can drive **IRIS Elements** directly, so it owns evidence tier **E1** —
actually pasting a stable-numbered TB and reading the export back to see where each heading
landed. When Claude cannot settle a disagreement by argument it sets the batch to `CONTESTED`;
Codex runs the test and records the result, **including results that contradict whoever requested
the test**.

Neither agent asks George to paste, import, or export anything. He approves, nothing more.

## The rules that matter most

- **Never hand-edit `index.html`.** It is generated. Change `tools/build_universal_tb_review.py`
  and rebuild. A rebuild with no source change must leave `git status` clean.
- **Never fabricate an IRIS result**, and never hand-write the `ver` or `acc` state fields — they
  are the record that a real export was checked.
- **Never approve your own proposal**, and never mark a row agreed because the other agent went
  quiet.
- **Preserve the exact IRIS heading strings** unless deliberately renaming. The fuzzy match keys
  on them.
- `git fetch` and rebase before writing. Two agents and George all move `main`.
- Claim a batch by creating its file and pushing — the push either succeeds or tells you someone
  else got there first.
