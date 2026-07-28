# CLAUDE.md

This file gives Claude Code (and any future session in this repo) the
context needed to run this toolkit correctly.

## Standing instruction: after every change

Whenever you make a change in this repo — code, docs, templates, prompts,
anything — before considering the task done:

1. **Update this file (`CLAUDE.md`)** to reflect what changed: new scripts
   or CLIs, new bugs found and fixed, new conventions, new tested CIKs/test
   cases, anything a future session would otherwise have to rediscover.
   Follow the existing pattern in this file — state what changed, why it
   matters, and how to verify/reproduce it (see the Provenance section and
   the per-script notes above for the expected level of detail).
2. **Commit all changes**, including the CLAUDE.md update itself, with a
   commit message describing what was done.
3. **Push** to `origin main`.

Do this for every substantive change, not just large ones — a one-line fix
to `scripts/exhibits.py` still gets a CLAUDE.md note, a commit, and a push.
The point is that this repo's history and CLAUDE.md should never drift out
of sync with each other. If a push is blocked (e.g. GitHub email-privacy
rejection, merge conflict), stop and surface it rather than silently
skipping the push — see the git-identity fix documented in this repo's
commit history if the email-privacy rejection recurs (repo-local
`user.email` set to the GitHub noreply address).

`engagements/` work (real company runs) is the one exception — those stay
local and gitignored per the convention below; only the toolkit itself
(scripts, templates, prompts, docs, CLAUDE.md) gets committed and pushed.

## What this project is

A local production toolkit for fixed-scope, impersonal, factual equity
research reports, built from the *30-Day Research Desk* curriculum. It is
**scripts + templates + prompts**, not an app — there is no server, no
database, no LLM API orchestration. `scripts/` holds five CLI tools (four
report-production, one outreach). The AI-drafting steps (extraction,
adversarial pass, red-team, drafting) are run manually by a human in their
own ChatGPT/Claude/Gemini/NotebookLM session, using the files in `prompts/`
as copy-paste inputs.

Do not build a pipeline that calls LLM APIs to automate report drafting —
that is explicitly out of scope. The five scripts in `scripts/` are the only
executable automation in this repo, and each does one narrow, verifiable
thing. This applies to outreach too: `prompts/06-outreach-personalization.md`
is a copy-paste prompt for a human's own LLM session, exactly like prompts
01-05, and no script in this repo invents prospect names, emails, or hooks.

As of the curriculum's Day 15/18 milestones, the repo also holds the
business-development infrastructure that sits downstream of the toolkit
(`outreach/`, `landing/`) — not more production tooling, but the assets
needed to actually sell what the toolkit produces. Four proof-of-run
engagements against real SEC filings (see Provenance below) validated the
toolkit itself before this shift; don't restart hardening work here without
a specific reason (see `docs/SOP.md`'s note on diminishing returns from
further speed runs).

## Hard rule: the perimeter

Every deliverable this toolkit produces must stay inside the regulatory
perimeter defined in `templates/scope-sheet.md`,
`templates/prohibited-language.md`, and `templates/standing-disclaimer.txt`:

- Factual, sourced research only — never a recommendation, rating, or price
  target.
- Never reference a client's portfolio, holdings, allocation, or objectives.
- Every numeric claim and every quoted fact must trace to a cited primary
  source.

When editing templates or writing new report content in this repo, run
`scripts/lint_language.py` against report/draft files (not against contract
templates like `engagement-letter.md`, which legitimately discuss these
terms in negation — e.g. "no price target") before considering the content
done.

**The perimeter covers outreach copy, not just deliverables.** A
recommendation, rating, price target, or holdings reference in a sales email
is the same regulatory problem as one in a report — and to a
compliance-literate RIA principal it is a louder signal, because it says the
preparer doesn't understand the line they're selling adherence to. Run
`scripts/lint_outreach.py` on any drafted outreach email before sending.

## Repo layout

