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

**Total:** ~8.5 working hours (original estimate, unvalidated).

## Measured cycle times (after 4 practice runs)

Per Day 10 of the curriculum: rewrite the boxes from real measurement, not
feel. Four scoped proof-runs were completed against real SEC filings —
Block, Inc. (multi-segment fintech), Datadog, Inc. (single-segment SaaS),
Chipotle Mexican Grill, Inc. (restaurant/consumer), and Shopify Inc.
(e-commerce SaaS, and — deliberately — a real foreign private issuer with a
40-F-to-10-K filing-history transition), all July 2026, a different filer
shape each time by design. All four runs were narrower than a full client
engagement (7-8 evidence rows instead of 30, 2-3 exhibits instead of 5, no
peer comparison or guidance section) — treat the measured times below as a
floor for a scoped brief, not a ceiling for a full deep-dive.

| Stage | Original box | Run #1 (Block) | Run #2 (Datadog) | Run #3 (Chipotle) | Run #4 (Shopify) | Notes |
|---|---|---|---|---|---|---|
| 0. Intake | 30 min | ~10 min | ~2 min | ~2 min | ~5 min (confirming actual filing form type before assuming) | FPI targets need an extra check: confirm actual form type before assuming 10-K/40-F |
| 1. Document acquisition | 45 min | ~25 min | ~4 min | ~4 min | ~4 min | The iXBRL text-pollution fix (run #1) held up on a fourth filer |
| 2. Numeric pull | 30 min | ~15 min | ~2 min | ~20 min (1 new bug found+fixed) | ~15 min (1 new bug found+fixed) | Run #4 found ANOTHER new bug (silent short-series on FPI transitions) — this stage has now found a new issue in 2 of 4 runs despite being "fully scripted" |
| 3. Extraction pass | 90 min | ~40 min | ~25 min | ~20 min | ~20 min | The most judgment-driven stage; compresses with familiarity and reused report structure, but doesn't collapse to near-zero |
| 4. Adversarial pass | 30 min | folded into stage 5 | folded into stage 5 | folded into stage 5 | folded into stage 5 | None of the four scoped runs used a separate second-model LLM call; a real engagement should still run it separately |
| 5. Verification gauntlet | 60 min | ~5 min | ~2 min | ~2 min | ~2 min | `verify_quotes.py` is fast once the extraction is done; this box was oversized for a scoped run, but a full 30-row evidence index will take longer |
| 6. Exhibits | 60 min | ~20 min (2 bugs found+fixed) | ~15 min (1 new bug found+fixed) | ~25 min (2 new bugs found+fixed) | ~10 min (0 new bugs) | First run with zero new exhibits.py bugs — real evidence the prior 5 fixes have stabilized this script |
| 7. Drafting | 120 min | ~20 min | ~15 min | ~15 min | ~15 min | Compresses fast once the report skeleton is reused directly — the original 120 min box assumes writing from scratch |
| 8. Lint + rubric | 45 min | ~5 min | ~3 min | ~3 min | ~3 min | Fully automated checks; fast in all four runs |
| 9. Delivery pack | 30 min | not applicable (proof-run, no client) | not applicable | not applicable | not applicable | Not exercised by any scoped run — still use the original 30 min box until measured |

**Total measured, excluding bug-fix time:** run #1 ≈ 140 min, run #2 ≈ 68
min, run #3 ≈ 91 min, run #4 ≈ 74 min (runs #3-#4's totals include some
bug-diagnosis time that couldn't be cleanly separated from "measured" work,
unlike runs #1-#2 where it was tracked separately — treat these as
directionally comparable, not precise). **The real pattern across four runs:
speed compounds only within a filer shape the toolkit has already been
tested against, and different scripts stabilize at different rates.**
`scripts/exhibits.py` found bugs in runs #1, #2, and #3, then zero in run
#4 — a real signal it's stabilizing. `scripts/financials.py` found bugs in
runs #1, #3, and #4 (not #2) — its bug rate is not obviously declining yet,
because each new bug has been a genuinely different failure mode (YTD/
quarterly conflation → cross-tag fp mismatch → silent short-series gap),
not a repeat of a prior one. Stages 3, 6, and 7 (extraction, exhibits,
drafting) remain the real cost centers on average, but stage 2 (numeric
pull) is not reliably fast — it's fast only when the filer doesn't expose a
new edge case.

**Full engagement estimate:** for a real 30-row evidence index and all 5
exhibits (including peer comparison, which requires collecting a second
company's data, and guidance-vs-actual, which requires locating numeric
guidance — neither was exercised in any scoped run), budget meaningfully
more than the measured times above. The original 8.5-hour total remains a
reasonable planning estimate until a full (not scoped) engagement has
actually been timed.

**On running further speed runs:** the bug-discovery rate across four runs
(3, 1, 3, 1) is not a clean downward trend, but run #4 being the first
zero-bug run for `exhibits.py` specifically is a reasonable signal that
script has reached a stable baseline. Two filer shapes remain genuinely
untested: a bank/insurer (a fundamentally different statement structure —
no "gross profit"/"cost of revenue" concept, net interest income and
provision-for-credit-losses lines instead) and a small-cap filer with
sparse/missing XBRL tags (the "tag not present" fallback path in `series()`
has never actually been exercised — every company tested so far had every
requested tag available). Absent a specific reason to keep hardening
further, a fifth run has diminishing expected value relative to actually
using the toolkit for outreach and a first real client engagement, per the
curriculum's Day 15+ sequencing — a decision explicitly made after run #4
rather than defaulted into.
