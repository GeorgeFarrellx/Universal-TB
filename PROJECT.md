# Universal Trial Balance — shared project instructions

## What this project is

George is an accountant. His **PDF-Converter** app turns bank-statement PDFs into an Excel
workbook; he makes adjustments there, maps category summaries to account headings, and formulas
auto-complete a **trial balance** that he pastes into **IRIS Elements Tax and Accounts**.

IRIS has four different TBs by entity type (Sole Trader, Partnership, LLP, Limited Company).
The goal of this repo is **one universal TB** that replaces all four.

This repo is the working home for the **testing stage** — settling heading names and verifying
them against real IRIS exports. When the row list is final it comes back to PDF-Converter as one
clean commit. The Excel build itself has not started.

`AGENTS.md` and `CLAUDE.md` are thin, agent-specific entry points. Do not duplicate shared project
context or rules in them; update this file when guidance applies to both agents.

## Required reading and shared workflow

**Two AI agents work on this at once: Claude and Codex.** Each proposes heading decisions and
vets the other's, trying to disprove them. George's only role is approving finished batches. He
does no importing, exporting, or pasting into IRIS — the agents do all of it.

Read these repository records in order every session:

1. This file — the project design, settled technical decisions, and shared rules.
2. [`ledger/README.md`](ledger/README.md) — the proposal, peer-review, evidence, approval, and
   application protocol.
3. [`ledger/CURRENT_STATE.md`](ledger/CURRENT_STATE.md) — the imported handoff state, approved
   cross-landings, checker limitation, and mapping backlog.
4. [`ledger/INDEX.md`](ledger/INDEX.md) — the 10 Phase 1 batches and their merged status.
5. Open pull requests — an in-flight batch lives in its PR until applied and merged.

These records, not conversation history, are the source of truth. If one service becomes
unavailable, the other resumes from the recorded status.

Shared operating rules:

- **A decision resting only on reasoning (`E4`) cannot be approved over the other agent's
  objection.** It goes to an E1 IRIS test under the role defined in the agent entry files.
- **Never hand-write the `ver` or `acc` state fields.** They record that a real IRIS export was
  checked; writing them by hand fabricates verification.
- **Do not make mapping decisions during repository/setup work.** Proposals and approvals follow
  the ledger lifecycle; George explicitly approves them.
- **Do not push directly to `main`.** Use the branch prefix in the relevant agent entry file.
  Pull requests are non-draft and must be conflict-free and ready to merge at final handoff.
- **Never approve your own proposal** or infer agreement because the other agent is silent.
- Fetch and rebase before writing. Before claiming a batch, inspect both `main` and open PRs; the
  earliest open PR for a batch owns it.
- Run `python tools/validate_ledger.py` before pushing a ledger change.

## Settled design — do not re-litigate without a real blocker

- IRIS **ignores any heading with no value**, and maps incoming rows to its chart by heading
  **NAME** using fuzzy matching. A superset TB containing every heading for all four entity types
  therefore pastes safely into any one of them: irrelevant rows stay blank and IRIS drops them.
- The universal TB is **one physical, single contiguous copy-paste block** — the union of all four
  entities' headings, copied in one go. There is no separate "tail" and no per-entity block.
- The only entity-aware part is the **formulas behind the rows**, gated by a single
  **entity-type dropdown**. The dropdown ensures only entity-appropriate headings ever carry a
  value, so fuzzy matching only ever sees rows that belong to that entity. **This is the safety
  mechanism.** The split is logical, not physical.
- The hard part the dropdown solves is **profit appropriation + capital**:
  - **Sole Trader** → proprietor's capital account (profit → capital, less drawings)
  - **Partnership** → partners' current accounts, split by profit-share ratio
  - **LLP** → members' accounts (members' remuneration / profits due to members)
  - **Limited Company** → retained earnings, *after* a corporation-tax charge
- **Names first, formulas second.** Every formula keys on heading names, so renaming after wiring
  formulas means rework. Do not draft gate formulas until the final row list exists.
