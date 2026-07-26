# CLAUDE.md

This file gives Claude Code (and any future session in this repo) the
context needed to run this toolkit correctly.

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

```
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

```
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
empty values as "—" rather than the literal string "nan" — both were real
bugs caught and fixed during the first live run, so don't regress them.
`segment-revenue`'s x-axis preserves the input CSV's row order (first-seen
order) rather than sorting periods alphabetically — feed it chronologically
ordered rows.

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
fixture data alone won't catch regressions. Two CIKs have already served this
purpose and are good defaults: `0000320193` (Apple — simple, single-segment)
and `1512673` (Block, Inc. — multi-segment, category relabeling across
filings, a real historical restatement; the harder case).

## Provenance

This toolkit was scaffolded from the *30-Day Research Desk* curriculum, then
validated end-to-end against Block, Inc.'s real SEC filings (July 2026) —
see `engagements/block-inc/` locally (gitignored, not in this repo) for the
full proof-of-run artifacts: evidence index, extraction JSON, verification
output, generated exhibits, and a rubric-scored Spec Report v0 (87/100).
That run is what surfaced every fix described above; none of it was
speculative hardening.
