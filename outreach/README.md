# Outreach — Target List & Tracking Sheet

Day 15/19 deliverables from the curriculum: a 60-name target list with
per-row hooks, and a tracking sheet logging every touch. Not a CRM — a
spreadsheet is sufficient at this volume, per the curriculum.

## `target-list.csv`

One row per named individual (not per firm — a firm with three relevant
people is three rows).

| Column | Meaning |
|---|---|
| `firm` | Firm/publication name |
| `person` | Named individual — never send to a generic inbox |
| `title` | Their role (Principal, CIO, Editor, etc.) |
| `email` | Verified email — from the firm's own site/team page, not guessed |
| `source_of_email` | Where you found it (team page, LinkedIn, Substack about page) — so you can re-verify if a send bounces |
| `hook` | **Mandatory.** Specific to this person/firm: a piece they published, a sector they cover, a stated coverage gap. A row without a real hook produces a generic email that gets no reply — do not leave this blank or generic. |
| `evidence_url` | Direct link to the thing named in `hook` |
| `segment` | `RIA` or `Newsletter` (the two segments the curriculum recommends as primary/secondary — see Segment Selection below) |
| `tier` | `A` (top 20, gets a personalized email generated via `prompts/06-outreach-personalization.md`) or `B` (remaining 40, gets the `tier_b_template` in `email-templates.md`) |

**Filling this in is deliberately not automated.** Real prospecting —
finding actual people at actual firms, verifying their email, and finding a
genuine hook — is the load-bearing work in this phase of the business. No
script in this repo invents names or emails; that would violate the
evidence-based standard this whole toolkit exists to enforce, applied here
to prospects instead of filings.

## Segment selection

Per the curriculum's Day-15 assessment, the two viable starting segments:

- **RIAs who publish client-facing market commentary** — 16,544 SEC-registered
  firms, most under $500M AUM, with a documented time problem (staff comp
  ~68% of expenses). Best default for budget + willingness to buy research.
  Find via: SEC's Investment Adviser Public Disclosure (IAPD,
  adviserinfo.sec.gov) filtered by AUM and state; firms that publish
  commentary are findable by searching for "[RIA name] weekly commentary" or
  checking their site for a blog/insights section.
- **Finance newsletter operators** — fastest decision cycle (a single person
  decides), chronic production-capacity problem. Find via: Substack's
  finance/investing category, or a web search for active finance
  Substacks/newsletters covering individual companies.

Pick ONE as primary and run the full 60-name list against it before
splitting attention across both — the curriculum is explicit that running
multiple segments in parallel means you learn nothing from the response
data.

## Current state of `target-list.csv`

Seeded with 19 real, named finance-newsletter writers (Substack authors
covering individual-company equity research — pulled from
thescienceofhitting.com/recommendations, a live curated list, July 2026).
Every `person`/`firm`/`hook` is real and verifiable via the publication
itself. Every `email` is deliberately left `[VERIFY]` — finding and
confirming a real send-to address per person is manual work that has to
happen by visiting each Substack's About/Contact page (or LinkedIn), and
guessing at an email format would violate the same verified-primary-source
standard this toolkit applies to filings. Budget ~2-3 minutes per row to
fill in a real, verified email.

The RIA segment is not yet seeded with real names — RIA principal/CIO
contacts require pulling from SEC's Investment Adviser Public Disclosure
database (adviserinfo.sec.gov/IAPD) or firm team pages, which needs
per-firm manual verification in the same way. One `[EXAMPLE]` row is left
as a template. To reach 60 total, add ~20 more newsletter rows (there are
more names in the source list than were pulled here) and ~20-40 RIA rows.

## `email-templates.md`

The five message variants matching `tracking-sheet.csv`'s `variant` column:
`tier_b_template`, `follow_up_1`, `follow_up_2`, and `linkedin` are fixed
copy with `{{merge_field}}` slots; `tier_a_personalized` is generated
per-prospect via `prompts/06-outreach-personalization.md`.

**Before sending any drafted email, run the outreach linter:**

```bash
python scripts/lint_outreach.py --first-touch <draft.txt>
```

It enforces the same regulatory perimeter as the deliverables (it imports
`lint_language.py`'s prohibited list directly, so the two can't drift), plus
send-readiness rules specific to outreach: unfilled `{{merge_fields}}`,
leftover `[VERIFY]`/`[EXAMPLE]` markers from `target-list.csv`,
prospect-portfolio references, unearned superlatives, and the 150-word
first-touch limit. Non-zero exit means do not send.

## `tracking-sheet.csv`

One row per touch (not per prospect — a prospect who gets a follow-up gets
a second row).

| Column | Meaning |
|---|---|
| `firm`, `person` | Match `target-list.csv` |
| `variant` | `tier_a_personalized`, `tier_b_template`, `follow_up_1`, `follow_up_2`, `linkedin` |
| `date_sent` | — |
| `opened` | Y/N/unknown — only trackable if your email tool supports open tracking |
| `replied` | Y/N |
| `reply_sentiment` | `positive` / `neutral` / `negative` / `objection` |
| `objection_type` | The single highest-value field after 80 touches — see below |
| `next_action` | What you'll do next for this contact |
| `next_action_date` | When |

**`objection_type` is what tells you what's actually broken** after enough
volume: no opens → deliverability/subject line; opens but no replies → hook
isn't specific enough or offer isn't legible; replies but no calls → asking
for a call too early, offer the pilot directly instead; "not now" → wrong
segment or timing.

## Cadence

Three touches per contact, then stop: initial send, day+4 follow-up (a new,
specific observation — genuine value, no ask), day+9 follow-up ("closing
the loop" one-liner). Never a fourth touch to the same person in the same
cycle.

## Using with the toolkit

The `hook`/`evidence_url` fields on Tier-A prospects pair naturally with the
sample report: if a prospect covers a company you've already run through
this toolkit (see `engagements/`), lead with that specific report as the
attached sample rather than a generic one.