- **Preserve the EXACT IRIS heading strings** — spelling and capitalisation. That is what the
  fuzzy match keys on.

## The reconciliation

`Iris Example TBs.csv` holds the four entity heading lists — **706 headings** (137 ST + 140 PT +
212 LLP + 217 LTD). **The four columns are NOT row-aligned by concept**; each is that entity's own
IRIS list in IRIS's own order. A shared row is coincidence.

`build_universal_tb_reconciliation.py` reconciles them into **271 concept rows**:

| Classification | Rows | Meaning |
|---|---|---|
| Common core | 58 | Identical IRIS string in 3–4 entities → one shared row |
| Entity-specific | 139 | Exists for only 1–2 entities → dropdown-gated row |
| Near-duplicate | 74 | Same concept, different spellings → George decides collapse vs keep |

**271** physical rows if every near-duplicate group collapses to one; **395** if every group keeps
all its spellings. 395 is the slot count the numbering scheme is sized for.

## Stable numbering — the key technical decision

When pasting a TB into IRIS for testing, every heading carries a unique number as its value so the
export can be traced back. Numbers are **permanent per heading, not positional** — a heading keeps
its number across every copy, scope and decision change.

Numbers advance in steps of **`SPACING = 1000`**: 1, 1001, 2001, … max 394001.

The guarantee: **no combination of two or more headings can ever total a single heading's number.**
Every single heading is `1 (mod 1000)`; a sum of *k* headings is `k (mod 1000)`; there are only 395
slots (< 1000), so a combination's residue is always 2…395, never 1. Bonus: `value % 1000` is the
**exact count of headings IRIS merged**.

This matters because **IRIS sums entries that land on the same nominal.** An earlier mod-3 scheme
was wrong — a 4-way merge is `1 mod 3`, indistinguishable from a single heading. Real observed
failure: Carriage 14 + Distribution costs 24 = 38, colliding with Wages and salaries = 38.

`build_universal_tb_review.py` **asserts this invariant at build time** (every number `1 (mod
SPACING)`, slot count `< SPACING`) and refuses to build otherwise. If the TB grows past 1000 slots,
raise `SPACING`.

Inherent remaining limitation, not a bug: two *different* combinations can sum to the same value.
The checker reports those as ambiguous with the exact merge count — never as a silent wrong match.

## What we know about IRIS Elements (empirically verified)

1. **Fuzzy-matches on heading name.** Prefix-less names often still map: `Sales` → `Turnover -
   Sales`, `Purchases` → `Cost of sales - Purchases`. George has done much of this simplification
   already and knows from experience what maps; it is being verified rigorously, not assumed.
2. **Sums headings that land on the same nominal** (see stable numbering above).
3. **Can absorb a foreign entity's heading into a broad nominal rather than dropping it.** Observed:
   on a Limited Company TB, `Other business income - Discounts received` (not an LTD heading) landed
   on `Other operating income`. Direct evidence for why the dropdown must keep non-entity rows blank.
4. **Accepts values up to 999,999,999,999** — far above our max single (394,001) or a whole-TB merge
   (~78 million).
5. **Exports as CSV** (`"Name","Debit","Credit"`) **or `.xlsx`** (a real zipped XLSX, sometimes with
   a CSV-ish name; the checker sniffs the `PK` marker).
6. **Calls a sole trader an "Individual"** in file names and on screen.

## The review tool

`index.html` is a **single self-contained page** (no external dependencies, no CDN) generated by
`build_universal_tb_review.py`. It runs from disk, from GitHub Pages, or as a Claude artifact. All
state persists in browser `localStorage`, per origin. It is served at
**https://georgefarrellx.github.io/Universal-TB/** so it works on iPhone.

Per-row controls: **Collapse / Keep** for each near-duplicate group with a live name preview;
**Rename**; **Confirmed as is**; **Drop heading** (struck through, excluded from every paste, with
a reason box) and **Restore heading**; **verification badges ST / PT / LLP / LTD**; **Mark final**
(retires a row to the Finalised view); **working list (★)** with its own filter, counter, export and
compare scope; and a **cross-entity remapping callout** populated only from landings accepted in the
export checker.

