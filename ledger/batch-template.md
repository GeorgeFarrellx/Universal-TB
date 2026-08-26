# Batch NN

Status: `PROPOSED by <agent>`
Rows: <comma-separated reconciliation Row numbers, exactly as in INDEX.md>
Proposed by: <claude|codex> on <YYYY-MM-DD>
Reviewed by: —
PR: <URL>
Net physical-row delta: <e.g. -6>

> Copy this file to `batch-NN.md` on the claiming agent's batch branch. Keep the section order.
> Delete quoted instructions before committing.

## Proposals

One block per row. Phase 1 permits only `COLLAPSE "<canonical name>"` or `KEEP`; a typed name
without a collapse/keep choice is not a decision.

### Row <n> — <Concept>

- **Spellings:** `ST: "..."` `PT: "..."` `LLP: "..."` `LTD: "..."` (omit absent entities)
- **Decision:** `COLLAPSE "..."` | `KEEP`
- **Evidence:** `E1` | `E2` | `E3` | `E4`, followed by the required citation
- **Reasoning:** Why this decision and not the alternatives; state what would falsify it.
- **Physical-row delta:** `-(spellings - 1)` for collapse, `0` for keep

## Review — by <other agent> on <YYYY-MM-DD>

One verdict per row, in the same order.

### Row <n> — `AGREE` | `DISPUTE`

- **Verdict:** `AGREE` | `DISPUTE`
- **If disputing:** What is wrong, what evidence contradicts it, and the proposed correction.
- **Falsification attempted:** What you checked to try to break the proposal; say plainly if
  nothing failed.

## Rebuttal — by <proposer> on <YYYY-MM-DD>

Only for disputed rows. Concede or defend once. If disagreement remains, or the disputed row rests
only on E4, set `CONTESTED` and stop arguing.

## IRIS test — by Codex on <YYYY-MM-DD>

Only for `CONTESTED` rows.

- **Entities tested:** ST | PT | LLP | LTD
- **Sanitised export files:** `ledger/evidence/NN-<entity>.csv` or `.xlsx`
- **Method:** Stable-numbered TB pasted, export read back, values traced by stable marker
- **Result per row:** Destination nominal and whether it matched the prediction
- **Conclusion:** Decision supported by the evidence

Record contradictory results as faithfully as supporting ones. Never commit client data.

## Summary for approval

| Row | Heading(s) today | Decision | Evidence | Delta |
|---|---|---|---|---:|
| | | | | |

**Net physical-row delta:** <...> — running total after this batch: <...>

## Approval

Quote George's reply verbatim with the date.

If he approves only part of the batch, set `CHANGES REQUESTED by George`; do not apply a subset.
Record revisions and the other agent's re-review here, then request whole-batch approval again.

## Applied

Commit SHA that patched `Iris TBs/universal-tb-progress.json`, the rows written, and the successful
`python tools/validate_ledger.py` result.
