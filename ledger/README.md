# The decision ledger — how Claude and Codex work together

This is the canonical protocol for heading decisions. Claude and Codex propose and try to
falsify each other's work; George approves. No agent approves its own proposal.

If you are starting cold, read this file, then `CURRENT_STATE.md`, then `INDEX.md`, then inspect
open pull requests for any batch not yet merged. Repository records are authoritative;
conversation memory is not.

## Roles

| Who | Does | Never does |
|---|---|---|
| **George** | Approves, rejects, or requests changes to finished batches | Routine importing, exporting, pasting into IRIS, or operating the review tool |
| **claude** | Proposes decisions, vets Codex's, records evidence, and applies fully approved batches | Approves its own proposals |
| **codex** | Does the same and, when an authenticated browser is available, runs IRIS round-trips | Approves its own proposals or fabricates a browser result |

Codex normally owns evidence tier **E1** because it can drive the authenticated IRIS browser.
If authentication has expired and only George can restore it, stop and ask only for the login.

## Sources of truth

```
ledger/CURRENT_STATE.md       imported handoff facts, approved landings, and mapping backlog
ledger/INDEX.md               Phase 1 batch status after completed PRs merge
ledger/batch-NN.md            one batch's proposals, review, evidence, approval, and application
ledger/batch-template.md      required structure for a new batch file
ledger/evidence/              sanitised IRIS exports cited by E1 findings
open GitHub pull requests     in-flight batches that have not reached main yet
```

`Iris TBs/universal-tb-progress.json` is the review tool's portable state. Its `state` object is
the browser's `localStorage['utb-decisions-v1']` value. The tool, not an agent's text editor, must
create verification (`ver`) and accepted-landing (`acc`) fields.

## Pull-request ownership and locking

Every batch is one branch and one non-draft pull request:

- Codex branches: `codex/batch-NN-<slug>`
- Claude branches: `claude/batch-NN-<slug>`
- Base branch: `main`

Before claiming a batch:

1. Fetch `origin/main` and inspect `ledger/INDEX.md`.
2. List open pull requests and search for `batch-NN` in the head branch or title.
3. If the batch is still `OPEN` and has no PR, create its branch from current `origin/main`, add
   `ledger/batch-NN.md`, update `INDEX.md`, push, and open a non-draft PR.
4. If two PRs race, the lower PR number owns the batch. Close the later duplicate without
   merging its ledger changes.

Both agents work on the winning PR branch, making one auditable commit per status transition.
Only the next actor named by the current status may change the batch file. The PR must not merge
until the batch is `APPLIED`; at that point it must be conflict-free and ready to merge.

Up to three batches may sit in `PROPOSED` at once. Do not create more until the other agent has
reviewed at least one.

## Batch lifecycle

The status line in `batch-NN.md` and the matching row in `INDEX.md` change together.

| Status | Meaning | Next actor |
|---|---|---|
| `OPEN` | Not started; no batch PR exists | either agent |
| `PROPOSED by <agent>` | Every row has a Phase 1 choice and reasoning | the other agent |
| `DISPUTED by <reviewer>` | Reviewer rejected one or more rows with evidence or argument | proposer, for one rebuttal |
| `CONTESTED` | Disagreement remains after rebuttal, or a disputed row rests only on E4 | Codex, for an IRIS test |
| `TESTED by codex` | E1 evidence is recorded for contested rows | original reviewer |
| `AWAITING APPROVAL` | Both agents agree and the summary is complete | George |
| `CHANGES REQUESTED by George` | George rejected or changed at least one row | original proposer, then the other agent re-reviews changed rows |
| `APPROVED` | George approved the entire current batch and his reply is quoted | either agent may apply |
| `APPLIED` | Approved choices are in the progress JSON and validation passes | merge the PR; done |

`APPROVED` and `APPLIED` are separate so either agent can safely resume after a service or credit
interruption. The applying agent first checks that the quoted approval covers every current row
and that no proposal changed afterwards.

When George replies to an `AWAITING APPROVAL` batch, the agent in that chat records his exact
reply and sets `APPROVED` or `CHANGES REQUESTED by George`. This is mechanical transcription of
George's decision, not agent approval.

### Disputes and testing

The reviewer records one verdict per row and states what it checked in an attempt to break the
proposal. The proposer gets one rebuttal. If disagreement remains, do not keep arguing: mark the
batch `CONTESTED` and obtain E1 evidence.

After Codex records a test, the original reviewer either agrees with the evidence-supported
decision or identifies a concrete defect in the test. An invalid test is repeated; it is not
silently treated as support.

