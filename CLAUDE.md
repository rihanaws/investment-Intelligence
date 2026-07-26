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
database, no LLM API orchestration. The AI-drafting steps (extraction,
adversarial pass, red-team, drafting) are run manually by a human in their
own ChatGPT/Claude/Gemini/NotebookLM session, using the files in `prompts/`
as copy-paste inputs.

Do not build a pipeline that calls LLM APIs to automate report drafting —
that is explicitly out of scope. The four scripts in `scripts/` are the only
executable automation in this repo, and each does one narrow, verifiable
thing.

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

## Repo layout

```text
scripts/     Four CLI tools — see "Running the scripts" below
templates/   Report skeleton, disclaimers, engagement letter, SKU sheet,
             rubric, evidence index/tie-out CSVs, invoice
prompts/     Exact LLM prompts for each production stage — paste into an
             LLM UI by hand, do not wire these into API calls
docs/        SOP.md (time-boxed production stages), QC-CHECKLIST.md,
             reference/tag-map.md (XBRL tag notes, append as you learn them)
sample-data/ Illustrative fixture CSVs (NOT real filings) so exhibits.py
             runs out of the box
samples/     Fixtures for testing verify_quotes.py (valid + deliberately
             broken extraction JSON)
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

**financials.py** — fetch SEC XBRL company facts, normalize into a CSV.
Before running for real, edit the `USER_AGENT` constant at the top of the
file to a real name/email — the SEC requires a descriptive User-Agent and
will 403/block generic ones.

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

`--title` must always be a specific finding, never generic chart-content
text ("Segment Revenue" is wrong; state what the data shows). Long titles
wrap automatically; the risk-factor-delta table wraps cell text and renders
empty values as "—" rather than the literal string "nan"; titles/sources
containing a literal `$` are escaped before rendering so matplotlib doesn't
treat text between two `$` as mathtext (this was a real bug: a title like
"net income of +$107.7M was driven by $182.5M" silently lost the words
between the two dollar amounts). `segment-revenue`'s x-axis preserves the
input CSV's row order (first-seen order) rather than sorting periods
alphabetically — feed it chronologically ordered rows. `segment-revenue`
also accepts `--ylabel` (defaults to `"Revenue ($M)"`) since the function is
legitimately reusable for any stacked-category-over-time series, not only
revenue — pass a correct label when reusing it for something else (a
restaurant-count chart shipped with a "Revenue ($M)" axis label was a real
bug before this flag existed).

`margin-bridge` is a genuine waterfall: the FIRST row must be
`is_total=True` (the starting total), and delta rows walk forward from a
running cumulative that starts at that first total's value — NOT from zero.
A real, significant bug shipped in runs #1-#2 where the cumulative was
initialized to `0.0` instead of the starting total: on Datadog's small
numbers (tens of millions against a near-zero starting point) this looked
plausible by accident, but on Chipotle's revenue bridge (a ~$11.3B starting
total against ~$100-800M deltas) it drew every delta bar as an invisible
sliver near the x-axis, because the bars were being positioned relative to
zero instead of relative to the actual bridge level. Fixed; both runs'
charts were regenerated and are correct now. If you touch this function,
verify with a bridge where the starting total is orders of magnitude larger
than the deltas — that's the shape that exposes this class of bug and the
existing sample/fixture data doesn't happen to have it.

All of the above were real bugs caught and fixed across three live runs —
don't regress any of them.

## Before shipping any report

Walk `docs/QC-CHECKLIST.md` in full and score against
`templates/shipping-rubric.md` — 85/100 is the floor. `docs/SOP.md` has the
time-boxed 10-stage production sequence this checklist assumes.

## Testing changes to the scripts

There's no test framework configured — verify manually using the bundled
fixtures:

```bash
python scripts/verify_quotes.py samples/sample_extraction_valid.json samples/   # expect exit 0
python scripts/verify_quotes.py samples/sample_extraction_broken.json samples/  # expect exit 1
python scripts/exhibits.py all --data-dir sample-data/ --out-dir /tmp/exhibits-test
```

If you touch `financials.py`, smoke-test it against a real CIK before
considering the change done — the XBRL response shape has enough real-world
variance (missing tags, restatements, instant vs. duration facts, and
per-tag `fp`-label disagreement — see the two bugs documented above) that
fixture data alone won't catch regressions. Four CIKs have already served
this purpose and are good defaults, each chosen because it broke something
the others didn't:

- `0000320193` (Apple — simple, single-segment; the baseline case)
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

`docs/SOP.md` has been rewritten with measured cycle times from all three
runs per the curriculum's instruction — see its "Measured cycle times"
section. Every fix and every timing figure in this file traces to one of
these three runs; none of it is speculative hardening. The pattern across
all three runs is that speed compounds only within a filer shape the
toolkit has already been tested against — a genuinely new filer shape
should be expected to surface something new, and the toolkit should not be
treated as "done" being hardened after any fixed number of runs.
