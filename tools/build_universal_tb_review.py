"""Build the Universal TB reconciliation REVIEW PAGE (EOW-001 Stage 1).

Generates ``index.html`` at the repo root (served by GitHub Pages) from
``Iris TBs/Universal TB Reconciliation.csv``: a single self-contained HTML page
(no external dependencies) for reviewing the universal trial balance union table.
Open the HTML file in any browser — locally from disk works fine.

The page lets George: collapse/keep each near-duplicate group, rename any
heading (with suggestions from his working simplified list embedded below),
tick rows as confirmed, and copy IRIS-ready paste blocks (heading TAB value)
with all-1 or stable-row-number values. Choices persist in the browser's
localStorage per origin; the "Copy decisions for Claude" export is the durable
record of decisions — paste it into a Claude (or other) session to apply.

Regenerate after editing the reconciliation CSV:  python tools/build_universal_tb_review.py
"""

import csv, json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC = REPO_ROOT / "Iris TBs" / "Universal TB Reconciliation.csv"
OUT = REPO_ROOT / "index.html"

ENTS = ["Sole Trader", "Partnership", "LLP", "Limited Company"]
CHIP = {"Sole Trader": "ST", "Partnership": "PT", "LLP": "LLP", "Limited Company": "LTD"}

# George's working simplified-heading list (2026-07-21, explicitly unfinished /
# not source of truth). Used only to SUGGEST a simple name on collapse rows.
GEORGE_LIST = [x.strip() for x in """
Sales
Turnover - Fees
Reimbursed Expenses
Purchases
Increase/Decrease In Stocks
Subcontractor Costs
Direct Labour
Carriage
Discounts Allowed
Commissions Payable
Hire Of Plant & Machinery
Other Direct Costs
Distribution Costs
Wages And Salaries
Directors' Salaries
Pensions
Rental Income
Bonuses
Discounts Received
Employer's NI
Interest Receivable
Temporary Staff And Recruitment
Staff Training And Welfare
Travel And Subsistence
Motor Expenses
Entertaining
Rent
Rates
Service Charges
Light And Heat
Cleaning
Use Of Home
Telephone And Fax
Internet
Postage
Premises Costs - Property Insurance
Stationery And Printing
Courier Services
Information And Publications
Equipment Expensed
Subscriptions
Equipment Hire
Bank Charges
Software
Factoring Charges
General Insurance Costs
Repairs And Maintenance
Depreciation
Amortisation Of Goodwill
Other Amortisation
Bad Debts
Donations
Loss/(Profit) On Foreign Exchange Transactions
Sundry Expenses
Audit Fees
Advertising And PR
Accountancy Fees
Solicitors Fees
Consultancy Fees
Management Fees
Other Legal And Professional
Investment Income - Fair Value Adjustments On Investment Property
Gains And Losses - Gain/Loss From Revaluation Of Tangible Assets
Other Operating Income
Gains And Losses - Gain/Loss On Sale Of Tangible Assets
Legal And Professional Costs - Professional Indemnity Insurance
Other Operating Income - Government Grants
Gains And Losses - Gain/Loss From Revaluation Of Intangible Assets
Gains And Losses - Gain/Loss On Sale Of Intangible Assets
Income From Investments
Gains And Losses - Gain/Loss From Revaluation Of Investment Property
Gains And Losses - Gain/Loss On Sale Of Investment Property
Gains And Losses - Gain/Loss Due To Foreign Exchange Differences
Exceptional Items - Profit/Loss On Disposal Of Land And Buildings
Gains And Losses - Gain/Loss From Changes In Provisions
Exceptional Items - Profit/Loss On Disposal Of Plant & Machinery
Exceptional Items - Profit/Loss On Disposal Of Investments
Exceptional Items - Profit/Loss On Disposal Of Intangible Fixed Assets
Interest Payable - Bank Loans And Overdrafts
Interest Payable - Other Loans
Finance Leases And HP
Other Business Expenses - Partnership Charges
Interest Payable - Non-Equity Dividends
Members' Remuneration - Salaries Paid Under LLP Agreement
Taxation - Corporation Tax
Members' Remuneration - Retirement Benefit Costs
Taxation - Corporation Tax - Prior Year Adjustments
Members' Remuneration - Interest Payable On Members' Capital
Taxation - Deferred Tax
Members' Remuneration - Automatic Division Of Profits
Interest And Alternative Finance Payments - Interest
Called Up Share Capital Not Paid
Depreciation And Loss/Profit On Sale - Profit/Loss On Disposal Of Land And Buildings
Depreciation And Loss/Profit On Sale - Profit/Loss On Disposal Of Plant & Machinery
Depreciation And Loss/Profit On Sale - Profit/Loss On Disposal Of Investments
Land & Buildings - Cost - Transfer To/From Investment Property
Intangible Fixed Assets - Goodwill - Cost - B/Fwd
Intangible Fixed Assets - Goodwill - Cost - Additions
Intangible Fixed Assets - Goodwill - Cost - Disposals
Land & Buildings - Depn - Transfer To/From Investment Property
Intangible Fixed Assets - Goodwill - Cost - Revaluations
Plant & Machinery - Cost - B/Fwd
Intangible Fixed Assets - Goodwill - Amortisation - B/Fwd
Plant & Machinery - Cost - Additions
Intangible Fixed Assets - Goodwill - Amortisation - Provided In Year
Plant & Machinery - Cost - Revaluation
Intangible Fixed Assets - Goodwill - Amortisation - Disposals
Plant & Machinery - Cost - Disposals
Intangible Fixed Assets - Goodwill - Amortisation - Other Increase/(Decrease)
Plant & Machinery - Depn - B/Fwd
Intangible Fixed Assets - Other - Cost - B/Fwd
Land & Buildings - Cost - B/Fwd
Plant & Machinery - Depn - Charge For The Year
Intangible Fixed Assets - Other - Cost - Additions
Land & Buildings - Cost - Additions
Plant & Machinery - Depn - Revaluation
Intangible Fixed Assets - Other - Cost - Disposals
Land & Buildings - Cost - Revaluation
Plant & Machinery - Depn - Disposals
Intangible Fixed Assets - Other - Cost - Revaluations
Land & Buildings - Cost - Disposals
Intangible Fixed Assets - Other - Amortisation - B/Fwd
Land & Buildings - Depn - B/Fwd
Intangible Fixed Assets - Other - Amortisation - Provided In Year
Land & Buildings - Depn - Charge For The Year
Intangible Fixed Assets - Other - Amortisation - Disposals
Motor Vehicles - Cost - B/Fwd
Land & Buildings - Depn - Revaluation
Intangible Fixed Assets - Other - Amortisation - Other Increase/(Decrease)
Motor Vehicles - Cost - Additions
Land & Buildings - Depn - Disposals
Motor Vehicles - Cost - Revaluation
Motor Vehicles - Cost - Disposals
Motor Vehicles - Depn - B/Fwd
Motor Vehicles - Depn - Charge For The Year
Motor Vehicles - Depn - Revaluation
Motor Vehicles - Depn - Disposals
Fixtures & Fittings - Cost - B/Fwd
Computer Equipment - Cost - B/Fwd
Fixtures & Fittings - Cost - Additions
Computer Equipment - Cost - Additions
Fixtures & Fittings - Cost - Revaluation
Computer Equipment - Cost - Revaluation
Fixtures & Fittings - Cost - Disposals
Computer Equipment - Cost - Disposals
Fixtures & Fittings - Depn - B/Fwd
Computer Equipment - Depn - B/Fwd
Fixtures & Fittings - Depn - Charge For The Year
Computer Equipment - Depn - Charge For The Year
Fixtures & Fittings - Depn - Revaluation
Computer Equipment - Depn - Revaluation
Fixtures & Fittings - Depn - Disposals
Computer Equipment - Depn - Disposals
Investment Properties - B/Fwd
Investment Properties - Additions
Investment Properties - Disposals
Investment Properties - Transfer To/From Tangible Fixed Assets
Investment Properties - Revaluation
Investments In Subsidiaries - B/Fwd
Investments In Subsidiaries - Additions
Investments In Subsidiaries - Revaluation
Investments In Subsidiaries - Disposals
Other Investments - Listed - B/Fwd
Other Investments - Listed - Additions
Other Investments - Listed - Revaluation
Other Investments - Listed - Disposals
Other Investments - Unlisted - B/Fwd
Other Investments - Unlisted - Additions
Other Investments - Unlisted - Revaluation
Other Investments - Unlisted - Disposals
Stocks - Raw Materials And Consumables
Debtors Less Than 1 Year - VAT
Work In Progress
Debtors Less Than 1 Year - Trade Debtors
Stocks - Finished Goods
Debtors Less Than 1 Year - Accrued Income And Prepayments
Debtors Less Than 1 Year - Due From Group Undertakings
Debtors Less Than 1 Year - Other Debtors
Debtors - Accrued Income And Prepayments
Debtors - Trade Debtors
Debtors Greater Than 1 Year - Trade Debtors
Debtors - VAT
Debtors Greater Than 1 Year - Accrued Income And Prepayments
Debtors - Due From Group Undertakings
Debtors Greater Than 1 Year - Due From Group Undertakings
Debtors - Other Debtors
Debtors Greater Than 1 Year - Other Debtors
Current Asset Investments - Listed
Cash At Bank And In Hand
Current Asset Investments - Unlisted
Prepayments
Overdrafts
Creditors Less Than 1 Year - VAT
Prepayments And Accrued Income - Accrued Income
Creditors Less Than 1 Year - Bank Loans
Creditors Less Than 1 Year - Finance Lease And HP Contracts
Creditors Less Than 1 Year - Trade Creditors
Creditors Less Than 1 Year - Due To Group Undertakings
Creditors Less Than 1 Year - Other Taxes And Social Security
Creditors Less Than 1 Year - Corporation Tax
Creditors Less Than 1 Year - Accruals
Creditors Less Than 1 Year - Deferred Income
Creditors Less Than 1 Year - Proposed Dividends
Creditors Less Than 1 Year - Accrued Preference Dividends
Creditors Less Than 1 Year - Non-Equity Preference Shares
Creditors Less Than 1 Year - Other Creditors
Creditors Less Than 1 Year - Directors' Loans
Creditors Greater Than 1 Year - Bank Loans
Creditors Greater Than 1 Year - Finance Lease And HP Contracts
Creditors Greater Than 1 Year - Trade Creditors
Provisions For Liabilities - Brought Forward
Creditors Greater Than 1 Year - Due To Group Undertakings
Provisions For Liabilities - Made During Period
Creditors Greater Than 1 Year - Accruals
Provisions For Liabilities - Utilised
Other Fixed Assets - Investments - B/Fwd
Creditors Greater Than 1 Year - Other Taxes And Social Security
Creditors Greater Than 1 Year - Deferred Income
Members Capital Classified As Debt - Brought Forward
Other Fixed Assets - Investments - Additions
Members Capital Classified As Debt - Introduced
Creditors Greater Than 1 Year - Corporation Tax
Members Capital Classified As Debt - Repaid
Other Fixed Assets - Investments - Disposals
Members Capital Classified As Debt - Other Movements
Creditors Greater Than 1 Year - Other Creditors
Creditors Greater Than 1 Year - Non-Equity Preference Shares
Loans From Members - Brought Forward
Creditors Greater Than 1 Year - Directors' Loans
Loans From Members - Introduced
Loans From Members - Repaid
Current Assets - Trade Debtors
Loans From Members - Other Movements
Deferred Tax - Brought Forward
Members Retirement Benefit Liabilities - Brought Forward
Deferred Tax - Charged To Other Comprehensive Income
Deferred Tax - Charged To The Profit & Loss Account
Members Retirement Benefit Liabilities - Charged To Remuneration
Current Assets - Other Debtors
Members Retirement Benefit Liabilities - Transferred To Creditors
Members Retirement Benefit Liabilities - Drawings
Members Retirement Benefit Liabilities - Other Movements
Share Capital - Brought Forward
Current Assets - Cash In Hand
Profits Due To Members - Brought Forward
Share Capital - Shares Issued
Profits Due To Members - Members' Remuneration
Current Assets - Other Current Assets
Share Capital - Shares Redeemed
Profits Due To Members - Allocation Of Profits
Share Premium - Brought Forward
Share Premium - On Shares Issued
Profits Due To Members - Other Movement
Share Premium - Expenses Of Issue
Members Equity Capital - Brought Forward
Revaluation Reserve - Deferred Taxation Arising On Revaluation
Members Equity Capital - Introduced
Fair Value Reserve - Brought Forward
Revaluation Reserve - Brought Forward
Members Equity Capital - Repaid
Revaluation Reserve - Gain On Revaluation Of Land And Buildings
Fair Value Reserve - Transfer To/From Profit And Loss Account
Members Equity Capital - Other Movements
Capital Redemption Reserve - Brought Forward
Revaluation Reserve - Movement In Year
Capital Contribution Reserve - Brought Forward
Capital Redemption Reserve - Transfer From Share Capital
Revaluation Reserve - Gain On Revaluation Of Subsidiaries Etc
Capital Contribution Reserve - Movement In The Year
Capital Account - Balance At Start Of Period
Revaluation Reserve - Other Movements
Profit And Loss Account - Brought Forward
Other Reserves - Brought Forward
Equity Dividends & Drawings
Capital Account - Capital Introduced
Other Reserves - Allocation Of Profits To Members
Profit And Loss Account - Transfer To Capital Redemption Reserve
Other Reserves - Movement In Year
Profit And Loss Account - Share Adjustments
""".strip().splitlines()]
GL_NORM = {}
for g in GEORGE_LIST:
    GL_NORM.setdefault(" ".join(g.lower().split()), g)


