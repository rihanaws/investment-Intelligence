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

## Present-but-stale tags (a tag existing ≠ a tag being current)

A filer that switched tags mid-history keeps the **old tag in
`companyfacts` forever**, holding only its pre-switch facts. Requesting it
for recent periods returns an entirely `NaN` column — plus blank
`fy`/`fp`/`form`/`filed` if it was the *first* tag requested, since that
display metadata comes from the first requested tag and there are no rows
in range to take it from. The output looks like the cross-tag join bug but
isn't; nothing was dropped, the tag simply has no recent data.

Before concluding `financials.py` lost data, check the tag's actual fact
date range:

```python
units = facts["facts"]["us-gaap"][TAG]["units"]["USD"]
print(min(u["end"] for u in units), max(u["end"] for u in units), len(units))
```

- **Apple Inc.** (CIK 320193): `Revenues` is present but holds only 11
  facts ending **2018-09-29** — Apple moved to
  `RevenueFromContractWithCustomerExcludingAssessedTax` on ASC 606
  adoption, which has 113 facts running to 2026-03-28. Use the ASC 606 tag
  for any Apple period after FY2018. Confirmed July 2026.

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

## Known foreign-private-issuer XBRL history gaps

A filer that was previously a foreign private issuer (filing 40-F, 20-F, or
6-K) has **no XBRL facts in `companyfacts` at all** for the fiscal years it
reported under those forms — `scripts/financials.py` only reads facts
tagged under `form="10-K"` or `form="10-Q"`, and FPI forms don't populate
those tags in the SEC's XBRL frames the same way. This is not a bug in the
script filtering something out; the data genuinely isn't there for those
years.

- **Shopify Inc.** (CIK 1594805): a Canadian corporation and foreign private
  issuer that voluntarily files domestic 10-K/10-Q/8-K instead of its
  available FPI forms (see its FY2024 10-K's Explanatory Note). Filed Form
  40-F for FY2021-FY2023, then switched to Form 10-K starting with FY2024
  (filed 2025-02-11) — its first-ever domestic annual report. Its XBRL
  company facts only go back to FY2022, captured solely as a prior-year
  comparative inside that first 10-K; FY2021 and earlier are not retrievable
  via `companyfacts` at all. `scripts/financials.py`'s `build()` now warns
  on stderr whenever it returns fewer periods than requested, naming this
  cause explicitly. If an engagement needs pre-transition figures for a
  filer like this, they must be pulled by hand from the historical 40-F/
  20-F filings — there is no XBRL shortcut.

