# Batch index — Phase 1: the 74 near-duplicate decisions

The canonical status of every batch after completed batch PRs merge. Read `README.md` first for
the protocol, then inspect open PRs for in-flight batches that have not reached `main` yet.

**Phase 1** settles the 74 near-duplicate groups (collapse vs keep), the only rows the
reconciliation marks `Decision Needed = YES`. **Phase 2** — a drop/keep review of the
remaining 197 rows — is not enumerated yet and starts once Phase 1 is `APPLIED` throughout.
Cross-entity landing approvals and later mapping candidates are tracked separately in
[`CURRENT_STATE.md`](CURRENT_STATE.md); `0 / 74` here does not mean there are no accepted
cross-landings.

Batches are fixed: batch N is the Nth group of 8 decision rows in reconciliation `Row`
order. Do not renumber or resize them — resumability depends on them being stable.

## Progress

- Applied Phase 1 decisions: **0 / 74**
- Net physical rows removed by applied Phase 1 decisions: **0**
- Possible size while all 74 remain unresolved: **271–395** physical rows

## Batches

| # | Status | Rows | N | Concepts |
|---|---|---|---|---|
| 01 | `OPEN` | 1, 2, 3, 5, 6, 7, 8, 9 | 8 | Turnover - Sales; Turnover - Fees; Turnover - Reimbursed expenses; Stock movement (in cost of sales); Subcontractor costs; Direct labour; Carriage; Discounts allowed |
| 02 | `OPEN` | 10, 11, 12, 14, 15, 16, 17, 21 | 8 | Commissions payable; Hire of plant & machinery; Other direct costs; Interest receivable; Rental income; Discounts received; Other income; Wages and salaries |
| 03 | `OPEN` | 22, 23, 24, 25, 26, 28, 29, 30 | 8 | Pensions; Bonuses; Employer's NI; Temporary staff and recruitment; Staff training and welfare; Motor expenses; Travel and subsistence; Rent |
| 04 | `OPEN` | 31, 32, 33, 34, 35, 37, 38, 39 | 8 | Rates; Service charges; Light and heat; Cleaning; Use of home; Repairs and maintenance; Telephone and fax; Internet |
| 05 | `OPEN` | 40, 41, 42, 43, 44, 45, 46, 47 | 8 | Postage; Stationery and printing; Courier services; Information and publications; Equipment expensed; Equipment hire; Software; General insurance |
| 06 | `OPEN` | 48, 49, 50, 51, 52, 53, 54, 55 | 8 | Advertising and PR; Entertaining; Accountancy fees; Solicitors fees; Consultancy fees; Management fees; Other legal and professional; Professional indemnity insurance |
| 07 | `OPEN` | 57, 60, 61, 62, 63, 65, 66, 67 | 8 | Bad debts written off; Interest payable - other loans; Finance leases and HP interest/charges; Bank charges; Factoring charges; Depreciation charge; Amortisation of goodwill; Other amortisation |
| 08 | `OPEN` | 68, 69, 70, 71, 72, 74, 75, 171 | 8 | Profit/loss on disposal of land and buildings; Profit/loss on disposal of plant & machinery; Profit/loss on disposal of investments; Subscriptions; Sundry / other expenses; Donations; Loss/(profit) on foreign exchange transactions; Work in progress |
| 09 | `OPEN` | 173, 174, 175, 178, 185, 187, 188, 189 | 8 | Trade debtors; Accrued income and prepayments; Other debtors; Due from group undertakings; Bank / cash at bank; Trade creditors; Overdrafts; Bank loans (short term) |
| 10 | `OPEN` | 190, 191 | 2 | Accruals; Other creditors |

## Status vocabulary

Normal path: `OPEN` -> `PROPOSED by <agent>` -> `AWAITING APPROVAL` -> `APPROVED` -> `APPLIED`.
Disputes may pass through `DISPUTED by <reviewer>`, `CONTESTED`, and `TESTED by codex`; partial
approval becomes `CHANGES REQUESTED by George`. See `README.md` for next actors and update this
table in the same commit that changes a batch file.