def norm(s):
    return " ".join(s.lower().split())


def leaf(s):
    return s.rsplit(" - ", 1)[-1]

rows = []
with open(SRC, newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        spellings = []
        for e in ENTS:
            s = r[e].strip()
            if not s:
                continue
            for sp in spellings:
                if sp["text"] == s:
                    sp["ents"].append(CHIP[e])
                    break
            else:
                spellings.append({"text": s, "ents": [CHIP[e]]})
        rec = r["Recommendation"]
        if rec.startswith("Collapse"):
            rshort = "Collapse"
        elif rec.startswith("Keep"):
            rshort = "Keep"
        elif rec.startswith("Shared"):
            rshort = "Shared"
        else:
            rshort = "Gated"
        # Default canonical spelling if the group collapses: the spelling used by
        # the most entities; tie broken by the shortest string (e.g. ST/PT "Sales"
        # beats LLP/LTD "Turnover - Sales").
        canon = max(spellings, key=lambda s: (len(s["ents"]), -len(s["text"])))["text"]
        # Simple-name suggestion for collapse rows:
        # 1) a bare leaf of any spelling that appears in George's working list;
        # 2) else a full spelling that appears in George's list (shortest);
        # 3) else the prefix-stripped leaf of the default canonical spelling.
        simple, simple_src = None, "strip"
        for sp in spellings:
            hit = GL_NORM.get(norm(leaf(sp["text"])))
            if hit:
                simple, simple_src = hit, "list"
                break
        if simple is None:
            full_hits = [GL_NORM[norm(sp["text"])] for sp in spellings if norm(sp["text"]) in GL_NORM]
            if full_hits:
                simple, simple_src = min(full_hits, key=len), "list"
        # (strip fallback resolved in a second pass below, once all leaves are known)
        rows.append({
            "n": int(r["Row"]),
            "sec": r["Section"],
            "concept": r["Concept"],
            "cls": r["Classification"],
            "ents": r["Entities"],
            "sp": spellings,
            "rec": rshort,
            "dec": r["Decision Needed"] == "YES",
            "canon": canon,
            "simple": simple,
            "simpleSrc": simple_src,
            "notes": r["Notes"],
        })

# Second pass: prefix-strip fallback for rows with no working-list match, but only
# when the stripped leaf is unique across the whole universal TB — a leaf like
# "Repaid" or "B/fwd" recurs in many movement schedules and would be a useless
# (and dangerous) heading, so those rows get no strip suggestion.
from collections import Counter
leaf_counts = Counter(norm(leaf(r["canon"])) for r in rows)
for r in rows:
    if r["simple"] is None:
        cand = leaf(r["canon"])
        r["simple"] = cand if leaf_counts[norm(cand)] == 1 else r["canon"]
        r["simpleSrc"] = "strip"

sections = []
for r in rows:
    if r["sec"] not in sections:
        sections.append(r["sec"])

data = json.dumps({"rows": rows, "sections": sections}, ensure_ascii=False)

n_core = sum(1 for r in rows if r["cls"] == "Common core")
n_spec = sum(1 for r in rows if r["cls"] == "Entity-specific")
n_near = sum(1 for r in rows if r["cls"] == "Near-duplicate")
n_dec = sum(1 for r in rows if r["dec"])
n_collapse = sum(1 for r in rows if r["dec"] and r["rec"] == "Collapse")
n_keep = sum(1 for r in rows if r["dec"] and r["rec"] == "Keep")
extra = sum(len(r["sp"]) - 1 for r in rows if r["cls"] == "Near-duplicate")

page = """<title>Universal TB Reconciliation — review</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{
  --bg:#fafbf9; --panel:#f1f4f0; --line:#dde3dd; --ink:#1c2422; --mut:#5c6a63;
  --accent:#1f6e5c; --accent-soft:#e3eee9; --amber:#b26b27; --amber-soft:#f6ead9;
  --chip-bg:#e8ece8; --hl:#fdf6ec; --btn-on-ink:#ffffff;
  --star:#2f6ea8; --star-soft:#e4eef7;
}
@media (prefers-color-scheme: dark){:root{
  --bg:#141917; --panel:#1b211e; --line:#2c342f; --ink:#e4e9e6; --mut:#93a099;
  --accent:#5cb89f; --accent-soft:#1e332c; --amber:#d99a55; --amber-soft:#33271a;
  --chip-bg:#262d29; --hl:#1f2019; --btn-on-ink:#0e1512;
  --star:#6fb3e0; --star-soft:#1b2a36;
}}
:root[data-theme="dark"]{
  --bg:#141917; --panel:#1b211e; --line:#2c342f; --ink:#e4e9e6; --mut:#93a099;
  --accent:#5cb89f; --accent-soft:#1e332c; --amber:#d99a55; --amber-soft:#33271a;
  --chip-bg:#262d29; --hl:#1f2019; --btn-on-ink:#0e1512;
  --star:#6fb3e0; --star-soft:#1b2a36;
}
:root[data-theme="light"]{
  --bg:#fafbf9; --panel:#f1f4f0; --line:#dde3dd; --ink:#1c2422; --mut:#5c6a63;
  --accent:#1f6e5c; --accent-soft:#e3eee9; --amber:#b26b27; --amber-soft:#f6ead9;
  --chip-bg:#e8ece8; --hl:#fdf6ec; --btn-on-ink:#ffffff;
  --star:#2f6ea8; --star-soft:#e4eef7;
}
body{background:var(--bg); color:var(--ink);
  font:14px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; margin:0;}
.wrap{max-width:1220px; margin:0 auto; padding:28px 24px 80px;}
header.mast{display:flex; flex-wrap:wrap; align-items:baseline; gap:8px 18px; margin-bottom:6px;}
h1{font-family:Georgia,"Times New Roman",serif; font-weight:600; font-size:26px; margin:0; text-wrap:balance;}
.sub{color:var(--mut); font-size:13px;}
.lede{max-width:76ch; color:var(--mut); font-size:13px;}
.stats{display:flex; flex-wrap:wrap; gap:10px; margin:18px 0 20px;}
.stat{background:var(--panel); border:1px solid var(--line); border-radius:6px; padding:10px 14px; min-width:104px;}
.stat b{display:block; font-size:20px; font-variant-numeric:tabular-nums; font-weight:650;}
.stat span{font-size:11px; text-transform:uppercase; letter-spacing:.06em; color:var(--mut);}
.stat.dec b{color:var(--amber);}
.stat.prog b{color:var(--accent);}
.bar{position:sticky; top:0; z-index:5; background:var(--bg); border-bottom:1px solid var(--line);
  padding:10px 0; display:flex; flex-wrap:wrap; gap:8px; align-items:center;}
.bar input[type=search]{flex:1 1 180px; min-width:150px; background:var(--panel); color:var(--ink);
  border:1px solid var(--line); border-radius:6px; padding:7px 10px; font:inherit;}
.bar input[type=search]:focus{outline:2px solid var(--accent); outline-offset:1px;}
.chips{display:flex; flex-wrap:wrap; gap:6px;}
button.chip{background:var(--chip-bg); color:var(--ink); border:1px solid var(--line); cursor:pointer;
  border-radius:999px; padding:5px 12px; font:12px/1.2 inherit; font-family:inherit;}
button.chip[aria-pressed="true"]{background:var(--accent); border-color:var(--accent); color:var(--btn-on-ink);}
button.chip:focus-visible, button.act:focus-visible, button.dbtn:focus-visible{
  outline:2px solid var(--accent); outline-offset:2px;}
select{background:var(--panel); color:var(--ink); border:1px solid var(--line); border-radius:6px;
  padding:6px 8px; font:inherit; max-width:180px;}
.count{font-size:12px; color:var(--mut); margin-left:auto; font-variant-numeric:tabular-nums; white-space:nowrap;}
.actions{display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:12px 0 2px;}
button.act{background:var(--panel); color:var(--ink); border:1px solid var(--line); border-radius:6px;
  cursor:pointer; padding:7px 13px; font:13px/1.2 inherit; font-family:inherit; font-weight:600;}
button.act.primary{background:var(--accent); border-color:var(--accent); color:var(--btn-on-ink);}
.actions .hint{font-size:12px; color:var(--mut);}
.tblwrap{overflow-x:auto; margin-top:10px;}
table{border-collapse:collapse; width:100%; min-width:900px;}
th{font-size:11px; text-transform:uppercase; letter-spacing:.07em; color:var(--mut); text-align:left;
  padding:8px 10px; border-bottom:2px solid var(--line); white-space:nowrap;}
td{padding:9px 10px; border-bottom:1px solid var(--line); vertical-align:top;}
tr.sec td{background:var(--panel); font-weight:650; font-size:13px; padding:7px 10px;}
tr.sec .seccount{color:var(--mut); font-weight:400; font-size:12px; margin-left:8px;}
td.num{color:var(--mut); font-variant-numeric:tabular-nums; white-space:nowrap;}
td.concept{font-weight:600; min-width:130px; max-width:200px;}
tr.needdec{background:var(--hl); box-shadow:inset 3px 0 0 var(--amber);}
tr.needdec.done{box-shadow:inset 3px 0 0 var(--accent);}
tr.renamed, tr.confirmed{box-shadow:inset 3px 0 0 var(--accent);}
label.okwrap{display:flex; align-items:center; gap:6px; margin-top:6px; font-size:12px; color:var(--mut);
  cursor:pointer; user-select:none;}
label.okwrap input{accent-color:var(--accent); width:15px; height:15px; cursor:pointer;}
tr.confirmed label.okwrap, tr.renamed label.okwrap{color:var(--accent); font-weight:600;}
.remap{margin-top:8px; font-size:12px; line-height:1.45; color:var(--accent); background:var(--accent-soft);
  border:1px solid var(--accent); border-left-width:4px; border-radius:6px; padding:6px 9px; max-width:290px;}
.remap-h{display:flex; align-items:center; gap:5px; font-weight:700; font-size:10.5px; text-transform:uppercase;
  letter-spacing:.05em; margin-bottom:4px;}
.remap-line{display:flex; flex-wrap:wrap; gap:2px 5px; margin-top:3px;}
.remap-ent{font-weight:700; background:var(--accent); color:var(--btn-on-ink); border-radius:4px;
  padding:0 5px; font-size:11px;}
.remap-to{color:var(--ink);}
.remap-arrow{color:var(--accent); font-weight:700;}
tr.hasremap td.concept::after{content:"\\21c4"; margin-left:6px; color:var(--accent); font-weight:700;
  font-size:12px; vertical-align:1px;}
.sp{margin:0 0 6px;}
.sp:last-child{margin-bottom:0;}
.verrow{display:flex; align-items:center; gap:4px; margin-top:7px; flex-wrap:wrap;}
button.ver-ent{font-size:10px; font-weight:650; letter-spacing:.04em; border-radius:4px; padding:1px 6px;
  background:var(--chip-bg); color:var(--mut); border:1px solid transparent; cursor:pointer; font-family:inherit;}
button.ver-ent.on{background:var(--accent-soft); color:var(--accent); border-color:var(--accent);}
button.ver-ent:focus-visible{outline:2px solid var(--accent); outline-offset:2px;}
button.finbtn{background:var(--panel); border:1px solid var(--line); color:var(--mut);
  border-radius:6px; padding:3px 10px; font:11.5px/1.3 inherit; font-family:inherit; font-weight:600; cursor:pointer;}
button.finbtn.isfin{background:var(--accent); border-color:var(--accent); color:var(--btn-on-ink);}
button.finbtn:focus-visible{outline:2px solid var(--accent); outline-offset:2px;}
tr.finalr{box-shadow:inset 3px 0 0 var(--accent); opacity:.9;}
/* Working-list star: marks the rows currently being changed / tested. */
button.workbtn{margin-left:auto; background:var(--panel); border:1px solid var(--line); color:var(--mut);
  border-radius:6px; padding:2px 8px; font:13px/1.2 inherit; font-family:inherit; cursor:pointer;}
button.workbtn:hover{border-color:var(--star);}
button.workbtn.on{background:var(--star-soft); border-color:var(--star); color:var(--star);}
button.workbtn:focus-visible{outline:2px solid var(--star); outline-offset:2px;}
tr.working{background:var(--star-soft); box-shadow:inset 3px 0 0 var(--star);}
tr.working.finalr{box-shadow:inset 3px 0 0 var(--star);}
tr.working td.concept::before{content:"\\2605"; color:var(--star); margin-right:5px; font-size:11px;}
.stat.work b{color:var(--star);}
/* Dropped headings: kept in the review for the record, but excluded from every
   IRIS paste. Used where an entity's nominal is already reached by other
   headings, so the universal TB does not need a heading of its own for it. */
button.dropbtn{background:var(--panel); border:1px solid var(--line); color:var(--mut);
  border-radius:6px; padding:3px 10px; font:11.5px/1.3 inherit; font-family:inherit; font-weight:600; cursor:pointer;}
button.dropbtn:hover{border-color:var(--amber);}
button.dropbtn.isdrop{background:var(--amber); border-color:var(--amber); color:var(--btn-on-ink);}
button.dropbtn:focus-visible{outline:2px solid var(--amber); outline-offset:2px;}
tr.dropped{background:var(--amber-soft); box-shadow:inset 3px 0 0 var(--amber);}
tr.dropped td.concept, tr.dropped .sp{text-decoration:line-through; opacity:.72;}
tr.dropped td.concept::after{content:" (dropped)"; text-decoration:none; opacity:1;
  color:var(--amber); font-size:11px; font-weight:700; letter-spacing:.02em;}
.dropmsg{color:var(--amber); font-weight:600; font-size:12px; margin-bottom:6px;}
.dropmsg span.src{display:block; color:var(--mut); font-weight:400; margin-top:2px;}
.stat.drop b{color:var(--amber);}
.stbl{display:inline-block; min-width:24px; text-align:right; font-size:10px; font-weight:650;
  font-variant-numeric:tabular-nums; color:var(--mut); background:var(--chip-bg); border-radius:4px;
  padding:1px 5px; margin-right:7px; vertical-align:1px;}
.entchips{display:inline-flex; gap:3px; margin-left:6px; vertical-align:1px;}
.ent{font-size:10px; font-weight:650; letter-spacing:.04em; background:var(--chip-bg); color:var(--mut);
  border-radius:4px; padding:1px 5px;}
.pill{display:inline-block; font-size:11px; font-weight:600; border-radius:999px; padding:2px 9px; white-space:nowrap;}
.pill.core{background:var(--accent-soft); color:var(--accent);}
.pill.spec{background:var(--chip-bg); color:var(--mut);}
.pill.near{background:var(--amber-soft); color:var(--amber);}
td.decide{min-width:190px;}
.sugg{font-size:11.5px; color:var(--mut); margin-bottom:5px; white-space:nowrap;}
.sugg b.Collapse{color:var(--accent);}
.sugg b.Keep{color:var(--amber);}
.canonprev{font-size:12px; margin:-2px 0 6px; color:var(--accent); max-width:260px;}
.canonprev .arrow{color:var(--mut);}
.canonprev b{font-weight:650;}
.canonprev .src{color:var(--mut); font-weight:400; font-size:11px;}
button.simplechip{display:block; background:var(--accent-soft); color:var(--accent); border:1px dashed var(--accent);
  border-radius:6px; cursor:pointer; padding:3px 9px; margin:-2px 0 6px; font:11.5px/1.3 inherit;
  font-family:inherit; text-align:left; max-width:260px;}
button.simplechip:focus-visible{outline:2px solid var(--accent); outline-offset:2px;}
button.simplechip .src{color:var(--mut); font-size:10.5px;}
.dbtns{display:flex; gap:5px; margin-bottom:6px;}
button.dbtn{background:var(--chip-bg); color:var(--ink); border:1px solid var(--line); border-radius:6px;
  cursor:pointer; padding:4px 11px; font:12px/1.2 inherit; font-family:inherit; font-weight:600;}
button.dbtn[aria-pressed="true"].c{background:var(--accent); border-color:var(--accent); color:var(--btn-on-ink);}
button.dbtn[aria-pressed="true"].k{background:var(--amber); border-color:var(--amber); color:var(--btn-on-ink);}
input.note, input.dnote{width:100%; box-sizing:border-box; background:var(--bg); color:var(--ink);
  border:1px solid var(--line); border-radius:6px; padding:5px 8px; font:12px/1.3 inherit; font-family:inherit;}
input.note:focus{outline:2px solid var(--accent); outline-offset:1px;}
input.dnote{border-color:var(--amber);}
input.dnote:focus{outline:2px solid var(--amber); outline-offset:1px;}
td.notes{color:var(--mut); font-size:12.5px; max-width:300px;}
td.notes .warn{color:var(--amber); font-weight:650;}
.empty{padding:40px; text-align:center; color:var(--mut);}
details.ghsync{margin:14px 0 2px; border:1px solid var(--line); border-radius:6px; padding:8px 12px;
  background:var(--panel);}
details.ghsync summary{cursor:pointer; font-size:13px; font-weight:600; color:var(--mut);}
details.ghsync input{background:var(--bg); color:var(--ink); border:1px solid var(--line);
  border-radius:6px; padding:7px 10px; font:13px/1.2 inherit; font-family:inherit;}
details.ghsync input#ghtoken{flex:1 1 260px; min-width:200px;}
details.ghsync code{font-family:ui-monospace,Consolas,monospace; font-size:11.5px;}
dialog#exportdlg, dialog#checkdlg{background:var(--bg); color:var(--ink); border:1px solid var(--line);
  border-radius:8px; max-width:680px; width:92vw; padding:18px;}
dialog#exportdlg::backdrop, dialog#checkdlg::backdrop{background:rgba(0,0,0,.45);}
dialog#exportdlg h2, dialog#checkdlg h2{font-size:16px; margin:0 0 8px;}
dialog#checkdlg{max-width:780px;}
dialog#checkdlg input[type=file]{font:13px/1.3 inherit; font-family:inherit; color:var(--mut);}
.ckdetect{margin:6px 0 0; padding:5px 9px; border-radius:6px; font-size:12px; line-height:1.4;
  background:var(--accent-soft); color:var(--accent); border-left:3px solid var(--accent);}
.ckdetect.warnish{background:var(--amber-soft); color:var(--amber); border-left-color:var(--amber);}
.checkres{max-height:46vh; overflow-y:auto; margin-top:10px;}
.checkres h3{font-size:13px; margin:14px 0 6px;}
.checkres h3.okh{color:var(--accent);}
.checkres h3.badh{color:var(--amber);}
.checkres table{border-collapse:collapse; width:100%; font-size:12px;}
.checkres td, .checkres th{border-bottom:1px solid var(--line); padding:4px 8px; text-align:left; vertical-align:top;}
.checkres th{font-size:10px; text-transform:uppercase; letter-spacing:.06em; color:var(--mut);}
.checkres td.cnum{font-variant-numeric:tabular-nums; color:var(--mut); white-space:nowrap;}
dialog#exportdlg textarea{width:100%; box-sizing:border-box; height:300px; background:var(--panel);
  color:var(--ink); border:1px solid var(--line); border-radius:6px; padding:10px;
  font:12px/1.45 ui-monospace,Consolas,monospace;}
.toast{position:fixed; bottom:18px; left:50%; transform:translateX(-50%); background:var(--ink);
  color:var(--bg); border-radius:6px; padding:8px 16px; font-size:13px; opacity:0; pointer-events:none;
  transition:opacity .2s ease;}
.toast.show{opacity:1;}
@media (prefers-reduced-motion: reduce){.toast{transition:none;}}

/* ---- Phone layout: table collapses to one card per row, no sideways scroll ---- */
@media (max-width:720px){
  .wrap{padding:16px 12px 60px;}
  h1{font-size:20px;}
  .stats{gap:6px;}
  .stat{min-width:86px; padding:8px 10px;}
  .stat b{font-size:17px;}
  /* iOS zooms into focused inputs under 16px — keep all inputs at 16px */
  .bar input[type=search], input.note, input.dnote, select, details.ghsync input{font-size:16px;}
  .bar input[type=search]{flex:1 1 100%;}
  .count{flex-basis:100%; margin-left:0;}
  button.chip{padding:8px 13px;}
  button.act{padding:10px 14px;}
  button.dbtn{padding:8px 16px;}
  .tblwrap{overflow-x:visible;}
  table{min-width:0; display:block;}
  thead{display:none;}
  tbody{display:block;}
  tr{display:block; padding:10px 10px 12px; border-bottom:1px solid var(--line);}
  tr.sec{padding:8px 10px;}
  td{display:block; border:0; padding:2px 0; max-width:none;}
  td.num, td:nth-child(3){display:inline-block; vertical-align:middle; padding-right:8px;}
  td.concept{display:inline-block; vertical-align:middle; padding-right:8px; max-width:none;}
  td:nth-child(4){margin-top:6px;}
  td.decide{margin-top:6px;}
  td.notes{margin-top:4px; font-size:12px;}
  .canonprev, button.simplechip, .sugg{max-width:none;}
  dialog#exportdlg textarea{height:220px; font-size:12px;}
}
</style>

<div class="wrap">
<header class="mast">
  <h1>Universal Trial Balance — reconciliation review</h1>
  <span class="sub">EOW-001 Stage&nbsp;1 · union of the four IRIS entity-type heading lists · PR&nbsp;#1436</span>
</header>
<p class="lede">Amber-striped rows are the __NDEC__ near-duplicate groups that need your call.
On each one, click <b>Collapse</b> or <b>Keep</b> (the stripe turns green once decided). Pressing Collapse
shows the heading the group will become — the default is the spelling shared by the most entities, and where
your working simplified list (or a prefix-strip) offers a shorter name, a dashed green chip suggests it:
click the chip to use it. To use any other name, just type it in the box (e.g. type <i>Sales</i> and the
group collapses into “Sales”); the preview updates as you type. Rows with no decision to make can be
renamed too — every white row has a rename box (and a chip where a simpler name is available), so you can
turn “Cost of sales - Purchases” into just “Purchases” — or tick <b>Confirmed as is</b> to keep the original
name and include the row in your “changes only” paste. The <b>Still to review</b> filter shows whatever
you haven't yet decided, renamed or ticked, so you can work down the list in order. The box also takes plain notes or a typed decision instead of the buttons.
Where a heading isn't needed at all — because the entity's nominal is already reached by other headings —
press <b>Drop heading</b>. The row stays here with a box for the reason, but it leaves every IRIS paste, so
the checker stops expecting it back. Dropped rows are listed in their own section of the decisions export and
under the <b>Dropped</b> filter; <b>Restore heading</b> puts it back with its decision and verification intact.
Your choices are saved in this browser as you go — when you're done, use <b>Copy decisions for Claude</b>
and paste the result back into the chat.</p>

<div class="stats">
  <div class="stat"><b>271</b><span>concept rows</span></div>
  <div class="stat"><b>__NCORE__</b><span>common core</span></div>
  <div class="stat"><b>__NSPEC__</b><span>entity-specific</span></div>
  <div class="stat dec"><b>__NNEAR__</b><span>near-duplicates</span></div>
  <div class="stat"><b>__NCOLLAPSE__ / __NKEEP__</b><span>suggest collapse / keep</span></div>
  <div class="stat prog"><b id="progstat">0 / __NDEC__</b><span>decided</span></div>
  <div class="stat prog"><b id="finstat">0</b><span>finalised</span></div>
  <div class="stat work"><b id="workstat">0</b><span>working on</span></div>
  <div class="stat drop"><b id="dropstat">0</b><span>dropped</span></div>
</div>

<div class="bar">
  <input type="search" id="q" placeholder="Search headings, concepts, notes…" aria-label="Search">
  <div class="chips" role="group" aria-label="Filter rows">
    <button class="chip" data-f="work" aria-pressed="false">&#9733; Working on</button>
    <button class="chip" data-f="all" aria-pressed="false">All</button>
    <button class="chip" data-f="dec" aria-pressed="true">Decisions only</button>
    <button class="chip" data-f="undec" aria-pressed="false">Still to review</button>
    <button class="chip" data-f="Common core" aria-pressed="false">Core</button>
    <button class="chip" data-f="Entity-specific" aria-pressed="false">Entity</button>
    <button class="chip" data-f="fin" aria-pressed="false">Finalised</button>
    <button class="chip" data-f="drop" aria-pressed="false">Dropped</button>
  </div>
  <select id="secsel" aria-label="Jump to section"><option value="">All sections</option></select>
  <span class="count" id="count"></span>
</div>

<div class="actions">
  <button class="act primary" id="copyBtn">Copy decisions for Claude</button>
  <button class="act" id="dlBtn" hidden>Download decisions (.md)</button>
  <button class="act" id="tbCopyBtn">Copy live TB (IRIS paste)</button>
  <button class="act" id="tbCopyMineBtn">Copy my changes only (IRIS paste)</button>
  <button class="act" id="tbCopyWorkBtn">&#9733; Copy working list (IRIS paste)</button>
  <select id="valmode" aria-label="Value pasted next to each heading">
    <option value="one">values: all 1</option>
    <option value="seq">values: stable row numbers</option>
  </select>
  <button class="act" id="tbDlBtn" hidden>Download live TB (.txt)</button>
  <button class="act" id="checkBtn">Check IRIS export…</button>
  <button class="act" id="fillBtn">Accept suggestions for the rest</button>
  <button class="act" id="clearWorkBtn">Clear working list</button>
  <button class="act" id="clearBtn">Clear all my decisions</button>
  <span class="hint">TB copies come out as heading&nbsp;&rarr;&nbsp;tab&nbsp;&rarr;&nbsp;1, ready to paste straight into IRIS.</span>
</div>

<details class="ghsync" id="ghsync">
  <summary>GitHub sync — save/load progress to the repo</summary>
  <div class="actions" style="margin-top:8px">
    <input id="ghtoken" type="password" autocomplete="off" placeholder="GitHub fine-grained token (Contents: read/write)">
    <input id="ghbranch" type="text" placeholder="branch" size="26">
    <button class="act" id="ghSaveBtn">Save progress to GitHub</button>
    <button class="act" id="ghLoadBtn">Load progress from GitHub</button>
  </div>
  <p class="hint" id="ghstatus" style="margin:6px 0 0">Saves your decisions, renames and ticks to
  <code>Iris TBs/universal-tb-progress.json</code> in GeorgeFarrellx/Universal-TB. The token is kept
  only in this browser's local storage — don't enter it on a shared machine.</p>
</details>

<div class="tblwrap">
<table>
  <thead><tr>
    <th>#</th><th>Concept</th><th>Class</th><th>IRIS spellings (with entities)</th>
    <th>Your decision</th><th>Notes</th>
  </tr></thead>
  <tbody id="tb"></tbody>
</table>
<div class="empty" id="empty" hidden>No rows match the current filters.</div>
</div>
</div>

<dialog id="checkdlg">
  <h2>Check an IRIS export</h2>
  <p class="hint" style="margin:0 0 8px">Paste a TB into IRIS using <b>values: stable row numbers</b>, let IRIS map it,
  export the TB from IRIS (CSV <b>or</b> .xlsx both work), then load that file here. Each value in the export is traced
  back to the heading that carried it, so you can see exactly where every heading landed.
  The entity is picked up from the file name where possible &mdash; change it below if it guessed wrong and the check
  re-runs.</p>
  <div class="actions" style="margin:0 0 4px">
    <select id="ckentity" aria-label="Which entity's TB is this export from">
      <option value="ST">This export is a Sole Trader TB</option>
      <option value="PT">This export is a Partnership TB</option>
      <option value="LLP">This export is an LLP TB</option>
      <option value="LTD">This export is a Limited Company TB</option>
    </select>
    <select id="ckscope" aria-label="Compare against">
      <option value="mine">compare: my changes only</option>
      <option value="work">compare: &#9733; working list</option>
      <option value="all">compare: full TB</option>
    </select>
    <input type="file" id="ckfile" accept=".csv,.txt,.xlsx,text/csv,text/plain,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet">
  </div>
  <p class="hint ckdetect" id="ckdetect" hidden></p>
  <div class="checkres" id="checkres"></div>
  <div class="actions" style="margin-top:10px">
    <button class="act" id="ckCopyRep">Copy report</button>
    <button class="act" id="ckDlRep" hidden>Download report (.md)</button>
    <button class="act" id="ckClose">Close</button>
  </div>
</dialog>

<dialog id="exportdlg">
  <h2>Copy this and paste it to Claude</h2>
  <textarea id="exporttxt" readonly aria-label="Decisions export"></textarea>
  <div class="actions" style="margin-top:10px">
    <button class="act primary" id="dlgCopy">Copy</button>
    <button class="act" id="dlgClose">Close</button>
  </div>
</dialog>
<div class="toast" id="toast" role="status"></div>

<script>
const DATA = __DATA__;
const LS_KEY = 'utb-decisions-v1';
const tb = document.getElementById('tb');
const q = document.getElementById('q');
const secsel = document.getElementById('secsel');
const countEl = document.getElementById('count');
const emptyEl = document.getElementById('empty');
const progEl = document.getElementById('progstat');
const toast = document.getElementById('toast');
const dlg = document.getElementById('exportdlg');
let mode = 'dec';

let state = {};
try { state = JSON.parse(localStorage.getItem(LS_KEY) || '{}') || {}; } catch (e) { state = {}; }
function saveState(){ try { localStorage.setItem(LS_KEY, JSON.stringify(state)); } catch (e) {} }
function st(n){ return state[n] || {}; }
function setSt(n, patch){ state[n] = Object.assign({}, state[n], patch); saveState(); }

// A tick says IRIS took the row under the names it had then, so it doesn't count
// while the row would paste different ones.
function pastedNames(n){
  const r = ROWBYN.get(+n), s = st(n), typed = (s.note || '').trim();
  const keep = r.dec && (s.choice || (r.rec === 'Keep' ? 'keep' : 'collapse')) === 'keep';
  return keep ? r.sp.map(sp => sp.text).join('\\n') : typed || (r.dec ? r.canon : r.sp[0].text);
}
function ticks(n){ const s = st(n); return s.ver && s.verFor === pastedNames(n) ? s.ver : {}; }
function setTick(n, entity, on){
  const ver = Object.assign({}, ticks(n)); ver[entity] = on;
  setSt(n, { ver: ver, verFor: pastedNames(n) });
}
// "Final" is for those names too: a renamed row comes back to be tested again.
function isFinal(n){ const s = st(n); return !!s.fin && s.finFor === pastedNames(n); }
function dateOldMarks(){ // ticks and final marks from before the names were kept: taken to be for today's names
  for (const n in state) {
    if (!ROWBYN.has(+n)) continue;
    if (state[n].ver && state[n].verFor === undefined) state[n].verFor = pastedNames(n);
    if (state[n].fin && state[n].finFor === undefined) state[n].finFor = pastedNames(n);
  }
}
function tickButtons(r){
  const ver = ticks(r.n);
  return r.ents.split('+').map(e => '<button type="button" class="ver-ent' + (ver[e] ? ' on' : '') +
    '" data-n="' + r.n + '" data-e="' + e + '" aria-pressed="' + !!ver[e] +
    '" title="' + e + (ver[e] ? ' verified — click to reset' : ' unverified — click to verify') + '">' +
    e + (ver[e] ? ' \\u2713' : '') + '</button>').join('');
}

const decRows = DATA.rows.filter(r => r.dec);

// Stable line numbers: every concept row reserves one slot per spelling in the
// full 395-line expansion, so a heading keeps the SAME number in every copy,
// regardless of collapse/keep choices or which rows are included.
// Spacing between consecutive stable numbers. IRIS SUMS every entry that
// fuzzy-matches the same nominal, so a combined total must never look like a
// single heading. With this spacing every single heading is 1 (mod SPACING) and
// a sum of k headings is k (mod SPACING). SPACING must exceed the largest
// possible merge; there are well under 1000 heading-slots in the whole TB, so
// even IRIS merging the ENTIRE trial balance onto one nominal (the theoretical
// maximum) still reads its count exactly — aliasing is impossible. value %
// SPACING is therefore always the precise number of headings merged.
// Individual numbers stay under ~400,000 and the largest conceivable combined
// total (the whole TB summed) is ~78,000,000 — both far inside IRIS's numeric
// range (it accepts values up to 999,999,999,999).
const SPACING = __SPACING__;
const STABLE = {};
{
  let c = 1;
  for (const r of DATA.rows) { STABLE[r.n] = c; c += SPACING * (r.dec ? r.sp.length : 1); }
}

DATA.sections.forEach(s => {
  const o = document.createElement('option'); o.value = s; o.textContent = s; secsel.appendChild(o);
});

const clsPill = c => c === 'Common core' ? '<span class="pill core">Core</span>'
  : c === 'Entity-specific' ? '<span class="pill spec">Entity</span>'
  : '<span class="pill near">Near-dup</span>';

function esc(s){ return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

function decidedCount(){
  // A dropped row is resolved: the heading is leaving the TB, so collapse/keep
  // no longer applies to it.
  return decRows.filter(r => { const s = st(r.n); return s.choice || s.del || (s.note && s.note.trim()); }).length;
}
function updateProg(){
  progEl.textContent = decidedCount() + ' / ' + decRows.length;
  document.getElementById('finstat').textContent = DATA.rows.filter(r => isFinal(r.n)).length;
  document.getElementById('workstat').textContent = DATA.rows.filter(r => st(r.n).work).length;
  document.getElementById('dropstat').textContent = DATA.rows.filter(r => st(r.n).del).length;
}

function showToast(msg){
  toast.textContent = msg; toast.classList.add('show');
  clearTimeout(showToast.t); showToast.t = setTimeout(() => toast.classList.remove('show'), 2200);
}

function render(){
  const term = q.value.trim().toLowerCase();
  const sec = secsel.value;
  let out = '', shown = 0, curSec = null, secBuf = '', secCount = 0;
  const flush = () => {
    if (curSec !== null && secCount > 0) {
      out += '<tr class="sec"><td colspan="6">' + esc(curSec) +
             '<span class="seccount">' + secCount + ' row' + (secCount>1?'s':'') + '</span></td></tr>' + secBuf;
    }
  };
  for (const r of DATA.rows) {
    const s = st(r.n), fin = isFinal(r.n);
    const decided = !!(s.choice || (s.note && s.note.trim()));
    // 'work' shows every starred row (even finalised ones) so nothing silently
    // drops out of the batch you are actively testing.
    if (mode === 'work') { if (!s.work) continue; }
    else if (mode === 'fin') { if (!fin) continue; }
    else if (mode === 'drop') { if (!s.del) continue; }
    else if (fin) continue;
    if (mode === 'dec' && !r.dec) continue;
    if (mode === 'undec') {
      const reviewed = s.del || (r.dec ? decided : !!((s.note || '').trim() || s.ok));
      if (reviewed) continue;
    }
    if (mode !== 'all' && mode !== 'dec' && mode !== 'undec' && mode !== 'fin' && mode !== 'work'
        && mode !== 'drop' && r.cls !== mode) continue;
    if (sec && r.sec !== sec) continue;
    if (term) {
      const hay = (r.concept + ' ' + r.sec + ' ' + r.notes + ' ' +
                   r.sp.map(x=>x.text).join(' ')).toLowerCase();
      if (!hay.includes(term)) continue;
    }
    if (r.sec !== curSec) { flush(); curSec = r.sec; secBuf = ''; secCount = 0; }
    const sps = r.sp.map((x, k) =>
      '<div class="sp"><span class="stbl" title="Stable paste number">' + (STABLE[r.n] + SPACING * k) + '</span>' +
      esc(x.text) + '<span class="entchips">' +
      x.ents.map(e=>'<span class="ent">'+e+'</span>').join('') + '</span></div>').join('');
    let decCell = '';
    if (s.del) {
      // Dropped: the collapse/keep buttons and the rename box are hidden so the
      // rename can't be mistaken for a note (it would become the pasted heading).
      // choice / note / ver are left untouched in state and come back on restore.
      decCell =
        '<div class="dropmsg">Dropped from the universal TB' +
        '<span class="src">Excluded from every IRIS paste. Listed in the decisions export with the reason below.</span></div>' +
        '<input class="dnote" data-n="' + r.n + '" placeholder="Why is this heading dropped? (optional)" value="' +
        esc(s.delnote || '') + '">';
    } else if (r.dec) {
      const typed = (s.note || '').trim();
      let canonPrev = '';
      if (s.choice === 'collapse') {
        canonPrev = '<div class="canonprev" data-n="' + r.n + '"><span class="stbl" title="Stable paste number">' +
          STABLE[r.n] + '</span><span class="arrow">&rarr; one row: </span><b>&ldquo;' +
          esc(typed || r.canon) + '&rdquo;</b> <span class="src">' + (typed ? '(your name)' : '(default)') + '</span></div>';
        if (!typed && r.simple && r.simple.toLowerCase() !== r.canon.toLowerCase()) {
          canonPrev += '<button class="simplechip" data-n="' + r.n + '" data-s="' + esc(r.simple) + '">' +
            'or simple: &ldquo;' + esc(r.simple) + '&rdquo; <span class="src">' +
            (r.simpleSrc === 'list' ? 'from your working list — click to use' : 'prefix stripped — click to use') +
            '</span></button>';
        }
      }
      decCell =
        '<div class="sugg">suggested: <b class="' + r.rec + '">' + r.rec + '</b></div>' +
        '<div class="dbtns">' +
        '<button class="dbtn c" data-n="' + r.n + '" data-c="collapse" aria-pressed="' + (s.choice==='collapse') + '">Collapse</button>' +
        '<button class="dbtn k" data-n="' + r.n + '" data-c="keep" aria-pressed="' + (s.choice==='keep') + '">Keep</button>' +
        '</div>' + canonPrev +
        '<input class="note" data-n="' + r.n + '" placeholder="Type a heading name, decision or note…" value="' + esc(s.note || '') + '">';
    } else {
      const typed = (s.note || '').trim();
      const cur = r.sp[0].text;
      let renamePrev = '<div class="canonprev rn" data-n="' + r.n + '"' + (typed ? '' : ' hidden') + '>';
      if (typed) renamePrev += '<span class="arrow">&rarr; renamed: </span><b>&ldquo;' + esc(typed) +
        '&rdquo;</b> <span class="src">(your name)</span>';
      renamePrev += '</div>';
      let chip = '';
      if (!typed && r.simple && r.simple.toLowerCase() !== cur.toLowerCase()) {
        chip = '<button class="simplechip" data-n="' + r.n + '" data-s="' + esc(r.simple) + '">' +
          'simple: &ldquo;' + esc(r.simple) + '&rdquo; <span class="src">' +
          (r.simpleSrc === 'list' ? 'from your working list — click to use' : 'prefix stripped — click to use') +
          '</span></button>';
      }
      decCell = '<div class="sugg" style="white-space:normal">' +
        (r.cls === 'Common core' ? 'Shared row — no decision needed' : 'Dropdown-gated — no decision needed') +
        '</div>' + renamePrev + chip +
        '<input class="note" data-n="' + r.n + '" placeholder="Rename this heading (optional)…" value="' + esc(s.note || '') + '">' +
        '<label class="okwrap"><input type="checkbox" class="okbox" data-n="' + r.n + '"' +
        (s.ok ? ' checked' : '') + '> Confirmed as is</label>';
    }
    {
      decCell += '<div class="verrow"><span class="ticks" style="display:contents">' + tickButtons(r) + '</span>' +
        '<button type="button" class="workbtn' + (s.work ? ' on' : '') + '" data-n="' + r.n +
        '" aria-pressed="' + !!s.work + '" title="' +
        (s.work ? 'On your working list — click to remove' : 'Add to your working list (currently changing/testing)') +
        '">' + (s.work ? '\\u2605' : '\\u2606') + '</button>' +
        '<button class="finbtn' + (fin ? ' isfin' : '') + '" data-n="' + r.n + '">' +
        (fin ? 'Unfinalise' : 'Mark final') + '</button>' +
        '<button class="dropbtn' + (s.del ? ' isdrop' : '') + '" data-n="' + r.n +
        '" aria-pressed="' + !!s.del + '" title="' +
        (s.del ? 'Dropped from the universal TB — click to restore'
               : 'Drop this heading: keep the row for the record but leave it out of every IRIS paste') +
        '">' + (s.del ? 'Restore heading' : 'Drop heading') + '</button></div>';
      // Accepted cross-mappings: which nominal this heading is remapped to when
      // pasted into another entity's TB. Populated ONLY by accepting a landing in
      // the Check IRIS export dialog.
      const acc = s.acc || {};
      const accKeys = Object.keys(acc);
      if (accKeys.length) {
        const full = { ST: 'Sole Trader', PT: 'Partnership', LLP: 'LLP', LTD: 'Limited Company' };
        decCell += '<div class="remap" title="Confirmed via Check IRIS export">' +
          '<div class="remap-h">\\u21c4 Maps differently on ' + accKeys.length +
          ' other TB' + (accKeys.length > 1 ? 's' : '') + '</div>' +
          accKeys.map(e => '<div class="remap-line"><span class="remap-ent">' + (full[e] || e) +
            '</span><span class="remap-arrow">&rarr;</span><span class="remap-to">&ldquo;' +
            esc(acc[e]) + '&rdquo;</span></div>').join('') +
          '</div>';
      }
    }
    const notes = esc(r.notes).replace(/^WARNING:/, '<span class="warn">WARNING:</span>');
    const hasRemap = Object.keys(s.acc || {}).length > 0;
    const trCls = ((s.del ? 'dropped'
                        : fin ? 'finalr'
                        : r.dec ? 'needdec' + (decided ? ' done' : '')
                        : ((s.note || '').trim() ? 'renamed' : (s.ok ? 'confirmed' : ''))) +
                   (hasRemap ? ' hasremap' : '') + (s.work ? ' working' : '')).trim();
    secBuf += '<tr' + (trCls ? ' class="' + trCls + '"' : '') + '>' +
      '<td class="num">' + r.n + '</td>' +
      '<td class="concept">' + esc(r.concept) + '</td>' +
      '<td>' + clsPill(r.cls) + '</td>' +
      '<td>' + sps + '</td>' +
      '<td class="decide">' + decCell + '</td>' +
      '<td class="notes">' + notes + '</td></tr>';
    secCount++; shown++;
  }
  flush();
  tb.innerHTML = out;
  emptyEl.hidden = shown > 0;
  countEl.textContent = shown + ' of ' + DATA.rows.length + ' rows';
  updateProg();
}

tb.addEventListener('change', e => {
  const ok = e.target.closest('input.okbox');
  if (!ok) return;
  setSt(+ok.dataset.n, { ok: ok.checked });
  render();
});
tb.addEventListener('click', e => {
  const wb = e.target.closest('button.workbtn');
  if (wb) {
    const n = +wb.dataset.n;
    setSt(n, { work: !st(n).work });
    render();
    return;
  }
  const vb = e.target.closest('button.ver-ent');
  if (vb) {
    const n = +vb.dataset.n, entity = vb.dataset.e;
    setTick(n, entity, !ticks(n)[entity]);
    render();
    return;
  }
  const fb = e.target.closest('button.finbtn');
  if (fb) {
    const n = +fb.dataset.n;
    setSt(n, isFinal(n) ? { fin: false } : { fin: true, finFor: pastedNames(n) });
    render();
    return;
  }
  const db = e.target.closest('button.dropbtn');
  if (db) {
    const n = +db.dataset.n;
    setSt(n, { del: !st(n).del });
    render();
    showToast(st(n).del ? 'Heading dropped — it will not appear in any IRIS paste'
                        : 'Heading restored to the TB');
    return;
  }
  const sc = e.target.closest('button.simplechip');
  if (sc) {
    setSt(+sc.dataset.n, { note: sc.dataset.s });
    render();
    return;
  }
  const b = e.target.closest('button.dbtn');
  if (!b) return;
  const n = +b.dataset.n, c = b.dataset.c;
  setSt(n, { choice: st(n).choice === c ? null : c });
  render();
});
tb.addEventListener('input', e => {
  const dn = e.target.closest('input.dnote');
  if (dn) { setSt(+dn.dataset.n, { delnote: dn.value }); return; }
  const inp = e.target.closest('input.note');
  if (!inp) return;
  const n = +inp.dataset.n;
  setSt(n, { note: inp.value });
  const s = st(n);
  const tr = inp.closest('tr');
  tr.classList.toggle('done', !!(s.choice || (s.note && s.note.trim())));
  const r = DATA.rows.find(x => x.n === n);
  tr.querySelector('.ticks').innerHTML = tickButtons(r);
  const fin = isFinal(n), fb = tr.querySelector('.finbtn');
  tr.classList.toggle('finalr', fin && !s.del);
  fb.classList.toggle('isfin', fin);
  fb.textContent = fin ? 'Unfinalise' : 'Mark final';
  const typed = inp.value.trim();
  const prev = tr.querySelector('.canonprev[data-n="' + n + '"]');
  if (prev && r.dec) {
    prev.innerHTML = '<span class="stbl" title="Stable paste number">' + STABLE[r.n] +
      '</span><span class="arrow">&rarr; one row: </span><b>&ldquo;' +
      esc(typed || r.canon) + '&rdquo;</b> <span class="src">' + (typed ? '(your name)' : '(default)') + '</span>';
  } else if (prev) {
    tr.classList.toggle('renamed', !!typed);
    prev.hidden = !typed;
    prev.innerHTML = typed ? '<span class="arrow">&rarr; renamed: </span><b>&ldquo;' + esc(typed) +
      '&rdquo;</b> <span class="src">(your name)</span>' : '';
  }
  updateProg();
});

document.querySelectorAll('button.chip').forEach(b => b.addEventListener('click', () => {
  mode = b.dataset.f;
  document.querySelectorAll('button.chip').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
  render();
}));
q.addEventListener('input', render);
secsel.addEventListener('change', render);

function exportText(){
  const lines = [];
  lines.push('UNIVERSAL TB RECONCILIATION - GEORGE\\'S DECISIONS');
  lines.push('Decided ' + decidedCount() + ' of ' + decRows.length + ' near-duplicate groups.');
  lines.push('Format: #row  concept  ->  DECISION (suggestion was X)  | note');
  lines.push('On COLLAPSE rows, as "..." is the heading the group becomes; (typed) = my own name, (default) = suggested default.');
  lines.push('');
  for (const r of decRows) {
    const s = st(r.n);
    if (s.del) continue;   // reported in its own DROPPED section below
    const typed = (s.note || '').trim();
    const choice = s.choice ? s.choice.toUpperCase() : 'UNDECIDED';
    let line = '#' + r.n + '  ' + r.concept + '  ->  ' + choice;
    if (s.choice === 'collapse') {
      line += ' as "' + (typed || r.canon) + '" ' + (typed ? '(typed)' : '(default)');
    }
    line += ' (suggested ' + r.rec + ')';
    if (typed && s.choice !== 'collapse') line += '  | ' + typed;
    lines.push(line);
  }
  const dropped = DATA.rows.filter(r => st(r.n).del);
  if (dropped.length) {
    lines.push('');
    lines.push('DROPPED — headings deliberately left out of the universal TB (' + dropped.length + '):');
    lines.push('These are excluded from every IRIS paste. The row is kept here only as a record of the decision.');
    for (const r of dropped) {
      const why = (st(r.n).delnote || '').trim();
      lines.push('#' + r.n + '  ' + r.concept + ':  "' + r.sp[0].text + '"  -> DROPPED' + (why ? '  | ' + why : ''));
    }
  }
  const renamed = DATA.rows.filter(r => !r.dec && !st(r.n).del && (st(r.n).note || '').trim());
  if (renamed.length) {
    lines.push('');
    lines.push('RENAMES ON NO-DECISION ROWS (' + renamed.length + '):');
    for (const r of renamed) {
      lines.push('#' + r.n + '  ' + r.concept + ':  "' + r.sp[0].text + '"  ->  "' + st(r.n).note.trim() + '"');
    }
  }
  const confirmed = DATA.rows.filter(r => !r.dec && !st(r.n).del && st(r.n).ok && !(st(r.n).note || '').trim());
  if (confirmed.length) {
    lines.push('');
    lines.push('CONFIRMED AS-IS (no rename) (' + confirmed.length + '):');
    for (const r of confirmed) {
      lines.push('#' + r.n + '  ' + r.concept + ':  "' + r.sp[0].text + '"');
    }
  }
  const accRows = DATA.rows.filter(r => { const a = st(r.n).acc; return a && Object.keys(a).length; });
  if (accRows.length) {
    lines.push('');
    lines.push('ACCEPTED IRIS LANDINGS — deliberate cross-mappings George approved (' + accRows.length + '):');
    for (const r of accRows) {
      const a = st(r.n).acc;
      for (const ent of Object.keys(a)) {
        lines.push('#' + r.n + '  ' + r.concept + ':  on the ' + ent + ' TB this maps to "' + a[ent] + '" - approved');
      }
    }
  }
  const fins = DATA.rows.filter(r => isFinal(r.n));
  if (fins.length) {
    lines.push('');
    lines.push('FINALISED — verified in IRIS and closed (' + fins.length + '):');
    for (const r of fins) {
      const ver = ticks(r.n);
      const badges = r.ents.split('+').map(e => e + (ver[e] ? ':OK' : ':unchecked')).join(' ');
      lines.push('#' + r.n + '  ' + r.concept + '  [' + badges + ']');
    }
  }
  const working = DATA.rows.filter(r => st(r.n).work);
  if (working.length) {
    lines.push('');
    lines.push('CURRENTLY WORKING ON — starred, mid change/test (' + working.length + '):');
    for (const r of working) lines.push('#' + r.n + '  ' + r.concept);
  }
  return lines.join('\\n');
}

// Live TB: the physical universal-TB row list under the CURRENT state.
// Collapse -> one row named typed||default; Keep -> one row per spelling;
// undecided rows follow the suggestion and are marked as such; renames applied.
// Stable line numbers: every concept row reserves one slot per spelling in the
// full 395-line expansion, so a heading keeps the SAME number in every copy,
// regardless of collapse/keep choices or which rows are included. Gaps in a
// paste are expected — they mean a slot's group collapsed or wasn't included.
// Line-level view of the TB under the current state. Each line: heading, stable
// number, applicable entities, owning concept row. "onlyMine" = decided/renamed/
// ticked rows only, excluding finalised (finalised rows are done — out of the way).
function buildTBLines(scopeArg){
  // scopeArg: 'all' (whole TB) | 'mine' (decided/renamed/ticked) | 'work' (starred
  // working list only). Legacy booleans still accepted: true === 'mine'.
  const sc = scopeArg === true ? 'mine' : (scopeArg || 'all');
  const onlyMine = sc === 'mine';
  const lines = [];
  let undecided = 0;
  for (const r of DATA.rows) {
    const s = st(r.n);
    const typed = (s.note || '').trim();
    // Dropped headings leave the TB entirely, in every scope. They therefore
    // never get pasted, so the IRIS checker never expects them back either.
    if (s.del) continue;
    if (sc === 'work' && !s.work) continue;
    if (onlyMine && isFinal(r.n)) continue;
    if (r.dec) {
      const decided = !!s.choice;
      if (!decided) undecided++;
      if (onlyMine && !decided) continue;
      const choice = s.choice || (r.rec === 'Keep' ? 'keep' : 'collapse');
      if (choice === 'collapse') {
        lines.push({ h: typed || r.canon, num: STABLE[r.n], ents: r.ents.split('+'), rowN: r.n });
      } else {
        r.sp.forEach((sp, k) => lines.push({ h: sp.text, num: STABLE[r.n] + SPACING * k, ents: sp.ents, rowN: r.n }));
      }
    } else {
      if (onlyMine && !typed && !s.ok) continue;
      lines.push({ h: typed || r.sp[0].text, num: STABLE[r.n], ents: r.ents.split('+'), rowN: r.n });
    }
  }
  return { lines: lines, undecided: undecided };
}

// IRIS paste format: one heading per line, TAB, value. No header row.
function buildTB(scopeArg){
  const b = buildTBLines(scopeArg);
  const seq = document.getElementById('valmode').value === 'seq';
  const tsv = b.lines.map(l => l.h + '\\t' + (seq ? l.num : 1)).join('\\n');
  return { tsv: tsv, rows: b.lines.length, undecided: b.undecided };
}

// ---- IRIS export checker: trace stable-number values in an IRIS CSV back to headings.
function parseCsvText(text){
  const rows = []; let cur = ['']; let inQ = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inQ) {
      if (ch === '"') { if (text[i+1] === '"') { cur[cur.length-1] += '"'; i++; } else inQ = false; }
      else cur[cur.length-1] += ch;
    } else if (ch === '"') inQ = true;
    else if (ch === ',') cur.push('');
    else if (ch === '\\n' || ch === '\\r') {
      if (cur.length > 1 || cur[0] !== '') rows.push(cur);
      cur = [''];
      if (ch === '\\r' && text[i+1] === '\\n') i++;
    } else cur[cur.length-1] += ch;
  }
  if (cur.length > 1 || cur[0] !== '') rows.push(cur);
  return rows;
}
function cellNumber(t){
  let v = t.trim().replace(/[\\u00a3$\\s,]/g, '');
  let neg = false;
  const m = v.match(/^\\((.*)\\)$/);
  if (m) { neg = true; v = m[1]; }
  if (!/^-?\\d+(\\.\\d+)?$/.test(v)) return null;
  const num = parseFloat(v);
  return neg ? -num : num;
}
const ROWBYN = new Map(DATA.rows.map(r => [r.n, r]));
function normName(s){ return String(s).toLowerCase().replace(/\\s+/g, ' ').trim(); }
function classifyLanding(l, heading, entity){
  const spExp = ROWBYN.get(l.rowN).sp.find(sp => sp.ents.indexOf(entity) >= 0);
  const expName = spExp ? spExp.text : null;
  const accName = (st(l.rowN).acc || {})[entity];
  let status = 'review';
  if (expName && normName(heading || '') === normName(expName)) status = 'ok';
  else if (accName && normName(heading || '') === normName(accName)) status = 'acc';
  return { status: status, exp: expName };
}
function creditVer(l, entity, status){
  if (status === 'ok' || (status === 'acc' && l.ents.indexOf(entity) >= 0)) setTick(l.rowN, entity, true);
}
let lastReport = null;
function runIrisCheck(entity, scope, rows){
  const all = buildTBLines(false).lines;
  const byNum = new Map(all.map(l => [l.num, l]));
  const scoped = (scope === 'all') ? all : buildTBLines(scope).lines;
  const expected = scoped.filter(l => l.ents.indexOf(entity) >= 0);

  // Pass 1: pull (heading, value) pairs out of the export rows.
  const entries = [];
  for (const row of rows) {
    let heading = null; const vals = [];
    for (const cell of row) {
      const t = cell.trim();
      if (!t) continue;
      const num = cellNumber(t);
      if (num !== null) { if (heading !== null) vals.push(num); }
      else if (heading === null) heading = t;
    }
    if (heading && /\\btotals?\\b/i.test(heading)) continue;
    for (const v of vals) {
      const iv = Math.abs(v);
      if (Number.isInteger(iv) && iv > 0) entries.push({ iris: heading || '(unnamed row)', v: iv });
    }
  }

  // Detect an export pasted with "values: all 1" (or any single repeated value):
  // every heading carries the same value, so nothing can be traced.
  const valCounts = {};
  entries.forEach(e => { valCounts[e.v] = (valCounts[e.v] || 0) + 1; });
  const maxSame = entries.length ? Math.max.apply(null, Object.values(valCounts)) : 0;
  const allSameWarn = entries.length >= 5 && maxSame >= entries.length * 0.8;

  const ename = { ST: 'Sole Trader', PT: 'Partnership', LLP: 'LLP', LTD: 'Limited Company' }[entity];
  const rep = [];
  rep.push('IRIS EXPORT CHECK - ' + ename + ' TB - ' + new Date().toLocaleString());
  rep.push('Compared against: ' + (scope === 'mine' ? 'my changes only' : scope === 'work' ? 'my working list' : 'full TB'));
  rep.push('');
  if (allSameWarn) { // stop here: the 1s would be read as heading number 1, and tick it
    rep.push('WARNING: export used all-1 values; re-paste with stable row numbers to trace headings.');
    lastReport = rep.join('\\n');
    document.getElementById('checkres').innerHTML = '<h3 class="badh">Can\\'t trace this export</h3><p class="hint">' +
      'This export looks like it was pasted with <b>values: all 1</b> — every heading carries the same value, ' +
      'so headings can\\'t be traced. Set the value dropdown to <b>values: stable row numbers</b>, re-paste into IRIS, ' +
      're-export, and load it again.</p>';
    return;
  }

  // Pass 2: exact single-heading matches.
  const seen = new Set();
  const matched = [], leftover = [];
  for (const e of entries) {
    if (byNum.has(e.v) && !seen.has(e.v)) {
      seen.add(e.v);
      const l = byNum.get(e.v);
      const c = classifyLanding(l, e.iris, entity);
      matched.push({ num: e.v, ours: l.h, iris: e.iris, exp: c.exp, status: c.status, rowN: l.rowN });
      creditVer(l, entity, c.status);
    } else if (byNum.has(e.v)) { /* duplicate value - ignore */ }
    else leftover.push(e);
  }

  // Pass 3: resolve leftover values as sums of k merged headings, where
  // k = value % SPACING (IRIS combines entries that land on the same nominal).
  let missingSet = new Set(expected.filter(l => !seen.has(l.num)).map(l => l.num));
  // What was actually pasted (all entities): a combo can absorb a heading that
  // belongs to another entity (e.g. Distribution costs pasted into a Sole
  // Trader TB), so the candidate pool is everything pasted-but-not-yet-seen,
  // not just the entity-expected set.
  const pastedNotSeen = new Set(scoped.map(l => l.num).filter(n => !seen.has(n)));

  // Find size-k subsets of `pool` summing to `target`. Returns up to a few hits;
  // a node cap keeps a large pool from blowing up (declared ambiguous instead).
  function findSubsets(target, k, pool){
    const arr = pool.slice().sort((a, b) => a - b);
    const hits = []; let nodes = 0;
    (function rec(start, need, rem, acc){
      if (hits.length > 3 || nodes++ > 20000) return;
      if (need === 0) { if (rem === 0) hits.push(acc.slice()); return; }
      for (let i = start; i <= arr.length - need; i++) {
        if (arr[i] > rem) break;                        // sorted: nothing smaller ahead
        acc.push(arr[i]); rec(i + 1, need - 1, rem - arr[i], acc); acc.pop();
        if (hits.length > 3) return;
      }
    })(0, k, target, []);
    return hits;
  }

  const combos = [], unresolved = [];
  for (const e of leftover) {
    // value % SPACING is exactly how many headings IRIS merged (k >= 2 here,
    // since single headings were consumed in pass 2). k === 0 would mean SPACING
    // headings merged — impossible in practice — so treat it as unknown.
    const k = e.v % SPACING;
    if (k < 2 || k > 200) { unresolved.push({ v: e.v, iris: e.iris, k: k, cands: 0 }); continue; }
    // Prefer combinations built only from headings we expected but are missing;
    // fall back to anything pasted-but-unseen (with at least one missing member
    // so the combo explains a real gap).
    let cands = findSubsets(e.v, k, Array.from(missingSet));
    if (!cands.length) {
      cands = findSubsets(e.v, k, Array.from(pastedNotSeen))
        .filter(set => set.some(n => missingSet.has(n)));
    }
    if (cands.length === 1) {
      const detail = cands[0].map(n => {
        const l = byNum.get(n);
        const c = classifyLanding(l, e.iris, entity);
        creditVer(l, entity, c.status);
        seen.add(n); missingSet.delete(n); pastedNotSeen.delete(n); // one heading lands on one nominal
        return { num: n, ours: l.h, status: c.status, rowN: l.rowN };
      });
      combos.push({ v: e.v, iris: e.iris, parts: detail });
    } else {
      unresolved.push({ v: e.v, iris: e.iris, k: k, cands: cands.length });
    }
  }
  const missing = expected.filter(l => !seen.has(l.num)).sort((a, b) => a.num - b.num);
  matched.sort((a, b) => a.num - b.num);
  render();

  const good = matched.filter(m => m.status === 'ok');
  const accepted = matched.filter(m => m.status === 'acc');
  const review = matched.filter(m => m.status === 'review');
  const stTag = { ok: 'correct', acc: 'accepted', review: 'REVIEW' };

  let h = '';
  h += '<h3 class="okh">Correctly mapped (' + good.length + ') — landed on the expected ' + ename + ' nominal</h3>';
  rep.push('CORRECTLY MAPPED (' + good.length + '):');
  if (good.length) {
    h += '<table><tr><th>&#8470;</th><th>Your heading</th><th>IRIS nominal it landed on</th></tr>' +
      good.map(m => '<tr><td class="cnum">' + m.num + '</td><td>' + esc(m.ours) + '</td><td>' + esc(m.iris) + '</td></tr>').join('') + '</table>';
    good.forEach(m => rep.push('  #' + m.num + '  ' + m.ours + '  ->  ' + m.iris));
  }
  if (combos.length) {
    h += '<h3 class="okh">Combined on one nominal (' + combos.length + ') — IRIS summed these headings</h3>' +
      '<table><tr><th>Value</th><th>IRIS nominal</th><th>Headings combined</th></tr>' +
      combos.map(c => '<tr><td class="cnum">' + c.v + '</td><td>' + esc(c.iris) + '</td><td>' +
        c.parts.map(p => '&#8470;' + p.num + ' ' + esc(p.ours) + ' <span class="src">(' + stTag[p.status] + ')</span>' +
          (p.status === 'review' ? ' <button class="act accbtn" data-n="' + p.rowN + '" data-e="' + entity +
            '" data-h="' + esc(c.iris) + '" data-on="0">Accept this combination</button>' :
           p.status === 'acc' ? ' <button class="act accbtn" data-n="' + p.rowN + '" data-e="' + entity +
            '" data-h="' + esc(c.iris) + '" data-on="1">Un-accept</button>' : '')
        ).join('<br>') +
        '</td></tr>').join('') + '</table>';
    rep.push('');
    rep.push('COMBINED ON ONE NOMINAL (' + combos.length + '):');
    combos.forEach(c => {
      rep.push('  value ' + c.v + ' on "' + c.iris + '" = ' + c.parts.map(p => '#' + p.num + ' ' + p.ours + ' (' + stTag[p.status] + ')').join(' + '));
    });
  }
  if (accepted.length) {
    h += '<h3 class="okh">Accepted landings (' + accepted.length + ') — cross-mappings you have approved</h3>' +
      '<table><tr><th>&#8470;</th><th>Your heading</th><th>Landed on</th><th></th></tr>' +
      accepted.map(m => '<tr><td class="cnum">' + m.num + '</td><td>' + esc(m.ours) + '</td><td>' + esc(m.iris) +
        '</td><td><button class="act accbtn" data-n="' + m.rowN + '" data-e="' + entity + '" data-h="' + esc(m.iris) +
        '" data-on="1">Un-accept</button></td></tr>').join('') + '</table>';
    rep.push('');
    rep.push('ACCEPTED LANDINGS (' + accepted.length + '):');
    accepted.forEach(m => rep.push('  #' + m.num + '  ' + m.ours + '  ->  ' + m.iris + '  (approved)'));
  }
  if (review.length) {
    h += '<h3 class="badh">Landed unexpectedly (' + review.length + ') — review these</h3>' +
      '<table><tr><th>&#8470;</th><th>Your heading</th><th>Landed on</th><th>Expected</th><th></th></tr>' +
      review.map(m => '<tr><td class="cnum">' + m.num + '</td><td>' + esc(m.ours) + '</td><td>' + esc(m.iris) + '</td><td>' +
        (m.exp ? esc(m.exp) : '(not a ' + ename + ' heading — should not have carried a value in this TB)') +
        '</td><td><button class="act accbtn" data-n="' + m.rowN + '" data-e="' + entity + '" data-h="' + esc(m.iris) +
        '" data-on="0">Accept this landing</button></td></tr>').join('') + '</table>';
    rep.push('');
    rep.push('LANDED UNEXPECTEDLY - REVIEW (' + review.length + '):');
    review.forEach(m => rep.push('  #' + m.num + '  ' + m.ours + '  landed on "' + m.iris + '"  expected "' + (m.exp || 'not a ' + ename + ' heading') + '"'));
  }
  if (unresolved.length) {
    h += '<h3 class="badh">Combined totals that could not be resolved (' + unresolved.length + ')</h3>' +
      '<table><tr><th>Value</th><th>IRIS nominal</th><th>Merged</th><th>Why</th></tr>' +
      unresolved.map(u => '<tr><td class="cnum">' + u.v + '</td><td>' + esc(u.iris) + '</td><td class="cnum">' +
        (u.k >= 2 ? u.k + ' headings' : '?') + '</td><td>' +
        (u.cands > 1 ? u.cands + '+ possible combinations — ambiguous; check which of your pasted headings are unaccounted for' :
         u.k < 2 ? 'value does not look like a valid heading or combination' :
         'no combination of ' + u.k + ' missing headings sums to this') +
        '</td></tr>').join('') + '</table>';
    rep.push('');
    rep.push('UNRESOLVED COMBINED TOTALS (' + unresolved.length + '):');
    unresolved.forEach(u => rep.push('  value ' + u.v + ' on "' + u.iris + '"' +
      (u.k >= 2 ? ' (' + u.k + ' headings merged; ' + (u.cands > 1 ? u.cands + '+ possible combinations' : 'no matching combination') + ')' : '')));
  }
  h += '<h3 class="badh">Not found (' + missing.length + ') — pasted but missing from this export (IRIS dropped or mis-mapped them)</h3>';
  rep.push('');
  rep.push('NOT FOUND (' + missing.length + '):');
  if (missing.length) {
    h += '<table><tr><th>&#8470;</th><th>Heading</th></tr>' +
      missing.map(m => '<tr><td class="cnum">' + m.num + '</td><td>' + esc(m.h) + '</td></tr>').join('') + '</table>';
    missing.forEach(m => rep.push('  #' + m.num + '  ' + m.h));
  }
  h += '<p class="hint">Green ' + ename + ' verification badges have been updated on every correctly mapped or accepted heading, ' +
    'including inside combined nominals. Paste values as positive (debits) so combined entries sum rather than net off.</p>';
  lastReport = rep.join('\\n');
  document.getElementById('checkres').innerHTML = h;
}
const checkdlg = document.getElementById('checkdlg');
let lastCheck = null;
document.getElementById('checkBtn').addEventListener('click', () => {
  document.getElementById('checkres').innerHTML = '';
  document.getElementById('ckfile').value = '';
  lastCheck = null;
  showDetect('', true);
  checkdlg.showModal();
});
document.getElementById('ckClose').addEventListener('click', () => checkdlg.close());

// --- .xlsx reader (no external library): a .xlsx is a ZIP of XML. Read the ZIP
// central directory, inflate the needed parts with the browser's native
// DecompressionStream, and pull the cell grid out of the worksheet XML.
function colIndex(ref){ // "AB12" -> 27 (0-based column)
  let n = 0; for (const ch of ref) { if (ch >= 'A' && ch <= 'Z') n = n * 26 + (ch.charCodeAt(0) - 64); else break; }
  return n - 1;
}
async function inflateRaw(bytes){
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}
async function readZip(buf){
  const dv = new DataView(buf), u8 = new Uint8Array(buf);
  // locate End Of Central Directory (signature 0x06054b50), scanning from the end
  let eocd = -1;
  for (let i = u8.length - 22; i >= 0 && i >= u8.length - 22 - 65536; i--) {
    if (dv.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error('not a zip');
  let off = dv.getUint32(eocd + 16, true);
  const count = dv.getUint16(eocd + 10, true);
  const entries = {};
  for (let i = 0; i < count; i++) {
    if (dv.getUint32(off, true) !== 0x02014b50) break;
    const method = dv.getUint16(off + 10, true);
    const compSize = dv.getUint32(off + 20, true);
    const nameLen = dv.getUint16(off + 28, true);
    const extraLen = dv.getUint16(off + 30, true);
    const commentLen = dv.getUint16(off + 32, true);
    const localOff = dv.getUint32(off + 42, true);
    const name = new TextDecoder().decode(u8.subarray(off + 46, off + 46 + nameLen));
    // read the local header to find where the data actually starts
    const lNameLen = dv.getUint16(localOff + 26, true);
    const lExtraLen = dv.getUint16(localOff + 28, true);
    const dataStart = localOff + 30 + lNameLen + lExtraLen;
    entries[name] = { method: method, bytes: u8.subarray(dataStart, dataStart + compSize) };
    off += 46 + nameLen + extraLen + commentLen;
  }
  return entries;
}
async function entryText(entries, name){
  const e = entries[name];
  if (!e) return null;
  const raw = e.method === 0 ? e.bytes : await inflateRaw(e.bytes);
  return new TextDecoder().decode(raw);
}
async function parseXlsxRows(buf){
  if (typeof DecompressionStream === 'undefined')
    throw new Error('This browser cannot read .xlsx here — please use the CSV export from IRIS instead.');
  const entries = await readZip(buf);
  const parser = new DOMParser();
  const shared = [];
  const ssText = await entryText(entries, 'xl/sharedStrings.xml');
  if (ssText) {
    const doc = parser.parseFromString(ssText, 'application/xml');
    for (const si of doc.getElementsByTagName('si')) {
      let s = ''; for (const t of si.getElementsByTagName('t')) s += t.textContent;
      shared.push(s);
    }
  }
  // first worksheet
  const wsName = Object.keys(entries).find(n => /^xl\/worksheets\/sheet\d+\.xml$/.test(n));
  const wsText = await entryText(entries, wsName);
  const doc = parser.parseFromString(wsText, 'application/xml');
  const rows = [];
  for (const row of doc.getElementsByTagName('row')) {
    const cells = [];
    for (const c of row.getElementsByTagName('c')) {
      const ref = c.getAttribute('r') || '';
      const ci = colIndex(ref); if (ci < 0) continue;
      const t = c.getAttribute('t');
      let val = '';
      if (t === 'inlineStr') { const is = c.getElementsByTagName('t')[0]; val = is ? is.textContent : ''; }
      else { const v = c.getElementsByTagName('v')[0]; const raw = v ? v.textContent : '';
             val = (t === 's') ? (shared[+raw] || '') : raw; }
      cells[ci] = val;
    }
    for (let i = 0; i < cells.length; i++) if (cells[i] === undefined) cells[i] = '';
    rows.push(cells);
  }
  return rows;
}
// Work out which entity's TB an export is, from the file name IRIS produces:
// "Test Company / LLP / Individual / Partnership Trial Balance", optionally with a
// "(1)" version suffix, and with spaces or underscores as separators.
// IRIS calls a sole trader an "Individual".
const ENTITY_FROM_NAME = [
  { re: /(^|[^a-z])llp([^a-z]|$)/, ent: 'LLP' },
  { re: /partnership/, ent: 'PT' },
  { re: /individual|sole ?trader/, ent: 'ST' },
  { re: /company|limited|\\bltd\\b/, ent: 'LTD' }
];
function detectEntityFromName(name){
  const n = String(name || '')
    .replace(/\.[a-z0-9]+$/i, '')      // drop extension
    .replace(/\((\d+)\)\s*$/, '')      // drop "(1)" version suffix
    .replace(/[_\-.]+/g, ' ')          // underscores/dashes -> spaces
    .replace(/\s+/g, ' ')
    .trim().toLowerCase();
  for (const c of ENTITY_FROM_NAME) if (c.re.test(n)) return c.ent;
  return null;
}
const ENTITY_LABEL = { ST: 'Sole Trader', PT: 'Partnership', LLP: 'LLP', LTD: 'Limited Company' };
function showDetect(msg, ok){
  const el = document.getElementById('ckdetect');
  el.hidden = !msg;
  el.innerHTML = msg || '';
  el.classList.toggle('warnish', ok === false);
}
document.getElementById('ckfile').addEventListener('change', async e => {
  const f = e.target.files && e.target.files[0];
  if (!f) return;
  const res = document.getElementById('checkres');
  lastCheck = null; // changing the entity now waits for this file, rather than checking the last one again
  const entSel = document.getElementById('ckentity');
  // Auto-select the entity from the file name; the user can still override below.
  const detected = detectEntityFromName(f.name);
  if (detected) {
    entSel.value = detected;
    showDetect('Detected <b>' + ENTITY_LABEL[detected] + '</b> from the file name &ldquo;' + esc(f.name) +
      '&rdquo;. Change the dropdown above if that is wrong &mdash; the check re-runs.', true);
  } else {
    showDetect('Could not tell the entity from the file name &ldquo;' + esc(f.name) +
      '&rdquo; &mdash; using <b>' + ENTITY_LABEL[entSel.value] + '</b>. Set it above if that is wrong.', false);
  }
  const isXlsx = /\.xlsx$/i.test(f.name) || f.type.indexOf('spreadsheet') >= 0;
  try {
    let rows;
    if (isXlsx) { rows = await parseXlsxRows(await f.arrayBuffer()); }
    else {
      const text = await f.text();
      // A .xlsx picked despite a .csv name still starts with the ZIP marker "PK".
      if (text.charCodeAt(0) === 0x50 && text.charCodeAt(1) === 0x4b)
        rows = await parseXlsxRows(await f.arrayBuffer());
      else rows = parseCsvText(text);
    }
    // Read only now, as either may have been changed while the file was being read.
    lastCheck = { entity: entSel.value, scope: document.getElementById('ckscope').value, rows: rows };
    runIrisCheck(lastCheck.entity, lastCheck.scope, rows);
  } catch (err) {
    res.innerHTML = '<p class="hint">Could not read that file: ' + esc(String(err && err.message || err)) +
      '<br>Use IRIS\\'s CSV export, or an .xlsx opened in a recent Chrome/Edge.</p>';
  }
});
// Overriding the entity (or the compare scope) re-runs the check on the loaded file.
['ckentity', 'ckscope'].forEach(id => document.getElementById(id).addEventListener('change', () => {
  const entity = document.getElementById('ckentity').value;
  if (id === 'ckentity' && document.getElementById('ckfile').files.length)
    showDetect('Checking as <b>' + ENTITY_LABEL[entity] + '</b> (set by you).', true);
  if (!lastCheck) return;
  lastCheck.entity = entity;
  lastCheck.scope = document.getElementById('ckscope').value;
  runIrisCheck(lastCheck.entity, lastCheck.scope, lastCheck.rows);
}));
document.getElementById('ckCopyRep').addEventListener('click', () => {
  if (!lastReport) { showToast('Run a check first'); return; }
  copyText(lastReport, 'Report copied', 'Copy this check report');
});
wireDownload(document.getElementById('ckDlRep'), () => 'iris-check-report.md',
             () => lastReport || 'No check has been run yet.');
document.getElementById('checkres').addEventListener('click', e => {
  const ab = e.target.closest('button.accbtn');
  if (!ab) return;
  const n = +ab.dataset.n, ent = ab.dataset.e;
  const acc = Object.assign({}, st(n).acc);
  if (ab.dataset.on === '1') delete acc[ent]; else acc[ent] = ab.dataset.h;
  setSt(n, { acc: acc });
  if (ab.dataset.on === '1') setTick(n, ent, false); // checking again ticks it if IRIS got it right anyway
  if (lastCheck) runIrisCheck(lastCheck.entity, lastCheck.scope, lastCheck.rows);
});

async function copyText(t, doneMsg, dlgTitle){
  try { await navigator.clipboard.writeText(t); showToast(doneMsg); }
  catch (e) {
    document.querySelector('#exportdlg h2').textContent = dlgTitle;
    document.getElementById('exporttxt').value = t;
    dlg.showModal();
    document.getElementById('exporttxt').select();
  }
}
document.getElementById('copyBtn').addEventListener('click', () =>
  copyText(exportText(), 'Copied — paste it into the Claude chat', 'Copy this and paste it to Claude'));
document.getElementById('tbCopyBtn').addEventListener('click', () => {
  const tb2 = buildTB(false);
  copyText(tb2.tsv,
    'Copied ' + tb2.rows + ' TB rows for IRIS' + (tb2.undecided ? ' (' + tb2.undecided + ' groups still on suggestions)' : ''),
    'Copy this and paste it into IRIS');
});
document.getElementById('tbCopyMineBtn').addEventListener('click', () => {
  const tb2 = buildTB(true);
  if (!tb2.rows) { showToast('No decisions or renames yet — nothing to copy'); return; }
  copyText(tb2.tsv,
    'Copied ' + tb2.rows + ' row' + (tb2.rows > 1 ? 's' : '') + ' from your changes so far, ready for IRIS',
    'Copy this and paste it into IRIS');
});
document.getElementById('tbCopyWorkBtn').addEventListener('click', () => {
  const tb2 = buildTB('work');
  if (!tb2.rows) { showToast('Nothing starred yet — star the rows you are working on first'); return; }
  copyText(tb2.tsv,
    'Copied your working list (' + tb2.rows + ' row' + (tb2.rows > 1 ? 's' : '') + ') ready for IRIS',
    'Copy this and paste it into IRIS');
});
document.getElementById('clearWorkBtn').addEventListener('click', () => {
  const starred = DATA.rows.filter(r => st(r.n).work);
  if (!starred.length) { showToast('Working list is already empty'); return; }
  if (!confirm('Remove all ' + starred.length + ' row(s) from your working list? Decisions, renames and verification are kept.')) return;
  starred.forEach(r => setSt(r.n, { work: false }));
  render();
  showToast('Working list cleared');
});
document.getElementById('dlgCopy').addEventListener('click', async () => {
  const ta = document.getElementById('exporttxt');
  ta.select();
  try { await navigator.clipboard.writeText(ta.value); showToast('Copied'); } catch (e) { document.execCommand('copy'); }
});
document.getElementById('dlgClose').addEventListener('click', () => dlg.close());

function wireDownload(btn, filenameFn, dataFn){
  if (!(window.claude && window.claude.downloads)) return;
  btn.hidden = false;
  btn.addEventListener('click', async () => {
    try {
      await window.claude.downloads.save({ filename: filenameFn(), data: dataFn() });
      showToast('Saved');
    } catch (err) {
      if (err && (err.code === 'unavailable' || err.code === 'not_granted' ||
                  err.code === 'capability_disabled' || err.code === 'capability_removed')) btn.hidden = true;
      else if (err && err.code === 'rate_limited') showToast('A save prompt is already open - try again in a moment');
      else if (err && err.code !== 'declined') showToast('Could not save the file - use Copy instead');
    }
  });
}
wireDownload(document.getElementById('dlBtn'), () => 'universal-tb-decisions.md', exportText);
wireDownload(document.getElementById('tbDlBtn'), () => 'universal-tb-live.txt', () => buildTB().tsv);

// ---- GitHub sync: commit/restore progress via the contents API. Works from the
// repo/local copy of this page; the claude.ai artifact copy is network-sandboxed.
const GH_OWNER = 'GeorgeFarrellx', GH_REPO = 'Universal-TB';
const GH_PATH = 'Iris TBs/universal-tb-progress.json';
const ghToken = document.getElementById('ghtoken');
const ghBranch = document.getElementById('ghbranch');
const ghStatus = document.getElementById('ghstatus');
ghToken.value = localStorage.getItem('utb-gh-token') || '';
ghBranch.value = localStorage.getItem('utb-gh-branch') || 'main';
ghToken.addEventListener('input', () => localStorage.setItem('utb-gh-token', ghToken.value));
ghBranch.addEventListener('input', () => localStorage.setItem('utb-gh-branch', ghBranch.value));
function ghSay(msg){ ghStatus.textContent = msg; }
function ghUrl(){
  return 'https://api.github.com/repos/' + GH_OWNER + '/' + GH_REPO + '/contents/' +
    GH_PATH.split('/').map(encodeURIComponent).join('/');
}
function ghHeaders(){
  return { 'Authorization': 'Bearer ' + ghToken.value.trim(),
           'Accept': 'application/vnd.github+json',
           'X-GitHub-Api-Version': '2022-11-28' };
}
function ghGuard(){
  if (window.claude) { ghSay('This claude.ai copy is sandboxed and cannot reach GitHub — download index.html from the repo and use that copy for sync.'); return false; }
  if (!ghToken.value.trim()) { ghSay('Paste a GitHub token first (fine-grained, this repo only, Contents: read and write).'); return false; }
  if (!ghBranch.value.trim()) { ghSay('Enter a branch name (e.g. main).'); return false; }
  return true;
}
function b64encodeUtf8(s){ return btoa(unescape(encodeURIComponent(s))); }
function b64decodeUtf8(s){ return decodeURIComponent(escape(atob(s.replace(/\\s/g, '')))); }
async function ghSave(){
  if (!ghGuard()) return;
  ghSay('Saving…');
  try {
    const branch = ghBranch.value.trim();
    let sha = null;
    const probe = await fetch(ghUrl() + '?ref=' + encodeURIComponent(branch), { headers: ghHeaders() });
    if (probe.status === 200) sha = (await probe.json()).sha;
    else if (probe.status === 401) { ghSay('GitHub rejected the token (401). Check it has Contents read/write on this repo.'); return; }
    else if (probe.status !== 404) { ghSay('GitHub error ' + probe.status + ' while checking the existing file.'); return; }
    const payload = {
      version: 1,
      savedAt: new Date().toISOString(),
      decidedGroups: decidedCount(), totalGroups: decRows.length,
      state: state,
      decisionsText: exportText()
    };
    const body = { message: 'Save universal TB review progress (' + payload.decidedGroups + '/' + payload.totalGroups + ' groups decided)',
                   content: b64encodeUtf8(JSON.stringify(payload, null, 2)), branch: branch };
    if (sha) body.sha = sha;
    const put = await fetch(ghUrl(), { method: 'PUT', headers: ghHeaders(), body: JSON.stringify(body) });
    if (put.ok) { ghSay('Saved to ' + GH_PATH + ' on ' + branch + ' at ' + new Date().toLocaleTimeString() + '.'); showToast('Progress saved to GitHub'); }
    else if (put.status === 404) ghSay('Branch "' + branch + '" not found, or the token cannot write to this repo.');
    else if (put.status === 409) ghSay('Conflict — the file changed on GitHub since checking. Press Save again.');
    else ghSay('GitHub error ' + put.status + ' while saving.');
  } catch (e) { ghSay('Could not reach GitHub — check your internet connection. (' + e + ')'); }
}
async function ghLoad(){
  if (!ghGuard()) return;
  if (!confirm('Load progress from GitHub? This REPLACES the decisions, renames and ticks currently in this browser.')) return;
  ghSay('Loading…');
  try {
    const res = await fetch(ghUrl() + '?ref=' + encodeURIComponent(ghBranch.value.trim()), { headers: ghHeaders() });
    if (res.status === 404) { ghSay('No saved progress found on that branch yet.'); return; }
    if (res.status === 401) { ghSay('GitHub rejected the token (401).'); return; }
    if (!res.ok) { ghSay('GitHub error ' + res.status + ' while loading.'); return; }
    const payload = JSON.parse(b64decodeUtf8((await res.json()).content));
    if (!payload || typeof payload.state !== 'object') { ghSay('The progress file on GitHub has an unexpected format.'); return; }
    state = payload.state || {}; dateOldMarks(); saveState(); render();
    ghSay('Loaded progress saved ' + (payload.savedAt ? new Date(payload.savedAt).toLocaleString() : '(unknown time)') + '.');
    showToast('Progress loaded from GitHub');
  } catch (e) { ghSay('Could not reach GitHub — check your internet connection. (' + e + ')'); }
}
document.getElementById('ghSaveBtn').addEventListener('click', ghSave);
document.getElementById('ghLoadBtn').addEventListener('click', ghLoad);
if (window.claude) ghSay('Note: this claude.ai copy cannot reach GitHub. Use the copy of this page saved in the repo (index.html) for sync; everything else works here.');

document.getElementById('fillBtn').addEventListener('click', () => {
  let filled = 0;
  for (const r of decRows) {
    const s = st(r.n);
    if (!s.del && !s.choice && !(s.note && s.note.trim())) {
      setSt(r.n, { choice: r.rec === 'Keep' ? 'keep' : 'collapse' });
      filled++;
    }
  }
  render();
  showToast(filled ? 'Filled ' + filled + ' undecided row' + (filled>1?'s':'') + ' with the suggestions' : 'Nothing left undecided');
});
document.getElementById('clearBtn').addEventListener('click', () => {
  if (!confirm('Clear ALL your decisions, renames, ticks, verification marks and finalised flags on this page? Your working list stays.')) return;
  const kept = {};
  for (const n in state) if (state[n].work) kept[n] = { work: true };
  state = kept; saveState(); render();
});

dateOldMarks();
render();
</script>
"""

# Stable-number spacing. Guarantee: no combination of >=2 entries can ever total
# a single heading's number. Proof: every heading number is 1 + SPACING*j, so a
# single is 1 (mod SPACING) and a sum of k headings is k (mod SPACING); if the
# total number of slots is < SPACING then every real combination has
# 2 <= k <= slots < SPACING, so its residue is 2..slots and never 1 — it can
# never equal a single heading. The two checks below enforce exactly that. They
# are not asserts, because `python -O` leaves those out.
SPACING = 1000

# Mirror the page's numbering and total slot count.
slot_count = sum(len(r["sp"]) if r["dec"] else 1 for r in rows)
stable_numbers = []
_c = 1
for r in rows:
    n_slots = len(r["sp"]) if r["dec"] else 1
    for k in range(n_slots):
        stable_numbers.append(_c + SPACING * k)
    _c += SPACING * n_slots

if any(v % SPACING != 1 for v in stable_numbers):
    raise RuntimeError("invariant broken: some stable number is not 1 (mod SPACING)")
if slot_count >= SPACING:
    raise RuntimeError(
        f"invariant broken: {slot_count} slots >= SPACING {SPACING}; a merge of "
        f"{SPACING}+ headings could alias a single. Increase SPACING.")

page = (page.replace("__DATA__", data)
            .replace("__SPACING__", str(SPACING))
            .replace("__NCORE__", str(n_core)).replace("__NSPEC__", str(n_spec))
            .replace("__NNEAR__", str(n_near)).replace("__NDEC__", str(n_dec))
            .replace("__NCOLLAPSE__", str(n_collapse)).replace("__NKEEP__", str(n_keep))
            .replace("__EXTRA__", str(extra)))
# newline="\n" keeps the generated page LF-only on Windows too, so the
# byte-for-byte cmp against the committed index.html stays meaningful.
OUT.write_text(page, encoding="utf-8", newline="\n")
print("wrote", OUT, len(page), "bytes;", len(rows), "rows;", n_dec, "decision rows")
print(f"numbering invariant OK: {slot_count} slots < SPACING {SPACING}; "
      f"max single number {max(stable_numbers)}; "
      f"no >=2 combination can equal a heading number")
