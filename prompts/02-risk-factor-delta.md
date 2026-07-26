# Risk-Factor Delta Prompt

Run as its own pass, separate from the main extraction — it deserves a
dedicated prompt because models do it badly when it's one field among many.

```
Compare Item 1A (Risk Factors) in the FY2024 10-K against the FY2025 10-K.
Output a table: Topic | Status (new/removed/materially reworded/unchanged) |
FY2024 language (verbatim) | FY2025 language (verbatim) | What changed in one sentence.
Include ONLY rows where status is not "unchanged". Verbatim means verbatim; if you
cannot quote both sides, exclude the row and list it under UNVERIFIED.
```

Output feeds `scripts/exhibits.py risk-factor-delta` (see
`sample-data/sample_riskfactors.csv` for the expected column shape:
`risk_factor, prior_language, current_language, change_type`).