```text
scripts/     Five CLI tools — see "Running the scripts" below
templates/   Report skeleton, disclaimers, engagement letter, SKU sheet,
             rubric, evidence index/tie-out CSVs, invoice
prompts/     Exact LLM prompts for each production stage (01-05) plus
             Tier-A outreach personalization (06) — paste into an LLM UI by
             hand, do not wire these into API calls
docs/        SOP.md (time-boxed production stages), QC-CHECKLIST.md,
             reference/tag-map.md (XBRL tag notes, append as you learn them)
sample-data/ Illustrative fixture CSVs (NOT real filings) so exhibits.py
             runs out of the box
samples/     Fixtures for testing verify_quotes.py (valid + deliberately
             broken extraction JSON)
outreach/    Day 15/19 target list + touch-tracking sheet + Day 16/17 email
             templates (see its own README) — committed, NOT gitignored,
             since it's business infrastructure, not per-company work
             product. NOTE: contains real named individuals (public
             newsletter writers) pulled via web search; emails are
             deliberately left [VERIFY] rather than guessed — see
             outreach/README.md before sending anything.
landing/     Day 18 public landing page (self-contained static HTML, no
             build step, no external dependencies) — committed, not
             gitignored, since it's a reusable business asset like
             templates/. The contact form POSTs to Formspree; the endpoint
             ID is still the `FORM_ID` placeholder, and the form
             deliberately refuses to submit (pointing at the mailto:
             fallback) until it's replaced. See landing/README.md before
             publishing live.
```

`engagements/` (per-company work product: raw filings, converted text,
extraction JSON, evidence index, exhibits, drafted report) is gitignored in
full — see `.gitignore`. It is created locally as needed and never committed;
real client filings and drafts stay out of version control unless the user
explicitly says otherwise. The convention, established during the first real
end-to-end run (Block, Inc.), is:

```text
engagements/<company-slug>/
  raw/          downloaded .htm filings, straight from EDGAR
  txt/          cleaned plain-text conversions (see "Converting filings" below)
  data/         reshaped CSVs feeding financials.py / exhibits.py
  exhibits/     generated PNGs
  evidence-index.csv
  extraction.json
  spec-report-v0.md (or similar)
```

## Running the scripts

Set up once:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

`.venv/` is gitignored, so a fresh clone (or a machine where it was never
built) has no interpreter with `pandas`/`matplotlib` and `exhibits.py` fails
with `ModuleNotFoundError: No module named 'matplotlib'`. That is an
environment gap, not a code bug — build the venv and re-run.

**Two setup gotchas worth knowing:**

- **Don't rely on a bare `python3`.** If another project's venv is active,
  `which python3` can resolve outside this repo and the install lands in the
  wrong environment. Build with an explicit interpreter
  (`/opt/homebrew/bin/python3.13 -m venv .venv`) and invoke scripts as
  `.venv/bin/python scripts/<name>.py` when in doubt.
- **Avoid the newest Python for this venv.** The toolkit was built and
  verified on **Python 3.13**; 3.14 is the current Homebrew default but
  risks missing wheels for `pandas`/`numpy`/`matplotlib`, which would force
  slow source builds.

Verified working July 2026 on Python 3.13.13 with pandas 3.0.5, matplotlib
3.11.1, numpy 2.5.1, requests 2.34.2, beautifulsoup4 4.15.0, lxml 6.1.1 —
all five exhibits render correctly on that set, including the `$`-escaping
and waterfall-math regression cases. `requirements.txt` deliberately pins
floors (`>=`) rather than exact versions; the above is the combination
actually tested, not a constraint.

**financials.py** — fetch SEC XBRL company facts, normalize into a CSV.
The `USER_AGENT` constant at the top of the file is set to a real
name/email (the SEC requires a descriptive User-Agent and will 403/block
generic ones); confirmed accepted by `data.sec.gov` in July 2026. If you
fork this repo, replace it with your own contact — do not send requests
under someone else's identity.

```bash
python scripts/financials.py <CIK> <tag1> [<tag2> ...] --out out/company.csv
```

CIK can be entered with or without leading zeros. Tag names are XBRL
us-gaap tags (e.g. `Revenues`, `Assets`, `NetIncomeLoss`) — see
`docs/reference/tag-map.md` for known tag variants per concept, and add to
that file when you discover a new filer's quirk.

Two related but distinct fp/period bugs have been found and fixed in this
script — both matter, and both are easy to reintroduce if you "simplify"
the period-identity logic without understanding why it's shaped this way:

