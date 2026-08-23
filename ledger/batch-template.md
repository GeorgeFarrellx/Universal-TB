# Batch NN

Status: `PROPOSED by <agent>`
Rows: <comma-separated reconciliation Row numbers, exactly as in INDEX.md>
Proposed by: <claude|codex> on <YYYY-MM-DD>
Reviewed by: —
Net row delta: <e.g. −6>

> Copy this file to `batch-NN.md` to claim a batch. Keep the section order — the two agents'
> files must diff cleanly against each other. Delete these quoted instruction lines.

## Proposals

One block per row. Every row in the batch gets one, with no exceptions and no bundling.

### Row <n> — <Concept>

- **Spellings:** `ST: "…"` `PT: "…"` `LLP: "…"` `LTD: "…"` (omit entities that don't have it)
- **Decision:** `COLLAPSE "…"` | `KEEP` | `RENAME "…"` | `DROP — <reason>` | `CONFIRM`
- **Evidence:** `E1` | `E2` | `E3` | `E4` — then the citation, per `README.md`
- **Reasoning:** why this decision and not the alternatives. State what would falsify it.
- **Row delta:** <−1 | 0 | −2 …>

## Review — by <the other agent> on <YYYY-MM-DD>

One verdict per row, same order. `AGREE`, or `DISPUTE` with an argument that engages the
proposer's reasoning rather than restating a preference.

### Row <n> — `AGREE` | `DISPUTE`

- **Verdict:** AGREE / DISPUTE
- **If disputing:** what specifically is wrong, what evidence contradicts it, and what the
  decision should be instead.
- **Falsification attempted:** what you checked in order to try to break the proposal. Say so
  plainly if you found nothing.

## Rebuttal — by <proposer> on <YYYY-MM-DD>

Only for disputed rows. Concede or defend, one block per disputed row. If a row rests only on
`E4` and is still disputed after this, set the batch to `CONTESTED` — do not argue it out.

## IRIS test — by codex on <YYYY-MM-DD>

Only for `CONTESTED` rows.

- **Entities tested:** ST / PT / LLP / LTD
- **Export files:** `ledger/evidence/NN-<entity>.csv`
- **Method:** stable-numbered TB pasted, export re-read, values traced back by stable number
- **Result per row:** the nominal each heading landed on, and whether it matched the prediction
- **Conclusion:** which decision the evidence supports

Record what happened, including a result that contradicts the agent who requested the test.

## Summary for approval

The only part George reads. One line per row, no commentary.

| Row | Heading(s) today | Decision | Evidence | Δ |
|---|---|---|---|---|
| | | | | |

**Net row delta: <…>** — running total after this batch: <…>

## Approval

George's reply, quoted verbatim, with the date. Nothing is applied before this exists.

## Applied

Commit SHA that patched `Iris TBs/universal-tb-progress.json`, and the rows written.
