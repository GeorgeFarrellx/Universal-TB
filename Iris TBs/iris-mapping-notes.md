# IRIS mapping notes

What was found when test TBs were pasted into IRIS, which landings George approved, and which are
still to decide. It comes from George's handoff of 2026-08-23, first written up in pull request 2.
It records earlier approvals and analysis. It makes no new decisions.

## Two separate kinds of progress

1. **Naming decisions:** `universal-tb-progress.json` shows `0 / 74` near-duplicate groups decided.
2. **Accepted landings:** the handoff reports five groups of landings accepted in the browser after
   the reset (A1 to A5 below). They do not count towards the 74, because they are kept in each row's
   `acc` field and not in its collapse/keep `choice`.

The saved progress file is an empty reset state (`savedAt` 2026-08-13), so it does not hold those
landings. Do **not** take that to mean the approvals never happened, and do not write `acc` fields
by hand to make up for it. A1 to A4 are also in `universal-tb-progress-backup-2026-07-26.json`, from
before the reset. A5 is not.

### Before changing anything in the review tool

The five groups may be saved only in the browser George used. So, in that browser:

1. Open the review page without clearing its saved data.
2. Check that the rows in A1 to A5 show `Maps differently on` with the entities and headings listed.
3. If they do, save progress with the tool's own GitHub save, to a new branch and not to `main`.
   Check what changed, then open a pull request. Never commit the token.
4. If any are missing, stop and tell George. Do not recreate them by editing the JSON.
5. Until this is done, do not load the empty saved progress over what the browser holds.

## Checker limitation after the reset

The tested Universal TB had **272 physical lines**. The blank-state checker reconstructs **289**.
At least these reconciliation rows differ between the blank suggestion and the tested list:

| Row | Blank suggestion | Tested list |
|---:|---|---|
| 5 | Keep | Collapse |
| 15 | Keep | Collapse |
| 16 | Keep | Collapse |
| 17 | Keep | Collapse |
| 37 | Keep | Collapse |
| 47 | Keep | Collapse |
| 60 | Collapse | Keep |
| 72 | Keep | Collapse |
| 174 | Keep | Collapse |
| 185 | Keep | Collapse |
| 191 | Keep | Collapse |

Consequences:

- A blank-state `unique combination` can be mathematically valid but semantically false.
- `unresolved` can mean the checker searched the wrong candidate pool.
- Decode tested exports using stable markers, exact source labels, and accounting meaning.
- Never change collapse/keep merely to make a blank checker total resolve.

## Explicit approvals reported after the reset

These approvals come from George's 2026-08-23 handoff. Whether the browser still holds them needs the
check above. The handoff says George explicitly approved them but does not give his original wording,
so do not quote him.

### A1 — Distribution costs into Carriage on ST/PT

| Source | Marker | Destination |
|---|---:|---|
| Carriage | 13001 | Native Carriage row |
| Distribution costs | 23001 | ST `Cost of sales - Carriage`; PT `Other direct costs - Carriage` |

Exported merge: `13001 + 23001 = 36002`. LLP/LTD retain a native Distribution costs heading, so
no exception was approved for them.

### A2 — Government grants into Other income on ST/PT

| Source | Marker | Destination |
|---|---:|---|
| Other income | 31001 | Native Other income row |
| Government grants | 34001 | ST `Other business income - Other income`; PT `Other income/profits - Other income` |

Exported merge: `31001 + 34001 = 65002`. LTD retains Government grants. LLP was not approved as
part of this decision.

### A3 — Audit fees into Accountancy fees on ST/PT/LLP

| Source | Marker | Destination |
|---|---:|---|
| Accountancy fees | 124001 | Native Accountancy fees row |
| Audit fees | 141001 | ST `Professional fees - Accountancy fees`; PT/LLP `Legal and professional costs - Accountancy fees` |

Exported merge: `124001 + 141001 = 265002`. LTD retains a native Audit fees heading.

### A4 — Rental income and Discounts received into Other operating income on LTD

| Source | Marker | LTD destination |
|---|---:|---|
| Rental income | 27001 | `Other operating income` |
| Discounts received | 29001 | `Other operating income` |
| Other income | 31001 | Native `Other operating income` concept |

Exported merge: `27001 + 29001 + 31001 = 87003`. Only Rental income and Discounts received need
accepted-landing exceptions.

### A5 — Stock-category roll-ups in all entities

Markers:

| Source | Marker |
|---|---:|
| Broad Stocks | 276001 |
| Raw materials and consumables | 277001 |
| Work in progress | 278001 |
| Finished goods | 280001 |

Approved ST/PT landings:

- Raw materials and consumables -> `Current Assets - Stocks`
- Finished goods -> `Current Assets - Stocks`
- Broad Stocks remains native; Work in progress remains separate
- Aggregate: `276001 + 277001 + 280001 = 833003`

Approved LLP/LTD landings:

- Broad `Current Assets - Stocks` -> `Stocks - Finished goods`
- Finished goods remains native; Raw materials and Work in progress remain separately native
- Aggregate: `276001 + 280001 = 556002`

Rationale recorded in the handoff: raw materials are inventory before production; Work in progress
is production already underway, so those categories must not be conflated.

## Next unapproved landing work

Do not start on these just because they are listed here. George approves each mapping separately.

### M1 — ST/PT fixed-asset investments, brought forward