Exports: **IRIS paste format** (`heading<TAB>value`, no header row — full TB / changes only / ★
working list), **Copy decisions for Claude** (plain-text summary), and **GitHub sync** (Save/Load
progress with a user-supplied fine-grained PAT kept in `localStorage`).

**Check IRIS export**: load the CSV or `.xlsx` IRIS export after pasting a stable-numbered TB and
every value is traced back to the heading that carried it. Sections: Correctly mapped, Combined on
one nominal, Accepted landings, Landed unexpectedly (each with "Accept this landing"), Unresolved
combined totals, Not found. Entity is **auto-detected from the file name** (`Test Company / LLP /
Individual / Partnership Trial Balance` — any case, spaces or underscores, optional `(1)` suffix).

## Hard rules and gotchas

- **Never hand-edit `index.html`. Always change the generator and rebuild.** This went wrong once:
  PDF-Converter PR #1453 added the Drop heading control by editing the HTML only, the generator
  drifted, and a regeneration would have silently deleted the feature. PR #1478 ported it back into
  the generator. Verified 2026-08-23: the generator reproduces the page byte for byte.
- **The drift check is `git status`.** Rebuild with no source change and the working tree must come
  back clean. Both generators are byte-for-byte reproducible, so any diff means something drifted.
- **Line endings are pinned to LF** by `.gitattributes` (`* text=auto eol=lf`), and the review
  generator writes with `newline="\n"`. Without both, Windows' `core.autocrlf=true` adds a CR per
  line and the byte-for-byte check fails spuriously — this cost real time during setup, where a
  1362-byte size gap looked like content drift but was 1362 CRs.
- **The GitHub sync PAT must be scoped to `Universal-TB`, not PDF-Converter.** The tool remembers
  the token and branch in `localStorage` per origin, so a token left over from when sync pointed at
  PDF-Converter will fail with a 404 that reads like a missing branch. Branch defaults to `main`.
- **Paste values as stable row numbers, not all-1**, or nothing can be traced. The checker detects
  an all-1 paste and says so.
- **Old exports do not match new numbering.** The scheme changed twice (1…395 → mod-3 → mod-1000).
  Re-paste before checking.
- **Progress was deliberately reset to zero** (0/74 decided) because George chose to start the
  decisions again from scratch. An earlier state (70/74 decided, 142 rows) is kept in
  `universal-tb-progress-backup-2026-07-26.json` as reference only. **Do not "restore" it without
  asking.**
- Saving progress via GitHub sync writes to this repo, which triggers a Pages rebuild each save.
  Harmless, but expect the commit noise.
- **Do not claim something is verified if it was not.** State plainly what was not checked.
- Verification tiers: docs/data → static checks; code → `py_compile` plus targeted tests; browser
  behaviour → actually drive the page, don't assert it works.

## Decisions taken 2026-08-23

- **Repo**: `GeorgeFarrellx/Universal-TB`, **public**, Pages serving `main` / root. `index.html` must
  stay at the repo root, and `.nojekyll` must stay committed.
- **`universal-tb-progress.json` lives in this repo**, not PDF-Converter. The tool's `GH_OWNER` /
  `GH_REPO` / `GH_PATH` constants need updating to match. Decisions are therefore public; the
  reconciliation `DATA` blob already was, via the hosted page.
- **Migration ordering**: disable PDF-Converter's `sync-tb-review-tool.yml` *first* — while it is
  live it overwrites this repo's `index.html` on every PDF-Converter `main` push touching the tool.
  Leave the source files in PDF-Converter as a fallback until this repo has completed a full
  generate → Pages → IRIS-check cycle, then delete them along with the workflow and the
  `TB_REVIEW_SYNC_TOKEN` secret.
- **The EOW-001 planning tracker stays in PDF-Converter** as the design record, with pointers both
  ways. Its path there is
  `docs/planning/excel-output-accounts-workflow/EOW-001-summary-adjustments-accounts-iris-tb/planning.md`.
