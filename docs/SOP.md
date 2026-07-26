# 48-Hour Production SOP

Total working time: ~8.5 hours inside a 48-hour calendar window. The gap is
intentional — it absorbs a filing that won't parse, a missing transcript, and
the discrepancies you'll chase during verification.

| Stage | Box | Output | Kill condition |
|---|---|---|---|
| 0. Intake and scope confirmation | 30 min | Signed scope line, target company confirmed, exclusions listed | Client requests portfolio-specific work → renegotiate scope or decline |
| 1. Document acquisition | 45 min | All filings + transcripts downloaded, converted to `.txt`, URLs logged | Filings unavailable / foreign private issuer with different forms → flag to client before proceeding |
| 2. Numeric pull | 30 min | `financials.py` run, CSV produced, tags recorded | Tag unavailable → substitute and document, do not silently omit |
| 3. Extraction pass | 90 min | Structured JSON + GAPS list | GAPS list exceeds 30% of schema → tell client the filings don't support the scope |
| 4. Adversarial pass | 30 min | Discrepancy list | — |
| 5. Verification gauntlet | 60 min | Tier-1 clean (`verify_quotes.py`), tie-out sheet complete, red-team notes | Any Tier-1 failure → return to stage 3, never patch by hand |
| 6. Exhibits | 60 min | Five PNGs (`exhibits.py`) | — |
| 7. Drafting | 120 min | Full narrative | — |
| 8. Prohibited-language scan + rubric | 45 min | Score ≥85 (`lint_language.py` + shipping rubric) | Score <85 → do not ship, extend delivery and tell the client |
| 9. Delivery pack | 30 min | PDF + evidence appendix + exhibit files | — |

**Total:** ~8.5 working hours.

Rewrite these boxes with your own measured cycle times after your first two
practice runs (see Day 10 of the curriculum) — this table is a starting
point, not a promise.
