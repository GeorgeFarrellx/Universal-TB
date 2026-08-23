# The decision ledger — how Claude and Codex work on this together

This is the canonical record of every heading decision. Two AI agents propose and vet each
other's work; George only approves. Nothing here is decided by one agent alone.

**If you are an agent starting cold, read this file, then `INDEX.md`, then the batch files for
any batch not yet `APPLIED`. That is the entire state. There is no other context you need.**

## Roles

| Who | Does | Never does |
|---|---|---|
| **George** | Approves or rejects finished batches, in chat, one line per batch | Any importing, exporting, pasting into IRIS, or operating the review tool |
| **claude** | Proposes decisions, vets Codex's, records evidence, applies approved batches | Approves its own proposals |
| **codex** | Same as claude, plus **drives IRIS Elements in a browser** to test how headings actually land | Approves its own proposals |

Codex has a browser and can perform the IRIS round-trip, so it owns evidence tier **E1** (below).
Claude requests an E1 test by setting a batch to `CONTESTED`; Codex performs it and records the
result. Neither agent asks George to fetch or paste anything.

## Files

```
ledger/INDEX.md              the batch table and status of every batch — the first thing to read
ledger/batch-NN.md           one file per batch: proposals, review, disputes, evidence, approval
ledger/evidence/             IRIS exports cited by E1 findings, named <batch>-<entity>.csv|xlsx
```

A batch file is created only by the agent claiming it. `INDEX.md` is edited by whichever agent
just changed a batch's status, in the same commit.

## Batch lifecycle

Every batch moves through these statuses. **The status names whose turn it is — only that agent
may write to the batch file.** This is the entire locking mechanism, and it is what makes the work
resumable if one service runs out of credits mid-flight.

| Status | Meaning | Next actor |
|---|---|---|
| `OPEN` | Not started | either agent |
| `PROPOSED by <agent>` | Every row has a decision and reasoning | the **other** agent |
| `DISPUTED` | Reviewer rejected one or more rows, with argument | the **proposer** (one rebuttal) |
| `CONTESTED` | Still disagreed after rebuttal, or rests only on E4 | **codex** (IRIS test) |
| `TESTED` | E1 evidence recorded for the contested rows | the **reviewer** |
| `AWAITING APPROVAL` | Every row agreed, summary written | **George** |
| `APPROVED` | George said yes; his reply quoted verbatim in the batch file | the agent who asked |
| `APPLIED` | Decisions written into `Iris TBs/universal-tb-progress.json` and committed | done |

`APPROVED` and `APPLIED` are deliberately separate. If an agent runs out of credits between the
two, the other agent picks up an `APPROVED` batch and applies it without re-litigating anything.

### Claiming a batch

To claim batch NN, **create `ledger/batch-NN.md` and push**. Git push is atomic: if the other
agent claimed it first your push is rejected — fetch, see the file exists, take the next `OPEN`
batch. Never claim a batch that already has a file.

Always `git fetch` and rebase onto the latest `origin/main` before writing. Both agents and
George's own commits move `main`.

### If the other agent is unavailable

Keep proposing. Batches pile up in `PROPOSED` and the other agent vets the backlog when it
returns. **Cap: no more than 3 batches sitting in `PROPOSED` at once** — past that, stop and wait,
or the vetting backlog becomes the bottleneck. Never vet your own proposal to clear the queue.

## Evidence tiers

Every decision cites the strongest tier that supports it. This is what makes a claim auditable
rather than an opinion.

| Tier | What it is | How to cite |
|---|---|---|
| **E1** | An actual IRIS export confirmed the heading landed where predicted | Name the file in `ledger/evidence/` and the nominal it landed on |
| **E2** | The exact IRIS heading string, from `Iris TBs/Iris Example TBs.csv` | Quote the string and name the entity column |
| **E3** | George's stated prior knowledge about what maps | Quote him verbatim and date it |
| **E4** | Reasoning from the data, no external confirmation | State the argument in full |

**The hard rule: a decision resting only on E4 cannot reach `AWAITING APPROVAL` if the other agent
disputes it.** It goes to `CONTESTED` and gets an IRIS test. Argument does not settle a
disagreement here — evidence does. This is the point of running two agents.

## Decision vocabulary

These map exactly onto the review tool's controls and onto the state schema below. Use these
words, not prose.

| Decision | Means | Row delta |
|---|---|---|
| `COLLAPSE "<canonical name>"` | The group's spellings become one row with this name | −(spellings − 1) |
| `KEEP` | Retain every spelling as its own row | 0 |
| `RENAME "<new name>"` | Change the heading text | 0 |
| `DROP — <reason>` | Remove from the universal TB entirely | −1 |
| `CONFIRM` | Correct as is, no change | 0 |

Every batch reports its **net row delta**, so the list is visibly shrinking. That is the point of
the exercise: 271 concept rows (395 if nothing collapses) down to the smallest set that still
maps correctly for all four entity types.

Preserve the **exact IRIS heading strings** unless deliberately renaming — the fuzzy match keys
on them.

## What George sees

A batch reaching `AWAITING APPROVAL` ends with a table of one line per row: row number, current
heading(s), the decision, the evidence tier, and the row delta. Nothing else. He replies in chat:

- `BATCH 03 APPROVE ALL`, or
- `BATCH 03 APPROVE EXCEPT 27, 29` (with a reason if he has one)

Quote his reply verbatim into the batch file under **Approval** before applying anything.

## Applying an approved batch

Only the agent that asked for approval applies it, and only for that batch's rows.

1. `git fetch` and rebase onto `origin/main`.
2. Read `Iris TBs/universal-tb-progress.json`. Its `state` object is the review tool's
   `localStorage['utb-decisions-v1']` blob verbatim.
3. Patch **only the keys for this batch's rows**. Never rewrite the whole blob.
4. Update `decidedGroups` and `savedAt`.
5. Commit as `Apply batch NN (<n> decisions approved)` and push.

### State schema

`state` is keyed by the reconciliation `Row` number, as a string. Each entry may carry:

| Field | Type | Meaning |
|---|---|---|
| `choice` | `"collapse"` \| `"keep"` \| `null` | The near-duplicate decision |
| `note` | string | Override/canonical heading name |
| `ok` | bool | Confirmed as is |
| `del` | bool | Dropped from the TB |
| `delnote` | string | Reason for the drop |
| `fin` | bool | Marked final |
| `work` | bool | On the working list |
| `ver` | `{ST\|PT\|LLP\|LTD: true}` | Entity verification badges |
| `acc` | `{ST\|PT\|LLP\|LTD: "nominal"}` | Accepted cross-entity landing |

**Never hand-write `ver` or `acc`.** They are evidence that a real IRIS export was checked, and
must be produced by the tool's own export checker. Writing them by hand fabricates verification.

## Integrity rules

- **Never hand-edit `index.html`** — change the generator and rebuild. See `../CLAUDE.md`.
- **Never fabricate an IRIS result.** If a test was not run, the tier is not E1.
- **Never approve your own proposal**, and never mark a row agreed because the other agent has
  gone quiet.
- **Never restore** `universal-tb-progress-backup-2026-07-26.json` — the reset to 0/74 was
  deliberate.
- If you disagree with a decision already `APPLIED`, do not edit it silently. Open a new batch
  file `ledger/batch-NN-reopen.md`, state the new evidence, and take it through the same cycle.
