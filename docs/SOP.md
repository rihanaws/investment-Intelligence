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

## Measured cycle times (after 3 practice runs)

Per Day 10 of the curriculum: rewrite the boxes from real measurement, not
feel. Three scoped proof-runs were completed against real SEC filings — Block,
Inc. (multi-segment fintech, July 2026), Datadog, Inc. (single-segment SaaS,
July 2026), and Chipotle Mexican Grill, Inc. (restaurant/consumer, July
2026) — a different sector each time by design. All three runs were narrower
than a full client engagement (7-8 evidence rows instead of 30, 2-3 exhibits
instead of 5, no peer comparison or guidance section) — treat the measured
times below as a floor for a scoped brief, not a ceiling for a full deep-dive.

| Stage | Original box | Run #1 (Block) | Run #2 (Datadog) | Run #3 (Chipotle) | Notes |
|---|---|---|---|---|---|
| 0. Intake | 30 min | ~10 min | ~2 min | ~2 min | Faster once the target is picked in advance |
| 1. Document acquisition | 45 min | ~25 min | ~4 min | ~4 min | Run #1 included discovering and fixing the iXBRL text-pollution bug (see CLAUDE.md); runs #2-#3 show the real cost once that fix exists — it held up on a third filer |
| 2. Numeric pull | 30 min | ~15 min | ~2 min | ~20 min (1 new bug found+fixed) | Run #3 found a NEW bug (cross-tag `fp` mismatch — see CLAUDE.md) despite the stage having been fast and clean on runs #1-#2; a new filer can still break this stage |
| 3. Extraction pass | 90 min | ~40 min | ~25 min | ~20 min | The most judgment-driven stage; compresses with familiarity and reused report structure, but doesn't collapse to near-zero |
| 4. Adversarial pass | 30 min | folded into stage 5 | folded into stage 5 | folded into stage 5 | None of the three scoped runs used a separate second-model LLM call; a real engagement should still run it separately |
| 5. Verification gauntlet | 60 min | ~5 min | ~2 min | ~2 min | `verify_quotes.py` is fast once the extraction is done; this box was oversized for a scoped run, but a full 30-row evidence index will take longer |
| 6. Exhibits | 60 min | ~20 min (2 bugs found+fixed) | ~15 min (1 new bug found+fixed) | ~25 min (2 new bugs found+fixed) | Every run so far has found at least one new exhibits.py bug on a new filer/data shape — do not assume this stage is "done" being hardened |
| 7. Drafting | 120 min | ~20 min | ~15 min | ~15 min | Compresses fast once the report skeleton is reused directly — the original 120 min box assumes writing from scratch |
| 8. Lint + rubric | 45 min | ~5 min | ~3 min | ~3 min | Fully automated checks; fast in all three runs |
| 9. Delivery pack | 30 min | not applicable (proof-run, no client) | not applicable | not applicable | Not exercised by any scoped run — still use the original 30 min box until measured |

**Total measured, excluding bug-fix time:** run #1 ≈ 140 min, run #2 ≈ 68
min, run #3 ≈ 91 min (not directly comparable to run #2 — run #3's total
includes real bug-diagnosis time in stages 2 and 6 that couldn't be cleanly
separated from the "measured" work, unlike runs #1-#2 where bug-fix time was
tracked separately). **The real pattern across three runs: speed compounds
only within a filer shape the toolkit has already been tested against.**
Run #2 was fast because it hit no new bugs. Run #3 was slower again — not
because the SOP regressed, but because a new filer surfaced new bugs in
stages 2 and 6 specifically. Stages 3, 6, and 7 (extraction, exhibits,
drafting) remain the real cost centers; stage 2 (numeric pull), previously
assumed fully scripted and fast, is not immune to new-filer surprises
either.

**Full engagement estimate:** for a real 30-row evidence index and all 5
exhibits (including peer comparison, which requires collecting a second
company's data, and guidance-vs-actual, which requires locating numeric
guidance — neither was exercised in any scoped run), budget meaningfully
more than the measured times above. The original 8.5-hour total remains a
reasonable planning estimate until a full (not scoped) engagement has
actually been timed.

**On running further speed runs:** don't treat 3 runs as sufficient
validation to stop. Each new sector/filer has so far found at least one new
bug (3 in run #1, 1 in run #2, 3 in run #3) — there's no evidence yet that
this rate is declining. A fourth run in a genuinely different filer shape
(e.g. a foreign private issuer with 20-F instead of 10-K, a bank/insurance
filer with a very different statement structure, or a smaller-cap filer
with sparser XBRL tagging) is the natural next test.
