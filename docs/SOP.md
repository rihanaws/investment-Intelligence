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

## Measured cycle times (after 2 practice runs)

Per Day 10 of the curriculum: rewrite the boxes from real measurement, not
feel. Two scoped proof-runs were completed against real SEC filings — Block,
Inc. (multi-segment fintech, July 2026) and Datadog, Inc. (single-segment
SaaS, July 2026, a different sector by design). Both runs were narrower than
a full client engagement (7-8 evidence rows instead of 30, 3 exhibits
instead of 5, no peer comparison or guidance section) — treat the measured
times below as a floor for a scoped brief, not a ceiling for a full deep-dive.

| Stage | Original box | Run #1 (Block) | Run #2 (Datadog) | Notes |
|---|---|---|---|---|
| 0. Intake | 30 min | ~10 min | ~2 min | Faster once the target is picked in advance |
| 1. Document acquisition | 45 min | ~25 min | ~4 min | Run #1 included discovering and fixing the iXBRL text-pollution bug (see CLAUDE.md); run #2 shows the real cost once that fix exists |
| 2. Numeric pull | 30 min | ~15 min | ~2 min | Run #1 included discovering and fixing the restatement false-positive bug; run #2 shows the real cost once fixed |
| 3. Extraction pass | 90 min | ~40 min | ~25 min | The most judgment-driven stage; compresses with familiarity but doesn't collapse to near-zero the way the scripted stages do |
| 4. Adversarial pass | 30 min | folded into stage 5 | folded into stage 5 | Neither scoped run used a separate second-model LLM call; a real engagement should still run it separately |
| 5. Verification gauntlet | 60 min | ~5 min | ~2 min | `verify_quotes.py` is fast once the extraction is done; this box was oversized for a scoped run, but a full 30-row evidence index will take longer |
| 6. Exhibits | 60 min | ~20 min (2 bugs found+fixed) | ~15 min (1 new bug found+fixed) | Bug-fixing time dominates on a new sector; expect this stage to stay closer to the original box until `exhibits.py` has been run against several more real companies |
| 7. Drafting | 120 min | ~20 min | ~15 min | Compresses fast once the report skeleton is reused directly — the original 120 min box assumes writing from scratch |
| 8. Lint + rubric | 45 min | ~5 min | ~3 min | Fully automated checks; fast in both runs |
| 9. Delivery pack | 30 min | not applicable (proof-run, no client) | not applicable | Not exercised by either scoped run — still use the original 30 min box until measured |

**Total measured, excluding bug-fix time:** run #1 ≈ 140 min, run #2 ≈ 68
min for a scoped brief (7-8 evidence rows, 3 exhibits). Roughly half the
time on the second run, in a different sector — most of the gain came from
already-working scripts and a known process, not company-specific
familiarity. Stages 3, 6, and 7 (extraction, exhibits, drafting) are the
real cost centers and don't compress toward zero the way the scripted
stages (1, 2, 5, 8) do.

**Full engagement estimate:** for a real 30-row evidence index and all 5
exhibits (including peer comparison, which requires collecting a second
company's data, and guidance-vs-actual, which requires locating numeric
guidance — neither was exercised in either scoped run), budget meaningfully
more than the measured times above. The original 8.5-hour total remains a
reasonable planning estimate until a full (not scoped) engagement has
actually been timed.
