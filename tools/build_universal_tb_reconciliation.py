"""Build the Universal Trial Balance reconciliation table (EOW-001 Stage 1, sub-step 1).

Reads the four entity-type IRIS heading lists from ``Iris TBs/Iris Example TBs.csv``
(columns are NOT row-aligned by concept; each column is that entity's own IRIS list
in IRIS's own order) and writes ``Iris TBs/Universal TB Reconciliation.csv``:
one row per universal-TB concept, with the exact IRIS heading string per entity
and a classification:

- ``Common core``      — one spelling shared by 3-4 entities -> one shared row.
- ``Entity-specific``  — concept exists for only 1-2 entities -> dropdown-gated row.
- ``Near-duplicate``   — same concept, different spellings across entities ->
                         George decides: collapse to one canonical spelling or keep
                         entity-specific spellings (``Decision Needed = YES``).

The script audits itself: every heading in every source column must be consumed by
exactly one reconciliation row, with the string preserved character-for-character.
It exits non-zero if the audit fails, so re-running it after edits is the check.
"""

import csv
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE = REPO_ROOT / "Iris TBs" / "Iris Example TBs.csv"
OUTPUT = REPO_ROOT / "Iris TBs" / "Universal TB Reconciliation.csv"

ENTITIES = ("Sole Trader", "Partnership", "LLP", "Limited Company")
ABBR = {"Sole Trader": "ST", "Partnership": "PT", "LLP": "LLP", "Limited Company": "LTD"}

# Recommendation shorthand used below.
COLLAPSE = (
    "Collapse candidate - spellings differ only by IRIS section prefix; the "
    "distinctive tail text is identical, so fuzzy matching on one canonical "
    "spelling should be reliable"
)
KEEP = "Keep entity-specific spellings - wording/granularity differs beyond a section prefix"
SHARED = "Shared row - identical IRIS string for every listed entity"
GATED = "Dropdown-gated row - only populated when the matching entity type is selected"


def row(section, concept, st, pt, llp, ltd, cls, rec, decision, notes=""):
    return {
        "Section": section,
        "Concept": concept,
        "Sole Trader": st,
        "Partnership": pt,
        "LLP": llp,
        "Limited Company": ltd,
        "Classification": cls,
        "Recommendation": rec,
        "Decision Needed": decision,
        "Notes": notes,
    }