1. **`was_restated` false positives from YTD/quarterly conflation.**
   Duration facts (revenue, income) are reported for multiple overlapping
   spans (a 3-month quarterly figure AND a 6-month YTD figure can share the
   same `end`), so `series()` filters to single-quarter spans only (~80-100
   day / ~350-380 day windows) before doing anything else. Skipping this
   filter makes `was_restated` flip `True` for a huge fraction of rows
   because it's comparing a YTD value against a quarterly value and calling
   the difference a restatement. Confirmed against Block, Inc.'s real XBRL
   data: the fix correctly flagged exactly one genuine restatement (Q1
   FY2023 net income: -$16.8M as originally filed vs. $98.3M as the
   later-filed comparative) instead of nearly every row.
2. **Cross-tag join silently dropping data because of `fp` mismatches.**
   `series()`'s own dedup/restatement key is `(start, end)` — NOT `(start,
   end, fp)`. `fp` (the fiscal-period label, e.g. "Q2") is metadata about
   how the filer labeled a filing, not part of the period's identity, and a
   single filer can label the IDENTICAL `(start, end)` window with different
   `fp` values across different tags. Confirmed on Chipotle, Inc.: the
   `Revenues` tag reports 2024-04-01..2024-06-30 as `fp="Q2"`, while
   `NetIncomeLoss` reports the SAME window as `fp="Q3"`, in the same set of
   filings. `build()`'s cross-tag join is on `(start, end)` alone for the
   same reason — joining on `fp` too silently produced blank rows for any
   period where the tags disagreed on `fp` labeling (a real, previously
   shipped bug: several Chipotle rows had `Revenues` and
   `OperatingIncomeLoss` as `NaN` while `NetIncomeLoss` was populated, for
   what was actually the same reporting period). `fy`/`fp`/`form`/`filed`
   are still carried through as **display metadata** (taken from whichever
   requested tag reports first) — just never used as part of the join or
   dedup key. `was_restated` is tracked **per tag**, suffixed
   `<tag>_was_restated` in the output CSV, since restatement is a property
   of one series' reported values, not of the period as a whole.

If you see `was_restated` flip `True` for a suspicious fraction of rows,
you've likely reintroduced bug #1 (verify by comparing `start` dates). If
you see `NaN` values appear for one tag while others are populated for what
looks like the same period, you've likely reintroduced bug #2 (verify by
comparing `fp` values for that `(start, end)` across the raw XBRL JSON for
each tag involved).

3. **Silent short series on foreign-private-issuer transitions.**
   `--periods N` can silently return fewer than N rows with no explanation,
   which previously looked identical to "this company just doesn't have N
   periods of history" — but there's a specific, common cause worth naming:
   a filer that was previously a foreign private issuer (filing
   40-F/20-F/6-K) has **no XBRL facts in `companyfacts` at all** for the
   years it filed under those forms, even if the company has operated and
   filed with the SEC for years or decades longer than the XBRL data
   suggests. Confirmed on Shopify Inc. (CIK 1594805): it filed 40-F annual
   reports for FY2021-FY2023, then switched to Form 10-K starting with
   FY2024 (its first domestic annual report); its XBRL company facts only
   go back to FY2022, captured solely as a prior-year comparative inside
   that first 10-K. `build()` now emits an explicit stderr warning whenever
   `len(result) < PERIODS_TO_KEEP`, naming this exact cause and pointing at
   the EDGAR filing-history browser as the way to check a filer's real
   history. This is a data-*completeness* issue, not a data-*correctness*
   one — every row the script does return is accurate — but a user who
   doesn't know to expect this gap could easily mistake a short XBRL series
   for a company's full reporting history.

**verify_quotes.py** — Tier-1 verification. Every `exact_quote` field in an
extraction JSON must exist verbatim (whitespace/unicode normalized) in a
`.txt` source document. Non-zero exit blocks shipping — never override this
by hand-patching the draft; fix the extraction and re-verify.

```bash
python scripts/verify_quotes.py <extraction.json> <source_dir>
```

This has been run against a real 10-K/10-Q corpus (Block, Inc., July 2026)
and correctly verified genuine quotes while catching a deliberately
fabricated one — trust it as production-ready.

### Converting filings to .txt

The SEC's modern 10-K/10-Q filings are inline XBRL (iXBRL) — the visible
prose is interleaved with a large hidden XBRL data island (`ix:header`) plus
hundreds of `display:none` elements carrying duplicate/hidden tagged facts.
A naive `BeautifulSoup(...).get_text()` pulls all of that in as if it were
readable prose, bloating the file and corrupting downstream `grep`/quote
matching. Always strip both before extracting text:

```python
import warnings
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
import re