| Source heading | Marker | ST/PT destination |
|---|---:|---|
| Other fixed assets - Investments - b/fwd | 256001 | Same native heading |
| Investments in subsidiaries - B/fwd | 264001 | Other fixed assets - Investments - b/fwd |
| Other investments - listed - B/fwd | 268001 | Other fixed assets - Investments - b/fwd |
| Other investments - unlisted - B/fwd | 272001 | Other fixed assets - Investments - b/fwd |

Candidate total: `256001 + 264001 + 268001 + 272001 = 1060004`. ST and PT exports reportedly
show that total on the broad brought-forward investment nominal. LLP/LTD keep the granular rows.
Status: **unapproved**.

### M2 — ST/PT investment additions

Candidate: `257001 + 265001 + 269001 + 273001 = 1064004`, landing on the broad ST/PT investment
additions nominal. Status: **unapproved; discuss only after M1**.

### M3 — ST/PT investment disposals

Candidate: `258001 + 266001 + 270001 + 274001 = 1068004`, landing on the broad ST/PT investment
disposals nominal. Status: **unapproved; discuss only after M2**.

Operational caution for M1-M3: in a real TB populate either the broad row or its granular
components, not both, or IRIS will add them together.

## Later decoded candidates — analysis only

Every entry below needs its exact source labels checked and George's explicit approval.

### Sole Trader / Partnership

- ST interest payable `591004`: candidate `144001 + 146001 + 147001 + 154001`.
- PT interest payable `590004`: candidate `144001 + 145001 + 147001 + 154001`.
- PT other current assets `890003`: candidate `291001 + 299001 + 300001`.
- PT accruals `643002`: candidate `311001 + 332001`; maturity-classification caveat.
- ST other assets/prepayments `1179004`: candidate `284001 + 296001 + 299001 + 300001`;
  spans different concepts.
- ST/PT drawings `2224006`: candidate
  `347001 + 359001 + 364001 + 380001 + 383001 + 391001`; legal-form concepts differ.
- Leave broad wages, Sundry/Other expenses, Other debtors, Trade creditors, Other liabilities,
  long-term loans, capital brought forward, and capital introduced until late.

### LLP

- Wages `92002`: `37001 + 55001`; includes LTD Directors' salaries and needs legal-form review.
- Other loans `301002`: `147001 + 154001`. The blank checker alternative
  `117001 + 184001` is semantically false.
- Tangible-asset disposal gain/loss `691004`: `167001 + 169001 + 171001 + 184001`.
- Accrued income/prepayments `580002`: `284001 + 296001`.
- Taxes and social security `1003003`: `318001 + 342001 + 343001`.
- Other creditors `1918006`: `313001 + 315001 + 321001 + 322001 + 323001 + 324001`.
- Bank loans over one year `989003`: `326001 + 327001 + 336001`.
- Provisions brought forward `679002`: `338001 + 341001`.
- Drawings `1102003`: `347001 + 364001 + 391001`.
- Members' equity brought forward `2630007`:
  `345001 + 366001 + 378001 + 381001 + 384001 + 386001 + 390001`.
- Introduced `1474004`: `346001 + 367001 + 379001 + 382001`.
- Repaid `1523004`: `368001 + 380001 + 383001 + 392001`.
- Revaluation reserve brought forward `744002`: `370001 + 374001`. The blank checker alternative
  `366001 + 378001` is semantically false.
- Ambiguous: Other business expenses `1098005` includes `175001` plus four unidentified headings.
- Ambiguous: Other debtors `1344004` includes `288001` plus three unidentified headings.

### Limited Company

- Tangible-asset disposal gain/loss `691004`: `167001 + 169001 + 171001 + 184001`.
- Bank loans over one year `653002`: `326001 + 327001`.
- Provisions `1358004`: `338001 + 339001 + 340001 + 341001`.
- Shares issued `725002`: `346001 + 379001`.
- Revaluation reserve brought forward `1115003`: `370001 + 372001 + 373001`.
- Revaluation gain on land/buildings `747002`: `371001 + 376001`.
- Equity dividends `1461004`: `347001 + 359001 + 364001 + 391001`.
- Extra confirmation: Other creditors `2042006`:
  `313001 + 315001 + 348001 + 352001 + 356001 + 358001`.
- Extra confirmation: Directors' salaries `994005`:
  `55001 + 191001 + 192001 + 194001 + 362001`.
- Ambiguous: Share capital - Brought forward `3049009`; nine absorbed markers are not yet
  semantically established.
- Stable marker `147001` is an exact kept spelling in the tested state, not a combination. Blank
  state may misread it because row 60 defaults to Collapse.

## Property insurance — deliberately deferred

Do not record this until the end. The handoff reports a likely IRIS limitation:

- ST: `74001 + 139001 = 213002`, landing on
  `Professional fees - Professional indemnity insurance`.
- PT/LLP: `74001 + 114001 = 188002`, landing on the General insurance nominal.
- LTD: `74001 + 114001 + 139001 = 327003`, landing on
  `Administrative expenses - General - Insurance`.

Any approval discussed before the blank reset was intentionally cleared and is not current.

## The test exports are not in this repo

The four IRIS exports and the older text reports behind these notes were never committed, so the
results here cannot be checked again from this repo alone. This repo is public: never commit a GitHub
token or a file containing real client data.
