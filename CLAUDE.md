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

`was_restated` is keyed on `(start, end, fp)`, not just `(end, fp)` — this
matters because duration facts (revenue, income) are reported for multiple
overlapping spans (a 3-month quarterly figure AND a 6-month YTD figure can
share the same `end`/`fp`), and only the single-quarter span is kept
(filtered to ~80-100 day / ~350-380 day spans). If you see `was_restated`
flip to `True` for a suspiciously large fraction of rows after touching this
function, you've likely reintroduced the YTD/quarterly conflation bug —
verify by comparing `start` dates for the flagged rows before assuming it's
a real restatement. Confirmed against Block, Inc.'s real XBRL data: the
fixed logic correctly flagged exactly one genuine restatement (Q1 FY2023 net
income: -$16.8M as originally filed vs. $98.3M as the later-filed
comparative) instead of nearly every row.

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
between the two dollar amounts) — all three were real bugs caught and fixed
across two live runs, so don't regress them. `segment-revenue`'s x-axis
preserves the input CSV's row order (first-seen order) rather than sorting
periods alphabetically — feed it chronologically ordered rows.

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
variance (missing tags, restatements, instant vs. duration facts) that
fixture data alone won't catch regressions. Three CIKs have already served
this purpose and are good defaults: `0000320193` (Apple — simple,
single-segment), `1512673` (Block, Inc. — multi-segment, category
relabeling across filings, a real historical restatement; the harder case),
and `1561550` (Datadog, Inc. — single reportable segment but a different
revenue-tag convention (`RevenueFromContractWithCustomerExcludingAssessedTax`
instead of `Revenues`), zero restatements — a useful contrast case for
confirming `was_restated` doesn't false-positive on a clean filer).

If you touch `scripts/exhibits.py`, test with a title/source string
containing at least two `$`-prefixed dollar amounts before considering the
change done — this is exactly the shape that triggered the mathtext bug
above and the sample-data fixtures don't happen to exercise it.

## Provenance

This toolkit was scaffolded from the *30-Day Research Desk* curriculum, then
validated end-to-end twice against real SEC filings (both July 2026, per the
curriculum's Day 9-10 "speed run in a different sector, then rewrite the SOP
from measurement"):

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

`docs/SOP.md` has been rewritten with measured cycle times from both runs
per the curriculum's instruction — see its "Measured cycle times" section.
Every fix and every timing figure in this file traces to one of these two
runs; none of it is speculative hardening.