soup = BeautifulSoup(html, "lxml")
for tag in soup(["script", "style"]):
    tag.decompose()
for tag in soup.find_all(re.compile(r"^ix:header$")):
    tag.decompose()
for tag in soup.find_all(style=lambda v: v and "display:none" in v.replace(" ", "").lower()):
    tag.decompose()
text = soup.get_text(separator=" ")
text = re.sub(r"[ \t]+", " ", text)
text = re.sub(r"\n\s*\n+", "\n\n", text)
```

Confirmed on Block, Inc.'s FY2025 10-K: this cut file size from ~600K to
~560K chars and removed ~1,500 hidden elements that were leaking into
grep/quote-matching results. Don't skip this step even if a naive
conversion "looks like it worked" — the pollution is invisible until you
search for something and get noise back.

There is no `pdftotext`/`lynx`/`w3m` dependency in this repo;
`beautifulsoup4` + `lxml` (in `requirements.txt`) is the tested path.

**lint_language.py** — regex scan for prohibited advisory phrases (mirrors
`templates/prohibited-language.md`). Run against report drafts before
delivery, not against templates that discuss these terms contractually.

```bash
python scripts/lint_language.py <file1> [<file2> ...]
```

**Line-wrap gap (found and fixed July 2026).** The original implementation
scanned line-by-line, which silently missed any prohibited phrase straddling
a newline — and every report draft is wrapped. A draft reading "...converged
around a price\ntarget of $95" passed the shipping gate cleanly. Matching now
happens inside `find_prohibited()`, against a **whitespace-flattened copy** of
the text, with match offsets mapped back to line numbers for reporting. The
flattening is whitespace-only, so it can't manufacture a match that isn't
really there — it only closes the gap where a real one was split in two.

Verify with `samples/sample_draft_wrapped_violation.md`, which wraps three
prohibited phrases across line breaks on purpose:

```bash
python scripts/lint_language.py samples/sample_draft_wrapped_violation.md
# expect exit 1 and exactly 3 findings: price target (L4), guarantee (L7),
# We recommend (L10). The old per-line scan found only 1 of the 3.
```

`find_prohibited(text, patterns)` is the shared entry point — `lint_outreach.py`
imports it (along with `PROHIBITED`) rather than duplicating the offset-mapping
logic, so the fix can't be half-applied to one linter and not the other. If you
"simplify" either script back to a per-line `re.search` loop, you reintroduce
this gap in both.

Note that `templates/scope-sheet.md` and `templates/sku-sheet.md` fail this
linter by design — they discuss the prohibited terms in negation ("No
recommendation, rating, or price target"). That is the documented reason to
run this against report drafts only, not contract templates.

**lint_outreach.py** — the outreach counterpart to `lint_language.py`. Run
against a drafted outreach email before sending; non-zero exit means do not
send.

```bash
python scripts/lint_outreach.py [--first-touch] <draft.txt> [<draft2.txt> ...]
```

It **imports `PROHIBITED` directly from `lint_language.py`** rather than
keeping a second copy — the two lists cannot drift, and adding a phrase to
`lint_language.py` automatically covers outreach. On top of that it enforces
send-readiness rules the deliverable linter has no reason to know about:
unfilled `{{merge_fields}}`, leftover `[VERIFY]`/`[EXAMPLE]` markers copied
out of `outreach/target-list.csv`, prospect-portfolio references, unearned
superlatives ("AI-powered", "best-in-class"), outcome overpromises, and —
with `--first-touch` — the 150-word limit from
`prompts/06-outreach-personalization.md` (signature excluded, taken as
everything after the last blank line).

It calls `find_prohibited()` from `lint_language.py` for the phrase matching
itself (see the line-wrap note in that script's section above) and adds only
the outreach-specific checks on top.

Test fixtures follow the `verify_quotes.py` convention — one clean, one
deliberately broken:

```bash
python scripts/lint_outreach.py --first-touch samples/sample_outreach_valid.txt   # expect exit 0
python scripts/lint_outreach.py --first-touch samples/sample_outreach_broken.txt  # expect exit 1, 13 findings
```

The broken fixture deliberately exercises all four categories at once
(unfilled merge fields, a `[VERIFY]` marker, a prospect-portfolio reference,
and several perimeter phrases including the line-wrapped one) — if a change
drops the count below 13, something stopped matching.

**exhibits.py** — generates the 5 canonical exhibits at 200dpi. Each
subcommand expects a specific input shape (see docstrings in the file);
`financials.py`'s raw tag/period output is NOT the same shape — reshaping
into segment/guidance/peer/risk-factor tables is a deliberate manual step,
not something to auto-derive.

```bash
python scripts/exhibits.py all --data-dir sample-data/ --out-dir out/exhibits/
python scripts/exhibits.py segment-revenue --in <reshaped.csv> --out out/01.png \
    --title "Finding: <specific, factual finding>" --source "Source: <filing citation>"
