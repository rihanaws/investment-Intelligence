# XBRL Tag Map

Tag availability varies by filer. Do not hard-code a universal tag list —
inspect `facts["facts"]["us-gaap"].keys()` for each new company and record
which tag you used in the report's methodology note. This file compounds in
value with every engagement — add a row whenever you hit a new filer's
quirk.

| Concept | Primary tag | Fallback tag(s) | Notes |
|---|---|---|---|
| Revenue | `Revenues` | `RevenueFromContractWithCustomerExcludingAssessedTax`, `RevenueFromContractWithCustomerIncludingAssessedTax` | Post-ASC 606 filers commonly use the `RevenueFromContractWithCustomer*` tags instead of `Revenues`. |
| Total assets | `Assets` | — | Generally consistent across filers. |
| Net income | `NetIncomeLoss` | `ProfitLoss` | `ProfitLoss` includes noncontrolling interests; `NetIncomeLoss` typically excludes them — confirm which the filer means. |
| Gross profit | `GrossProfit` | (derive: Revenue − `CostOfRevenue`) | Not all filers tag `GrossProfit` directly. |
| Diluted EPS | `EarningsPerShareDiluted` | — | — |
| Operating income | `OperatingIncomeLoss` | — | — |
| Restaurant/retail revenue (food & beverage specifically) | `FoodAndBeverageRevenue` | `Revenues` (total, includes delivery/other) | Chipotle reports both — `Revenues` is the total ($11,925.6M FY2025); `FoodAndBeverageRevenue` is the subset used for the "digital sales as % of food and beverage revenue" metric in MD&A. Don't conflate the two when replicating a percentage the company discloses. |

## Known cross-tag `fp` label mismatches

Some filers label the same `(start, end)` reporting window with a
**different `fp` value on different tags**, even within the same filing set.
`scripts/financials.py` handles this by joining strictly on `(start, end)`
and never on `fp` — but it's worth recording known instances here so a
future session recognizes the pattern immediately instead of re-diagnosing
it:

- **Chipotle Mexican Grill, Inc.** (CIK 1058090): `Revenues` and
  `OperatingIncomeLoss` tag the 2024-04-01..2024-06-30 window as `fp="Q2"`;
  `NetIncomeLoss` tags the identical window as `fp="Q3"`, in the same set of
  10-Q filings. See `CLAUDE.md`'s `financials.py` section for the full
  writeup and the fix.

