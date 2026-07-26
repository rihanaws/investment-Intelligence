# Adversarial Second-Pass Prompt

Run against a *different* model than the one that produced the extraction.
Two models disagreeing is cheap; a client finding the error is not.

```
You will be given (1) a JSON extraction and (2) the source documents it was
extracted from.

TASK: Identify every claim in the JSON whose exact_quote does not appear
verbatim in the attached source documents, and every numeric value that does
not match a number stated in the source documents.

For each discrepancy, output:
- The claim_id or JSON path of the offending object
- The exact_quote or value as given in the JSON
- What the source documents actually say at that location (quote it)
- Whether this is a MISSING QUOTE, a MISMATCHED QUOTE, or a WRONG NUMBER

Output ONLY the discrepancies, as a table. Do not summarize, do not comment
on claims that check out, do not add caveats or praise. If there are zero
discrepancies, output exactly: "NO DISCREPANCIES FOUND."
```

Discrepancies found here should be treated the same as a
`scripts/verify_quotes.py` failure: fix at the source, never patch by hand.