```

## Testing changes to the scripts

There's no test framework configured — verify manually using the bundled
fixtures:

```bash
python scripts/verify_quotes.py samples/sample_extraction_valid.json samples/   # expect exit 0
python scripts/verify_quotes.py samples/sample_extraction_broken.json samples/  # expect exit 1
python scripts/lint_language.py samples/sample_draft_wrapped_violation.md       # expect exit 1, 3 findings
python scripts/lint_outreach.py --first-touch samples/sample_outreach_valid.txt   # expect exit 0
python scripts/lint_outreach.py --first-touch samples/sample_outreach_broken.txt  # expect exit 1, 13 findings
python scripts/exhibits.py all --data-dir sample-data/ --out-dir /tmp/exhibits-test
```

The two linters share `find_prohibited()`, so run **both** fixture sets after
touching either script — a change to the matching logic in `lint_language.py`
silently changes `lint_outreach.py`'s behavior too.

If you touch `financials.py`, smoke-test it against a real CIK before
considering the change done — the XBRL response shape has enough real-world
variance (missing tags, restatements, instant vs. duration facts, per-tag
`fp`-label disagreement, and foreign-private-issuer transitions — see the
three bugs documented above) that fixture data alone won't catch
regressions. Five CIKs have already served this purpose and are good
defaults, each chosen because it broke something the others didn't:

- `0000320193` (Apple — simple, single-segment; the baseline case). **Do
  not request `Revenues` for Apple.** The tag is present in `companyfacts`,
  but its facts stop at 2018-09-29 — Apple moved to
  `RevenueFromContractWithCustomerExcludingAssessedTax` on ASC 606
  adoption. Requesting `Revenues` for recent periods returns a fully
  `NaN` revenue column *and* blank `fy`/`fp`/`form`/`filed`, because that
  display metadata is taken from the first requested tag, which has no
  rows in range. This looks alarmingly like the cross-tag join bug (#2
  below) but is not one — it's a stale-tag request, and the fix is to ask
  for the right tag. Confirmed July 2026: `Revenues` has 11 facts ending
  2018-09-29; the ASC 606 tag has 113 ending 2026-03-28. A tag being
  *present* is not evidence it's *current*; check the fact date range
  before concluding the script dropped data.
- `1512673` (Block, Inc. — multi-segment, category relabeling across
  filings, a real historical restatement)
- `1561550` (Datadog, Inc. — single reportable segment but a different
  revenue-tag convention (`RevenueFromContractWithCustomerExcludingAssessedTax`
  instead of `Revenues`), zero restatements — confirms `was_restated`
  doesn't false-positive on a clean filer)
- `1058090` (Chipotle Mexican Grill, Inc. — single segment, `Revenues` tag,
  zero restatements, but its `NetIncomeLoss` tag's `fp` label disagrees with
  its `Revenues`/`OperatingIncomeLoss` tags' `fp` label for the identical
  `(start, end)` window — this is the CIK that exposed the cross-tag join
  bug fixed above; run it whenever you touch `build()`'s join logic)
- `1594805` (Shopify Inc. — a real foreign private issuer that voluntarily
  files domestic 10-K/10-Q/8-K instead of 40-F/20-F/6-K, with a real
  FY2023→FY2024 transition from 40-F to 10-K in its filing history; its
  XBRL company facts only go back to FY2022 as a result — this is the CIK
  that exposed the silent-short-series gap fixed above; run it whenever you
  touch the `--periods` logic or anything that assumes a filer's XBRL
  history is complete)

If you touch `scripts/exhibits.py`:

- Test with a title/source string containing at least two `$`-prefixed
  dollar amounts (the mathtext-escaping bug's shape).
- Test `margin-bridge` with a starting total that's orders of magnitude
  larger than its delta rows, e.g. a multi-billion-dollar revenue bridge
  with ~$100M-scale deltas (the waterfall-cumulative bug's shape) — visually
  inspect the output PNG, don't just check the exit code, since this bug
  produced a valid-looking file with invisible/wrong bars.
- If reusing `segment-revenue` for non-revenue data, confirm `--ylabel` is
  passed and the rendered axis label is correct — don't rely on the default.

None of the sample/fixture data in `sample-data/` happens to exercise any
of these three shapes, which is exactly why they weren't caught until real
filings were run through the toolkit.

## Provenance

This toolkit was scaffolded from the *30-Day Research Desk* curriculum, then
validated end-to-end three times against real SEC filings (all July 2026,
per the curriculum's Day 9-10 "speed run in a different sector, then rewrite
the SOP from measurement" — extended here to three runs since run #3 still
found new bugs):

- **Run #1 — Block, Inc.** (multi-segment fintech). `engagements/block-inc/`
  locally (gitignored, not in this repo). Spec Report v0 scored 87/100.
  Surfaced and fixed: the iXBRL hidden-data pollution bug, the
  `was_restated` YTD/quarterly conflation bug, and the exhibits.py
  title-clipping/"nan"-rendering bugs.
- **Run #2 — Datadog, Inc.** (single-segment SaaS, deliberately different
  sector). `engagements/datadog/` locally (gitignored). Spec Report v0
  scored 88/100, produced in roughly half the wall-clock time of run #1.
  Confirmed run #1's fixes generalized to a new filer (no repeat bugs in
  filing conversion or restatement detection), and surfaced one new bug:
  the exhibits.py mathtext/`$`-escaping issue.
- **Run #3 — Chipotle Mexican Grill, Inc.** (restaurant/consumer, a third
  distinct sector). `engagements/chipotle/` locally (gitignored). Spec
  Report v0 scored 89/100 — the highest of the three, despite producing
  only 2 of 5 exhibits (this filer's single-segment structure and lack of
  numeric guidance left less to exhibit). This was the most consequential
  run for tooling correctness: it found the cross-tag `fp`-mismatch join
  bug in `financials.py` (arguably the most serious bug found across all
  three runs, since it silently produced blank data instead of an obviously
  wrong number) and two further bugs in `exhibits.py` (the margin-bridge
  waterfall math, and a hardcoded "Revenue ($M)" axis label on a
  restaurant-count chart). None of these three bugs were regressions from
  runs #1-#2's fixes — they were new failure modes this filer's data shape
  happened to expose.

- **Run #4 — Shopify Inc.** (e-commerce SaaS, and — deliberately — a real
  foreign private issuer). `engagements/shopify/` locally (gitignored). Spec
  Report v0 scored 89/100, tied with run #3 for the highest score despite
  the smallest exhibit count (2 of 5) of any run. This run specifically
  targeted the one code path no prior run had exercised:
  `financials.py`'s hardcoded `form.isin(["10-K", "10-Q"])` filter. It found
  and fixed the silent-short-series data-completeness gap documented above.
  Notably, this was the **first run to find zero new bugs in
  `scripts/exhibits.py`** — real evidence that the three fixes from runs
  #1-#3 have stabilized that script, not just patched around the three
  specific filers already tested.

`docs/SOP.md` has been rewritten with measured cycle times from all four
runs per the curriculum's instruction — see its "Measured cycle times"
section. Every fix and every timing figure in this file traces to one of
these four runs; none of it is speculative hardening. The pattern across
all four runs is that speed compounds only within a filer shape the toolkit
has already been tested against — a genuinely new filer shape should be
expected to surface something new. The bug-discovery rate across the four
runs (3, 1, 3, 1) is not a clean downward trend, but run #4 being the first
zero-bug run for `exhibits.py` specifically is a reasonable signal that the
core scripts are approaching a stable baseline against realistic US-filer
data, including the foreign-private-issuer edge case. Remaining untested
filer shapes as of this writing: a bank/insurer (fundamentally different
statement structure — no "gross profit"/"cost of revenue" concept), and a
small-cap filer with sparse or missing XBRL tags (the "tag not present"
fallback path in `series()` has never actually been exercised — every
company tested so far had every requested tag available).
