# Research Desk Toolkit

A local production toolkit for fixed-scope, impersonal, factual equity
research reports — the scripts, templates, and prompts specified by the
*30-Day Research Desk* curriculum. No web app, no database, no LLM API
orchestration: the AI-drafting steps are run manually in your own
ChatGPT/Claude/Gemini/NotebookLM session, using the prompt files here as
copy-paste inputs.

**This is not investment advice tooling and does not produce investment
advice.** Every template enforces the perimeter: factual research only, no
recommendations, no reference to a client's portfolio or holdings. See
`templates/prohibited-language.md` and `templates/standing-disclaimer.txt`.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Requires Python 3.11+ and `pandas`.

## Layout

```
scripts/     Four CLI tools: ingest financials, verify quotes, lint language, build exhibits
templates/   Report skeleton, disclaimers, engagement letter, SKU sheet, rubric, evidence index
prompts/     The exact LLM prompts used at each stage — paste into your own LLM UI
docs/        SOP with time-boxed stages, QC checklist, XBRL tag-map reference
sample-data/ Illustrative (not real) fixture CSVs so exhibits.py runs out of the box
samples/     Fixtures for testing verify_quotes.py
```

## Quickstart

**Pull a company's financials from SEC XBRL:**
```bash
python scripts/financials.py 0000320193 Revenues GrossProfit --out out/aapl.csv
```
(0000320193 is Apple's CIK — replace with your target company's. Set
`USER_AGENT` at the top of `financials.py` to your own name/email; SEC
requires a descriptive User-Agent on all requests.)

**Verify every quote in an extraction JSON against source documents:**
```bash
python scripts/verify_quotes.py samples/sample_extraction_valid.json samples/
# exits 0

python scripts/verify_quotes.py samples/sample_extraction_broken.json samples/
# exits 1 — the fabricated quote is caught
```

**Lint a draft for advisory language before it ships:**
```bash
python scripts/lint_language.py templates/report-skeleton.md
```

**Generate the five standard exhibits from sample data:**
```bash
python scripts/exhibits.py all --data-dir sample-data/ --out-dir out/exhibits/
```
Each exhibit can also be run standalone with your own reshaped CSV — see the
docstring in `scripts/exhibits.py` for the expected input columns per
exhibit. Note that `financials.py`'s raw output (one row per tag/period) is
not the same shape each exhibit expects; reshaping into segment/guidance/
peer/risk-factor tables is a manual step by design — ingestion and
derivation stay separate so an error in one isn't invisible inside the
other.

## Curriculum day → file map

| Day | Produces / uses |
|---|---|
| 1 | `templates/scope-sheet.md`, `templates/prohibited-language.md`, `templates/standing-disclaimer.txt` |
| 2 | `templates/evidence-index.csv` |
| 3 | `prompts/01-citation-forcing-extraction.md`, `prompts/02-risk-factor-delta.md` |
| 4 | `scripts/verify_quotes.py`, `templates/tie-out-sheet.csv`, `prompts/04-red-team-interpretation.md`, `prompts/03-adversarial-second-pass.md` |
| 5 | `scripts/financials.py`, `docs/reference/tag-map.md` |
| 6 | `scripts/exhibits.py` |
| 7 | `templates/report-skeleton.md`, `templates/shipping-rubric.md` |
| 8 | `docs/SOP.md`, `scripts/lint_language.py` |
| 11 | `prompts/05-earnings-call-language-delta.md` |
| 13 | `templates/sku-sheet.md` |
| 14 | `docs/QC-CHECKLIST.md` |
| 20 | `templates/engagement-letter.md`, `templates/invoice-template.md` |

## Regulatory note

This toolkit encodes the curriculum's perimeter design (institutional buyers
only, facts not recommendations, no portfolio contact, flat fees) as
enforced defaults — not as a legal opinion. Get US securities counsel before
your third paid engagement. See `templates/engagement-letter.md`'s perimeter
clause and `templates/prohibited-language.md` for the operating rules this
toolkit assumes.
# investment-Intelligence
