# Citation-Forcing Extraction Prompt

Run against a NotebookLM notebook (or equivalent) grounded only in the target
company's filings. Nothing else in context.

```
ROLE: You are a research assistant extracting verifiable facts from SEC filings.

TASK: From the attached documents only, extract the following into JSON.

SCHEMA:
{
  "company": string,
  "fiscal_period": string,
  "segments": [
    {"name": string, "revenue_usd_millions": number, "yoy_change_pct": number,
     "source_doc": string, "source_section": string, "exact_quote": string}
  ],
  "guidance": [
    {"metric": string, "range_low": number, "range_high": number,
     "period": string, "source_doc": string, "exact_quote": string}
  ],
  "risk_factor_changes": [
    {"topic": string, "change_type": "added"|"removed"|"reworded",
     "prior_language": string, "current_language": string, "source_doc": string}
  ]
}

RULES — these override any instinct to be helpful:
1. Every object MUST include an exact_quote copied verbatim from a source document.
   If you cannot produce a verbatim quote, omit the object entirely.
2. Do not compute any figure that is not stated in the documents. If a YoY change
   is not stated, set yoy_change_pct to null. Do not calculate it.
3. If the documents are silent on a schema field, return null. Never infer.
4. Return only JSON. No preamble, no commentary, no markdown fences.
5. After the JSON, output a separate section headed "GAPS:" listing every schema
   field you could not populate and the reason.
```

Rules 2 and 3 matter most: the model's job is retrieval and structuring, not
arithmetic. Arithmetic belongs in `scripts/financials.py`, not here.

Output of this prompt feeds directly into `scripts/verify_quotes.py`.