def build_rows():
    R = []

    # ------------------------------------------------------------------ Income
    S = "Income"
    for leaf in ("Sales", "Fees", "Reimbursed expenses"):
        st = "Sales" if leaf == "Sales" else f"Sales - {leaf}"
        lt = f"Turnover - {leaf}"
        R.append(row(S, f"Turnover - {leaf}", st, st, lt, lt, "Near-duplicate", COLLAPSE, "YES",
                     "2 spellings: ST/PT 'Sales...', LLP/LTD 'Turnover - ...'."))

    # ----------------------------------------------------------- Cost of sales
    S = "Cost of sales"
    R.append(row(S, "Purchases", *["Cost of sales - Purchases"] * 4, "Common core", SHARED, "NO"))
    R.append(row(S, "Stock movement (in cost of sales)",
                 "Cost of sales - Decrease/(increase) in stocks",
                 "Cost of sales - Decrease/(increase) in stocks",
                 "Cost of sales - Decrease/(increase) in stocks",
                 "Cost of sales - Increase/decrease in stocks",
                 "Near-duplicate", KEEP, "YES",
                 "WARNING: the two spellings state opposite sign conventions "
                 "('Decrease/(increase)' vs 'Increase/decrease'). Verify the sign IRIS "
                 "expects per entity before collapsing; safest to keep both spellings."))
    R.append(row(S, "Subcontractor costs",
                 "Construction industry - Subcontractor costs",
                 "Construction industry - Subcontractor costs",
                 "Construction industry - Subcontractor costs",
                 "Cost of sales - Subcontractor costs",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT/LLP 'Construction industry - ...', LTD 'Cost of sales - ...'."))
    for leaf in ("Direct labour", "Carriage", "Discounts allowed", "Commissions payable",
                 "Hire of plant & machinery"):
        R.append(row(S, leaf,
                     f"Cost of sales - {leaf}", f"Other direct costs - {leaf}",
                     f"Other direct costs - {leaf}", f"Cost of sales - {leaf}",
                     "Near-duplicate", COLLAPSE, "YES",
                     "2 spellings: ST/LTD 'Cost of sales - ...', PT/LLP 'Other direct costs - ...'."))
    R.append(row(S, "Other direct costs",
                 "Cost of sales - Other direct costs", "Other direct costs",
                 "Other direct costs", "Cost of sales - Other direct costs",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/LTD 'Cost of sales - Other direct costs', PT/LLP bare "
                 "'Other direct costs'."))

    # ------------------------------------------------------ Distribution costs
    R.append(row("Distribution costs", "Distribution costs", "", "",
                 "Distribution costs", "Distribution costs",
                 "Entity-specific", GATED, "NO", "LLP/LTD only; no ST/PT equivalent."))

    # ------------------------------------------------------------ Other income
    S = "Other income"
    R.append(row(S, "Interest receivable",
                 "Other business income - Interest receivable",
                 "Other income/profits - Interest receivable",
                 "Interest receivable", "Interest receivable",
                 "Near-duplicate", COLLAPSE, "YES",
                 "3 spellings; LLP/LTD already share the bare 'Interest receivable'."))
    R.append(row(S, "Rental income",
                 "Other business income - Rental income",
                 "Other income/profits - Rental income",
                 "Other income/profits - Rental income", "",
                 "Near-duplicate", KEEP, "YES",
                 "2 spellings, ST vs PT/LLP. No LTD rental-income heading - a Ltd "
                 "client's rent would go to 'Other operating income' or investment income."))
    R.append(row(S, "Discounts received",
                 "Other business income - Discounts received",
                 "Other income/profits - Discounts received",
                 "Other income/profits - Discounts received", "",
                 "Near-duplicate", KEEP, "YES",
                 "2 spellings, ST vs PT/LLP. No LTD discounts-received heading."))
    R.append(row(S, "Other income",
                 "Other business income - Other income",
                 "Other income/profits - Other income",
                 "Other income/profits - Other income",
                 "Other operating income",
                 "Near-duplicate", KEEP, "YES",
                 "3 spellings. LTD's 'Other operating income' is a broader statutory "
                 "concept than ST/PT/LLP 'Other income'; grouped here as the nearest "
                 "equivalent - confirm before collapsing."))
    R.append(row(S, "Government grants", "", "", "",
                 "Other operating income - Government grants",
                 "Entity-specific", GATED, "NO", "LTD only."))
    R.append(row(S, "Income from investments", "", "",
                 "Investment income - Income from investments",
                 "Investment income - Income from investments",
                 "Entity-specific", GATED, "NO", "LLP/LTD only."))
    R.append(row(S, "Fair value adjustments on investment property", "", "", "",
                 "Investment income - Fair value adjustments on investment property",
                 "Entity-specific", GATED, "NO", "LTD only."))

    # ---------------------------------------------------------- Employee costs
    S = "Employee costs"
    for leaf in ("Wages and salaries", "Pensions", "Bonuses", "Employer's NI",
                 "Temporary staff and recruitment", "Staff training and welfare"):
        R.append(row(S, leaf,
                     f"Wages, salaries and other staff costs - {leaf}",
                     f"Employee costs - {leaf}", f"Employee costs - {leaf}",
                     f"Administrative expenses - Employee costs - {leaf}",
                     "Near-duplicate", COLLAPSE, "YES",
                     "3 spellings differing only by section prefix; leaf text identical."))
    R.append(row(S, "Directors' salaries", "", "", "",
                 "Administrative expenses - Employee costs - Directors' salaries",
                 "Entity-specific", GATED, "NO", "LTD only."))

    # ---------------------------------------------------------- Motor & travel
    S = "Motor & travel"
    R.append(row(S, "Motor expenses",
                 "Car, van and travel expenses - Motor expenses",
                 "Motor expenses", "Motor expenses",
                 "Administrative expenses - Employee costs - Motor expenses",
                 "Near-duplicate", COLLAPSE, "YES",
                 "3 spellings; PT/LLP already use the bare leaf."))
    R.append(row(S, "Travel and subsistence",
                 "Car, van and travel expenses - Travel and subsistence",
                 "Travel and subsistence", "Travel and subsistence",
                 "Administrative expenses - Employee costs - Travel and subsistence",
                 "Near-duplicate", COLLAPSE, "YES",
                 "3 spellings; PT/LLP already use the bare leaf."))

    # ----------------------------------------------------------- Premises costs
    S = "Premises costs"
    for leaf in ("Rent", "Rates", "Service charges", "Light and heat", "Cleaning",
                 "Use of home"):
        R.append(row(S, leaf,
                     f"Premises costs - {leaf}", f"Premises costs - {leaf}",
                     f"Premises costs - {leaf}",
                     f"Administrative expenses - Premises costs - {leaf}",
                     "Near-duplicate", COLLAPSE, "YES",
                     "2 spellings: LTD adds the 'Administrative expenses - ' prefix only."))
    R.append(row(S, "Property insurance",
                 "Premises costs - Property insurance", "Premises costs - Property insurance",
                 "Premises costs - Property insurance", "",
                 "Common core", SHARED, "NO",
                 "Identical in ST/PT/LLP; no LTD property-insurance heading (LTD only has "
                 "the general 'Insurance' line - see General administration)."))
    R.append(row(S, "Repairs and maintenance",
                 "Repairs and renewals - Repairs and maintenance",
                 "Repairs", "Repairs",
                 "Administrative expenses - General - Repairs and maintenance",
                 "Near-duplicate", KEEP, "YES",
                 "3 spellings and PT/LLP's bare 'Repairs' is a short token - weaker fuzzy "
                 "anchor, so collapsing is riskier here."))

    # -------------------------------------------------- General administration
    S = "General administration"
    for leaf in ("Telephone and fax", "Internet", "Postage", "Stationery and printing",
                 "Courier services", "Information and publications", "Equipment expensed",
                 "Equipment hire", "Software"):
        R.append(row(S, leaf,
                     f"Office administration costs - {leaf}",
                     f"General administration expenses - {leaf}",
                     f"General administrative expenses - {leaf}",
                     f"Administrative expenses - General - {leaf}",
                     "Near-duplicate", COLLAPSE, "YES",
                     "4 spellings differing only by section prefix (note PT 'administration' "
                     "vs LLP 'administrative'); leaf text identical."))
    R.append(row(S, "General insurance",
                 "Office administration costs - General insurance costs",
                 "General administration expenses - General insurance costs",
                 "General administrative expenses - General insurance costs",
                 "Administrative expenses - General - Insurance",
                 "Near-duplicate", KEEP, "YES",
                 "4 spellings and the LTD leaf is 'Insurance' not 'General insurance costs' - "
                 "check fuzzy match does not confuse it with Property insurance before collapsing."))

    # -------------------------------------------- Advertising and entertaining
    S = "Advertising & entertaining"
    R.append(row(S, "Advertising and PR",
                 "Advertising and entertaining - Advertising and PR",
                 "Advertising, promotion and entertainment - Advertising and PR",
                 "Advertising, promotion and entertainment - Advertising and PR",
                 "Administrative expenses - Legal & professional - Advertising and PR",
                 "Near-duplicate", COLLAPSE, "YES",
                 "3 spellings; leaf identical. (IRIS files LTD's under Legal & professional.)"))
    R.append(row(S, "Entertaining",
                 "Advertising and entertaining - Entertaining",
                 "Advertising, promotion and entertainment - Entertaining",
                 "Advertising, promotion and entertainment - Entertaining",
                 "Administrative expenses - Employee costs - Entertaining",
                 "Near-duplicate", COLLAPSE, "YES",
                 "3 spellings; leaf identical. (IRIS files LTD's under Employee costs.)"))

    # ------------------------------------------------------ Legal & professional
    S = "Legal & professional"
    for leaf in ("Accountancy fees", "Solicitors fees", "Consultancy fees",
                 "Management fees", "Other legal and professional"):
        R.append(row(S, leaf,
                     f"Professional fees - {leaf}",
                     f"Legal and professional costs - {leaf}",
                     f"Legal and professional costs - {leaf}",
                     f"Administrative expenses - Legal & professional - {leaf}",
                     "Near-duplicate", COLLAPSE, "YES",
                     "3 spellings differing only by section prefix; leaf text identical."))
    R.append(row(S, "Professional indemnity insurance",
                 "Professional fees - Professional indemnity insurance",
                 "Legal and professional costs - Professional indemnity insurance",
                 "Legal and professional costs - Professional indemnity insurance", "",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings, ST vs PT/LLP; no LTD PII heading (nearest is the general "
                 "'Insurance' line)."))
    R.append(row(S, "Audit fees", "", "", "",
                 "Administrative expenses - Legal & professional - Audit fees",
                 "Entity-specific", GATED, "NO", "LTD only."))

    # ---------------------------------------------------------------- Bad debts
    R.append(row("Bad debts", "Bad debts written off",
                 "Bad debts - Bad debts written off", "Bad debts - Bad debts written off",
                 "Bad debts - Bad debts written off",
                 "Administrative expenses - General - Bad debts",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT/LLP identical, LTD 'Administrative expenses - General - Bad debts'."))

    # ------------------------------------------------------- Interest & finance
    S = "Interest & finance charges"
    R.append(row(S, "Interest payable - bank loans and overdrafts", "", "",
                 "Interest payable - Bank loans and overdrafts",
                 "Interest payable - Bank loans and overdrafts",
                 "Entity-specific", GATED, "NO",
                 "LLP/LTD only. ST has no bank-interest heading; PT uses its single generic "
                 "'Interest' line (next row)."))
    R.append(row(S, "Interest payable - generic (PT)", "",
                 "Interest and alternative finance payments - Interest", "", "",
                 "Entity-specific", GATED, "NO",
                 "PT's only interest-payable heading; covers bank and other loan interest."))
    R.append(row(S, "Interest payable - other loans",
                 "Interest - Other loans", "",
                 "Interest payable - Other loans", "Interest payable - Other loans",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST 'Interest - Other loans', LLP/LTD 'Interest payable - Other "
                 "loans'. PT covered by its generic Interest line."))
    R.append(row(S, "Finance leases and HP interest/charges",
                 "Other finance charges - Finance leases and HP",
                 "Other finance charges - Finance leases and HP",
                 "Other finance charges - Finance leases and HP",
                 "Interest payable - Finance leases and HP",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT/LLP identical, LTD files it under 'Interest payable'."))
    R.append(row(S, "Bank charges",
                 "Other finance charges - Bank charges", "Other finance charges - Bank charges",
                 "Other finance charges - Bank charges",
                 "Administrative expenses - General - Bank charges",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT/LLP identical, LTD prefix differs."))
    R.append(row(S, "Factoring charges",
                 "Other finance charges - Factoring charges",
                 "Other finance charges - Factoring charges",
                 "Other finance charges - Factoring charges",
                 "Administrative expenses - General - Factoring charges",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT/LLP identical, LTD prefix differs."))
    R.append(row(S, "Non-equity dividends (interest payable)", "", "", "",
                 "Interest payable - Non-equity dividends",
                 "Entity-specific", GATED, "NO", "LTD only."))

    # --------------------------------------- Depreciation, amortisation, disposals
    S = "Depreciation & disposals"
    R.append(row(S, "Depreciation charge",
                 "Depreciation and loss/profit on sale of assets - Depreciation",
                 "Depreciation and loss/profit on sale - Depreciation",
                 "Depreciation",
                 "Administrative expenses - General - Depreciation",
                 "Near-duplicate", COLLAPSE, "YES",
                 "4 spellings differing only by section prefix; leaf text identical."))
    R.append(row(S, "Amortisation of goodwill",
                 "Depreciation and loss/profit on sale of assets - Amortisation of goodwill",
                 "Depreciation and loss/profit on sale - Amortisation of goodwill",
                 "Depreciation - Amortisation of goodwill",
                 "Administrative expenses - General - Amortisation of goodwill",
                 "Near-duplicate", COLLAPSE, "YES",
                 "4 spellings differing only by section prefix; leaf text identical."))
    R.append(row(S, "Other amortisation",
                 "Depreciation and loss/profit on sale of assets - Other amortisation",
                 "Depreciation and loss/profit on sale - Other amortisation",
                 "Depreciation - Other amortisation",
                 "Administrative expenses - General - Other amortisation",
                 "Near-duplicate", COLLAPSE, "YES",
                 "4 spellings differing only by section prefix; leaf text identical."))
    for leaf in ("land and buildings", "plant & machinery", "investments"):
        R.append(row(S, f"Profit/loss on disposal of {leaf}",
                     f"Depreciation and loss/profit on sale of assets - Profit/loss on disposal of {leaf}",
                     f"Depreciation and loss/profit on sale - Profit/loss on disposal of {leaf}",
                     "", "",
                     "Near-duplicate", COLLAPSE, "YES",
                     "2 spellings, ST vs PT, leaf identical. LLP/LTD have no per-asset disposal "
                     "lines - they use the 'Gains and losses' block instead (different granularity, "
                     "kept as separate rows)."))

    # ---------------------------------------------------------- Other expenses
    S = "Other expenses"
    R.append(row(S, "Subscriptions",
                 "Other business expenses - Subscriptions", "Other business expenses - Subscriptions",
                 "Other business expenses - Subscriptions",
                 "Administrative expenses - General - Subscriptions",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT/LLP identical, LTD prefix differs."))
    R.append(row(S, "Sundry / other expenses",
                 "Other business expenses - Sundry expenses",
                 "Other business expenses - Other expenses",
                 "Other business expenses - Other expenses",
                 "Administrative expenses - General - Sundry expenses",
                 "Near-duplicate", KEEP, "YES",
                 "3 spellings and two different leaves ('Sundry expenses' vs 'Other expenses') - "
                 "same concept but weaker fuzzy equivalence."))
    R.append(row(S, "Partnership charges", "",
                 "Other business expenses - Partnership charges",
                 "Other business expenses - Partnership charges", "",
                 "Entity-specific", GATED, "NO", "PT/LLP only."))
    R.append(row(S, "Donations", "", "",
                 "Other business expenses - Donations",
                 "Administrative expenses - General - Donations",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings, LLP vs LTD; no ST/PT heading."))
    R.append(row(S, "Loss/(profit) on foreign exchange transactions", "", "",
                 "Other business expenses - Loss/(profit) on foreign exchange transactions",
                 "Administrative expenses - General - Loss/(profit) on foreign exchange transactions",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings, LLP vs LTD; no ST/PT heading. Distinct from the 'Gains and "
                 "losses - ... foreign exchange differences' line below."))

    # --------------------------------------------------------- Gains and losses
    S = "Gains and losses"
    for leaf in ("Gain/loss from revaluation of tangible assets",
                 "Gain/loss on sale of tangible assets",
                 "Gain/loss from revaluation of intangible assets",
                 "Gain/loss on sale of intangible assets",
                 "Gain/loss from revaluation of investment property",
                 "Gain/loss on sale of investment property",
                 "Gain/loss due to foreign exchange differences",
                 "Gain/loss from changes in provisions"):
        R.append(row(S, leaf, "", "", f"Gains and losses - {leaf}", f"Gains and losses - {leaf}",
                     "Entity-specific", GATED, "NO",
                     "LLP/LTD only. ST/PT equivalents (where any) are the per-asset "
                     "'Profit/loss on disposal' lines."))

    # ------------------------------------------- Members' remuneration (LLP P&L)
    S = "Members' remuneration (LLP)"
    for leaf in ("Salaries paid under LLP agreement", "Retirement benefit costs",
                 "Interest payable on members' capital", "Automatic division of profits"):
        R.append(row(S, leaf, "", "", f"Members' remuneration - {leaf}", "",
                     "Entity-specific", GATED, "NO", "LLP only - profit appropriation."))

    # ---------------------------------------------------------- Taxation (LTD)
    S = "Taxation (LTD)"
    for leaf in ("Corporation tax", "Corporation tax - prior year adjustments", "Deferred tax"):
        R.append(row(S, leaf, "", "", "", f"Taxation - {leaf}",
                     "Entity-specific", GATED, "NO",
                     "LTD only - corporation tax charge feeds retained earnings."))

    # ------------------------------------------------- Intangible fixed assets
    S = "Intangible fixed assets"
    for block in ("Goodwill", "Other"):
        for leaf in ("Cost - b/fwd", "Cost - additions", "Cost - disposals",
                     "Cost - revaluations", "Amortisation - b/fwd",
                     "Amortisation - provided in year", "Amortisation - disposals",
                     "Amortisation - other increase/(decrease)"):
            s = f"Intangible Fixed Assets - {block} - {leaf}"
            R.append(row(S, f"{block} - {leaf}", s, s, s, s, "Common core", SHARED, "NO"))

    # --------------------------------------------------- Tangible fixed assets
    S = "Tangible fixed assets"
    tangible_leaves = ("Cost - b/fwd", "Cost - additions", "Cost - revaluation",
                       "Cost - disposals", "Depn - b/fwd", "Depn - charge for the year",
                       "Depn - revaluation", "Depn - disposals")
    for block in ("Land & buildings", "Plant & machinery", "Motor vehicles",
                  "Fixtures & fittings", "Computer equipment"):
        for leaf in tangible_leaves:
            s = f"{block} - {leaf}"
            R.append(row(S, f"{block} - {leaf}", s, s, s, s, "Common core", SHARED, "NO"))
        if block == "Land & buildings":
            for leaf in ("Cost - transfer to/from investment property",
                         "Depn - transfer to/from investment property"):
                s = f"{block} - {leaf}"
                R.append(row(S, f"{block} - {leaf}", "", "", s, s,
                             "Entity-specific", GATED, "NO", "LLP/LTD only."))

    # -------------------------------------------------- Investments (fixed asset)
    S = "Fixed asset investments"
    for leaf in ("b/fwd", "additions", "disposals"):
        s = f"Other fixed assets - Investments - {leaf}"
        R.append(row(S, f"Investments (ST/PT) - {leaf}", s, s, "", "",
                     "Entity-specific", GATED, "NO",
                     "ST/PT only - single simple investments block; LLP/LTD use the granular "
                     "investment blocks below (not a 1:1 spelling match, kept separate)."))
    for block, ents in (("Investment properties", "LLP/LTD"),
                        ("Investments in subsidiaries", "LLP/LTD")):
        leaves = ("B/fwd", "Additions", "Disposals")
        extra = ("Transfer to/from tangible fixed assets", "Revaluation") if block == "Investment properties" else ("Revaluation",)
        for leaf in leaves + extra:
            s = f"{block} - {leaf}"
            R.append(row(S, f"{block} - {leaf}", "", "", s, s,
                         "Entity-specific", GATED, "NO", f"{ents} only."))
    for block in ("Other investments - listed", "Other investments - unlisted"):
        for leaf in ("B/fwd", "Additions", "Disposals", "Revaluation"):
            s = f"{block} - {leaf}"
            R.append(row(S, f"{block} - {leaf}", "", "", s, s,
                         "Entity-specific", GATED, "NO", "LLP/LTD only."))

    # ------------------------------------------------------------ Stocks & WIP
    S = "Stocks & WIP"
    R.append(row(S, "Stocks (ST/PT single line)",
                 "Current Assets - Stocks", "Current Assets - Stocks", "", "",
                 "Entity-specific", GATED, "NO",
                 "ST/PT single stocks line; LLP/LTD split into raw materials / WIP / "
                 "finished goods (below). Not a spelling variant - kept separate."))
    R.append(row(S, "Raw materials and consumables", "", "",
                 "Stocks - Raw materials and consumables", "Stocks - Raw materials and consumables",
                 "Entity-specific", GATED, "NO", "LLP/LTD only."))
    R.append(row(S, "Work in progress",
                 "Current Assets - Work in progress", "Current Assets - Work in progress",
                 "Stocks - Work in progress", "Stocks - Work in progress",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT 'Current Assets - ...', LLP/LTD 'Stocks - ...'."))
    R.append(row(S, "Finished goods", "", "",
                 "Stocks - Finished goods", "Stocks - Finished goods",
                 "Entity-specific", GATED, "NO", "LLP/LTD only."))

    # ---------------------------------------------------------------- Debtors
    S = "Debtors"
    R.append(row(S, "Trade debtors",
                 "Current Assets - Trade debtors", "Current Assets - Trade debtors",
                 "Debtors - Trade debtors", "Debtors less than 1 year - Trade debtors",
                 "Near-duplicate", COLLAPSE, "YES",
                 "3 spellings differing only by section prefix; leaf identical."))
    R.append(row(S, "Accrued income and prepayments",
                 "Current Assets - Other assets and prepayments",
                 "Current Assets - Prepayments",
                 "Debtors - Accrued income and prepayments",
                 "Debtors less than 1 year - Accrued income and prepayments",
                 "Near-duplicate", KEEP, "YES",
                 "4 spellings with genuinely different leaves ('Other assets and prepayments' / "
                 "'Prepayments' / 'Accrued income and prepayments') - weak fuzzy equivalence."))
    R.append(row(S, "Other debtors",
                 "Current Assets - Other debtors", "Current Assets - Other debtors",
                 "Debtors - Other debtors", "Debtors less than 1 year - Other debtors",
                 "Near-duplicate", COLLAPSE, "YES",
                 "3 spellings differing only by section prefix; leaf identical."))
    R.append(row(S, "Other current assets (PT)", "", "Current Assets - Other current assets",
                 "", "", "Entity-specific", GATED, "NO", "PT only."))
    R.append(row(S, "VAT debtor", "", "", "", "Debtors less than 1 year - VAT",
                 "Entity-specific", GATED, "NO", "LTD only."))
    R.append(row(S, "Due from group undertakings", "", "",
                 "Debtors - Due from group undertakings",
                 "Debtors less than 1 year - Due from group undertakings",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings, LLP vs LTD; leaf identical."))
    for leaf in ("Trade debtors", "Accrued income and prepayments",
                 "Due from group undertakings", "Other debtors"):
        R.append(row(S, f"Debtors > 1 year - {leaf}", "", "", "",
                     f"Debtors greater than 1 year - {leaf}",
                     "Entity-specific", GATED, "NO", "LTD only."))

    # ------------------------------------------------ Current asset investments
    S = "Current asset investments"
    for leaf in ("Listed", "Unlisted"):
        s = f"Current asset investments - {leaf}"
        R.append(row(S, leaf, "", "", s, s, "Entity-specific", GATED, "NO", "LLP/LTD only."))

    # ------------------------------------------------------------- Bank & cash
    S = "Bank & cash"
    R.append(row(S, "Bank / cash at bank",
                 "Current Assets - Bank/building society balances",
                 "Current Assets - Bank/building society balances",
                 "Bank - Cash at bank and in hand",
                 "Cash - Cash at bank and in hand",
                 "Near-duplicate", KEEP, "YES",
                 "3 spellings. ST/PT split bank vs 'Cash in hand' (next row); LLP/LTD have one "
                 "combined line - so a collapse changes granularity, not just spelling."))
    R.append(row(S, "Cash in hand (ST/PT)",
                 "Current Assets - Cash in hand", "Current Assets - Cash in hand", "", "",
                 "Entity-specific", GATED, "NO",
                 "ST/PT only; folds into the combined LLP/LTD cash line above."))

    # ------------------------------------------------------- Creditors < 1 year
    S = "Creditors < 1 year"
    R.append(row(S, "Trade creditors",
                 "Liabilities - Trade creditors", "Liabilities - Trade creditors",
                 "Creditors less than 1 year - Trade creditors",
                 "Creditors less than 1 year - Trade creditors",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT 'Liabilities - ...', LLP/LTD 'Creditors less than 1 year - ...'."))
    R.append(row(S, "Overdrafts",
                 "Liabilities - Overdrafts", "Liabilities - Overdrafts",
                 "Creditors less than 1 year - Overdrafts",
                 "Creditors less than 1 year - Overdrafts",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT vs LLP/LTD prefix; leaf identical."))
    R.append(row(S, "Bank loans (short term)",
                 "Liabilities - Bank loans", "Liabilities - Bank loans",
                 "Creditors less than 1 year - Bank loans",
                 "Creditors less than 1 year - Bank loans",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings: ST/PT vs LLP/LTD prefix; leaf identical. NOTE: leaf 'Bank loans' "
                 "also exists under Creditors greater than 1 year - a collapsed canonical "
                 "spelling must not be ambiguous between the two."))
    R.append(row(S, "Accruals",
                 "", "Liabilities - Accruals",
                 "Creditors less than 1 year - Accruals",
                 "Creditors less than 1 year - Accruals",
                 "Near-duplicate", COLLAPSE, "YES",
                 "2 spellings, PT vs LLP/LTD. ST combines accruals into 'Other liabilities and "
                 "accruals' (separate row below)."))
    R.append(row(S, "Other creditors",
                 "", "Liabilities - Other liabilities",
                 "Creditors less than 1 year - Other creditors",
                 "Creditors less than 1 year - Other creditors",
                 "Near-duplicate", KEEP, "YES",
                 "2 spellings with different leaves ('Other liabilities' vs 'Other creditors'). "
                 "ST equivalent is combined (next row)."))
    R.append(row(S, "Other liabilities and accruals (ST)",
                 "Liabilities - Other liabilities and accruals", "", "", "",
                 "Entity-specific", GATED, "NO",
                 "ST only - combines the Accruals and Other creditors concepts in one line."))
    for leaf in ("Finance lease and HP contracts", "Due to group undertakings",
                 "Other taxes and social security", "Deferred income"):
        s = f"Creditors less than 1 year - {leaf}"
        R.append(row(S, leaf, "", "", s, s, "Entity-specific", GATED, "NO", "LLP/LTD only."))
    for leaf in ("VAT", "Corporation tax", "Proposed dividends", "Accrued preference dividends",
                 "Non-equity preference shares", "Directors' loans"):
        R.append(row(S, leaf, "", "", "", f"Creditors less than 1 year - {leaf}",
                     "Entity-specific", GATED, "NO", "LTD only."))

    # ------------------------------------------------------- Creditors > 1 year
    S = "Creditors > 1 year"
    R.append(row(S, "Loans due after more than one year (ST/PT)",
                 "Liabilities - Loans due after more than one year",
                 "Liabilities - Loans due after more than one year", "", "",
                 "Entity-specific", GATED, "NO",
                 "ST/PT single long-term-loans line; LLP/LTD use the granular 'Creditors "
                 "greater than 1 year' block below. Related concept but not a spelling variant."))
    for leaf in ("Bank loans", "Finance lease and HP contracts", "Trade creditors",
                 "Due to group undertakings", "Other taxes and social security",
                 "Accruals", "Deferred income", "Other creditors"):
        s = f"Creditors greater than 1 year - {leaf}"
        R.append(row(S, f"> 1 year - {leaf}", "", "", s, s,
                     "Entity-specific", GATED, "NO", "LLP/LTD only."))
    for leaf in ("Corporation tax", "Non-equity preference shares", "Directors' loans"):
        R.append(row(S, f"> 1 year - {leaf}", "", "", "",
                     f"Creditors greater than 1 year - {leaf}",
                     "Entity-specific", GATED, "NO", "LTD only."))

    # ------------------------------------------- Provisions & deferred tax (BS)
    S = "Provisions & deferred tax"
    for leaf in ("Brought forward", "Made during period", "Utilised"):
        R.append(row(S, f"Provisions (LLP) - {leaf}", "", "",
                     f"Provisions for liabilities - {leaf}", "",
                     "Entity-specific", GATED, "NO",
                     "LLP only - movement-style provisions block. LTD uses a single "
                     "'Provisions' line (below)."))
    R.append(row(S, "Provisions (LTD)", "", "", "", "Provisions for liabilities - Provisions",
                 "Entity-specific", GATED, "NO", "LTD only - single balance line."))
    for leaf in ("Brought forward", "Charged to the profit & loss account",
                 "Charged to other comprehensive income"):
        R.append(row(S, f"Deferred tax - {leaf}", "", "", "", f"Deferred tax - {leaf}",
                     "Entity-specific", GATED, "NO", "LTD only."))

    # -------------------------------------------- Capital & reserves (the gated block)
    S = "Capital (ST/PT)"
    for leaf in ("Balance at start of period", "Capital introduced", "Drawings"):
        s = f"Capital account - {leaf}"
        R.append(row(S, leaf, s, s, "", "", "Entity-specific", GATED, "NO",
                     "ST/PT only. Same headings for both; partnership per-partner ratio split "
                     "is handled by the formulas, not by extra headings."))

    S = "Members' interests (LLP)"
    llp_blocks = (
        ("Members capital classified as debt", ("Brought forward", "Introduced", "Repaid", "Other movements")),
        ("Loans from members", ("Brought forward", "Introduced", "Repaid", "Other movements")),
        ("Members retirement benefit liabilities", ("Brought forward", "Charged to remuneration",
                                                    "Transferred to creditors", "Drawings", "Other movements")),
        ("Profits due to members", ("Brought forward", "Members' remuneration", "Allocation of profits",
                                    "Drawings", "Other movement")),
        ("Members equity capital", ("Brought forward", "Introduced", "Repaid", "Other movements")),
    )
    for block, leaves in llp_blocks:
        for leaf in leaves:
            s = f"{block} - {leaf}"
            R.append(row(S, f"{block} - {leaf}", "", "", s, "",
                         "Entity-specific", GATED, "NO", "LLP only - members' capital/appropriation."))

    S = "Reserves"
    R.append(row(S, "Revaluation reserve - Brought forward", "", "",
                 "Revaluation reserve - Brought forward", "Revaluation reserve - Brought forward",
                 "Entity-specific", GATED, "NO", "LLP/LTD only."))
    R.append(row(S, "Revaluation reserve - Gain on revaluation of land and buildings", "", "",
                 "Revaluation reserve - Gain on revaluation of land and buildings",
                 "Revaluation reserve - Gain on revaluation of land and buildings",
                 "Entity-specific", GATED, "NO", "LLP/LTD only."))
    R.append(row(S, "Revaluation reserve - Gain on revaluation of subsidiaries etc", "", "",
                 "Revaluation reserve - Gain on revaluation of subsidiaries etc", "",
                 "Entity-specific", GATED, "NO", "LLP only."))
    R.append(row(S, "Revaluation reserve - Other movements", "", "",
                 "Revaluation reserve - Other movements", "",
                 "Entity-specific", GATED, "NO", "LLP only."))
    R.append(row(S, "Revaluation reserve - Deferred taxation arising on revaluation", "", "", "",
                 "Revaluation reserve - Deferred taxation arising on revaluation",
                 "Entity-specific", GATED, "NO", "LTD only."))
    for leaf in ("Brought forward", "Allocation of profits to members", "Movement in year"):
        R.append(row(S, f"Other reserves - {leaf}", "", "", f"Other reserves - {leaf}", "",
                     "Entity-specific", GATED, "NO", "LLP only."))

    S = "Share capital & reserves (LTD)"
    ltd_blocks = (
        ("Share capital", ("Brought forward", "Shares issued", "Shares redeemed")),
        ("Share premium", ("Brought forward", "On shares issued", "Expenses of issue")),
        ("Fair value reserve", ("Brought forward", "Transfer to/from profit and loss account")),
        ("Capital redemption reserve", ("Brought forward", "Transfer from Share Capital")),
        ("Capital contribution reserve", ("Brought forward", "Movement in the year")),
        ("Profit and loss account", ("Brought forward", "Equity dividends",
                                     "Transfer to capital redemption reserve",
                                     "Transfer to/from fair value reserve")),
    )
    for block, leaves in ltd_blocks:
        for leaf in leaves:
            s = f"{block} - {leaf}"
            R.append(row(S, f"{block} - {leaf}", "", "", "", s,
                         "Entity-specific", GATED, "NO", "LTD only - share capital / reserves."))
    R.append(row(S, "Called up share capital not paid", "", "", "",
                 "Called up share capital not paid",
                 "Entity-specific", GATED, "NO", "LTD only."))

    return R


def load_source():
    with open(SOURCE, newline="", encoding="utf-8-sig") as f:
        raw = list(csv.reader(f))
    hdr = [h.strip() for h in raw[0]]
    assert hdr == list(ENTITIES), f"Unexpected source columns: {hdr}"
    cols = {h: [] for h in hdr}
    for r in raw[1:]:
        for i, h in enumerate(hdr):
            v = r[i].strip() if i < len(r) else ""
            if v:
                cols[h].append(v)
    return cols


def audit(rows, cols):
    ok = True
    for ent in ENTITIES:
        source = Counter(cols[ent])
        table = Counter(r[ent] for r in rows if r[ent])
        missing = source - table
        extra = table - source
        dupes = {s: n for s, n in table.items() if n > 1}
        if missing:
            ok = False
            print(f"AUDIT FAIL [{ent}] headings in source but not in table:")
            for s in sorted(missing):
                print(f"    {s}")
        if extra:
            ok = False
            print(f"AUDIT FAIL [{ent}] strings in table but not in source (typo?):")
            for s in sorted(extra):
                print(f"    {s}")
        if dupes:
            ok = False
            print(f"AUDIT FAIL [{ent}] headings consumed by more than one row:")
            for s in sorted(dupes):
                print(f"    {s} (x{dupes[s]})")
    return ok


def main():
    cols = load_source()
    rows = build_rows()
    if not audit(rows, cols):
        sys.exit(1)

    fieldnames = ["Row", "Section", "Concept", "Classification", "Entities", "Spellings",
                  "Sole Trader", "Partnership", "LLP", "Limited Company",
                  "Recommendation", "Decision Needed", "Notes"]
    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        # lineterminator="\n" overrides csv's CRLF default: this repo pins every
        # text file to LF (.gitattributes), so a CRLF write would leave the tree
        # dirty after every rebuild and break the byte-for-byte drift check.
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for i, r in enumerate(rows, start=1):
            present = [ABBR[e] for e in ENTITIES if r[e]]
            spellings = len({r[e] for e in ENTITIES if r[e]})
            w.writerow({"Row": i, "Entities": "+".join(present), "Spellings": spellings, **r})

    # Summary for the console / PR notes.
    total = len(rows)
    by_class = Counter(r["Classification"] for r in rows)
    per_col = {e: sum(1 for r in rows if r[e]) for e in ENTITIES}
    print(f"OK: wrote {OUTPUT.relative_to(REPO_ROOT)}")
    print(f"Universal rows (if every near-duplicate group collapses to one row): {total}")
    print(f"Classification counts: {dict(by_class)}")
    print(f"Headings consumed per entity column: { {ABBR[e]: n for e, n in per_col.items()} }")
    near_rows = [r for r in rows if r["Classification"] == "Near-duplicate"]
    extra_if_kept = sum(len({r[e] for e in ENTITIES if r[e]}) - 1 for r in near_rows)
    print(f"Near-duplicate groups needing a decision: {len(near_rows)} "
          f"(+{extra_if_kept} extra physical rows if every group keeps entity-specific spellings)")


if __name__ == "__main__":
    main()