### Partial approval is not application authority

George may reply `BATCH 03 APPROVE EXCEPT 27, 29`. That is **not** approval to apply a subset.
Quote the reply, set `CHANGES REQUESTED by George`, revise the exceptions, and have the other
agent re-review those changes. Unchanged rows keep their recorded agreement, but no row in the
batch is applied until George approves the complete revised batch. Fixed batches are never split
or renumbered.

## Evidence tiers

Every decision cites the strongest tier that supports it.

| Tier | What it is | How to cite |
|---|---|---|
| **E1** | An actual IRIS export confirmed where the heading landed | Name the sanitised file in `ledger/evidence/` and the destination nominal |
| **E2** | An exact IRIS heading string from the repository data | Quote the string and entity column from `Iris TBs/Iris Example TBs.csv` |
| **E3** | George's stated prior knowledge or approval | Quote him verbatim with the date and source handoff/batch |
| **E4** | Reasoning from the data without external confirmation | State the argument and what would falsify it |

A decision resting only on E4 cannot reach `AWAITING APPROVAL` over the other agent's objection.
It goes to `CONTESTED` and receives an IRIS test.

The repository is public. Before committing an E1 export, confirm it is a test export and contains
no client names, balances, tokens, or other private information. If it is not safe to commit, store
only a redacted reproduction and document the redaction.

## Decision vocabulary and exact state mapping

Phase 1 near-duplicate groups have exactly two valid decisions:

| Decision | Progress state | Physical-row delta |
|---|---|---:|
| `COLLAPSE "<canonical name>"` | `choice: "collapse"`; `note` is empty for the default name or holds the approved custom canonical name | `-(spellings - 1)` |
| `KEEP` | `choice: "keep"`; all original spellings remain | `0` |

`RENAME` is not a standalone Phase 1 decision. Typing a name without `choice` can make the current
UI counter look decided while the TB builder still substitutes its recommendation. A custom Phase
1 name must therefore accompany `COLLAPSE`. A note accompanying `KEEP` is commentary only and does
not rename any kept spelling.

Phase 2 may use these decisions on rows whose collapse/keep state is already settled:

| Decision | Meaning | Physical-row delta |
|---|---|---:|
| `RENAME "<new name>"` | Change one retained physical heading | `0` |
| `DROP — <reason>` | Remove the whole concept row from every paste | negative count of physical spellings currently retained for that row |
| `CONFIRM` | Keep the retained heading(s) unchanged | `0` |

For a near-duplicate group, dropping before Phase 1 is settled removes every spelling, so the
delta is `-spellings`, not `-1`. Every batch records its net delta.

## What George sees

An `AWAITING APPROVAL` batch ends with only this compact table:

| Row | Heading(s) today | Decision | Evidence | Delta |
|---|---|---|---|---:|

George can reply:

- `BATCH 03 APPROVE ALL`, or
- `BATCH 03 APPROVE EXCEPT 27, 29` followed by the requested changes.

Quote his reply verbatim with the date under **Approval**. The second form follows the
`CHANGES REQUESTED by George` transition above.

## Applying a fully approved batch

Either agent may apply an `APPROVED` batch:

1. Rebase the batch branch onto current `origin/main` and resolve only genuine batch conflicts.
2. Confirm the quoted approval covers every current proposal and predates no proposal edit.
3. Read `Iris TBs/universal-tb-progress.json` and patch only this batch's row keys.
4. Set Phase 1 `choice` and approved collapse `note` values exactly as documented above.
5. Do not hand-write `ver` or `acc`; those must come from the review tool's export checker.
6. Update `decidedGroups` and `savedAt`, preserving unrelated state.
7. Update the batch and `INDEX.md` to `APPLIED` in the same commit.
8. Run `python tools/validate_ledger.py`, both generator builds, and confirm `git diff` shows no
   generated drift beyond intentional source-derived changes.

The final PR contains the proposal/review history, approval quote, progress-state patch, and
validation result. Merge it only when it is non-draft, conflict-free, and complete.

## Integrity rules

- Never hand-edit `index.html`; change the generator and rebuild.
- Never fabricate an IRIS result or manually create `ver`/`acc` state.
- Never approve your own proposal or infer agreement from silence.
- Never restore `universal-tb-progress-backup-2026-07-26.json` without George's explicit request.
- Never overwrite newer progress by loading the repository's currently empty reset file over a
  browser state that may contain the handoff's accepted landings; follow `CURRENT_STATE.md`.
- Reopening an `APPLIED` decision requires `ledger/batch-NN-reopen.md`, new evidence, peer review,
  and fresh approval.