- **Gate formulas are drafted only after the final row list exists.**

## Repo layout

```
PROJECT.md                                           # shared project context and instructions
AGENTS.md                                            # Codex-only entry point
CLAUDE.md                                            # Claude-only entry point
index.html                                             # generated review tool, served by Pages
.nojekyll                                              # must stay committed
.gitattributes                                         # pins LF (see gotchas)
ledger/README.md                                       # shared two-agent decision protocol
ledger/CURRENT_STATE.md                                # portable handoff state and mapping backlog
ledger/INDEX.md                                        # Phase 1 batch status
tools/build_universal_tb_review.py                     # -> index.html at repo root
tools/build_universal_tb_reconciliation.py             # -> Iris TBs/Universal TB Reconciliation.csv
Iris TBs/Iris Example TBs.csv                          # source: the four entity heading lists
Iris TBs/Iris Example TBs Original Source Of Truth.csv
Iris TBs/Universal TB Reconciliation.csv               # the 271-row reconciliation
Iris TBs/universal-tb-progress.json                    # live progress, reset to 0/74 by design
Iris TBs/universal-tb-progress-backup-2026-07-26.json  # reference backup: 70/74
```

`REPO_ROOT` in both generators is derived from the script location, so the `Iris TBs/` folder name
was kept and the reconciliation generator needed no changes at all.

Rebuild:

```
python tools/build_universal_tb_reconciliation.py   # only after editing Iris Example TBs.csv
python tools/build_universal_tb_review.py           # writes index.html
```

## Migration status

**Done in this repo, as of 2026-08-23** — data and both generators migrated from
`PDF-Converter@cc3704f` (`origin/main`), generators repointed, and both verified to reproduce their
output byte for byte. The review generator's only content changes versus the live page were the four
intended ones: `GH_REPO` to `Universal-TB`, and three in-page strings naming the progress file's repo
and the page's own filename.

**Still outstanding in PDF-Converter** (nothing here depends on it, but the first item is
time-sensitive):

1. **Delete `.github/workflows/sync-tb-review-tool.yml`.** While it lives, any push to
   PDF-Converter `main` touching `Iris TBs/universal-tb-review.html` overwrites this repo's
   `index.html` and undoes the migration. Its `TARGET_REPO` is also stale — still
   `GeorgeFarrellx/universal-tb-review`, working only via GitHub's rename redirect.
2. Delete `Iris TBs/*` and `tools/build_universal_tb_*.py` once this repo has completed a full
   generate → Pages → IRIS-check cycle.
3. Delete the `TB_REVIEW_SYNC_TOKEN` Actions secret.
4. Leave the EOW-001 planning tracker in place; add a pointer to this repo.

**Gotcha that cost time here:** a local PDF-Converter checkout can sit behind `origin/main`. The
first attempt copied the pre-#1478 generator (89,063 bytes, no Drop heading port) and produced a
page 4.5KB short. Always take files from `origin/main`, not the working tree — `git fetch` first,
and check `git merge-base --is-ancestor HEAD origin/main`.

## Roadmap

1. **Stage 1 — one canonical name set** ← *here*. Work through the 74 collapse/keep decisions.
2. Stage 2 (optional) — align the Global Rules CSV categories to the simplified names.
3. Stage 3 — recompute the pre-fill table.
4. Stage 4 — Adjustments sheet mapping machinery.
5. Stage 5 — Adjustments → Accounts.
6. Stage 6 — Accounts → Iris TB.
7. Stage 7 — end-to-end verification with a real client file.
8. Stage 8 (parked) — clean view without empty rows.

Between stages 1 and 4: run the four IRIS export checks, one per entity, until every heading is
verified — accepting deliberate cross-mappings, dropping headings not needed — then **Mark final**
and produce the **final universal TB row list** (physical rows in order, each tagged with which
entities' formulas feed it). That list is the spec for stages 4–6.

The Excel work lands in PDF-Converter's `Accounts.xlsx` (output-mode-selected, alongside
`VAT.xlsx`), not the old single template.
