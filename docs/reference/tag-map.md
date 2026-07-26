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

