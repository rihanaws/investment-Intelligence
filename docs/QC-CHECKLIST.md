# QC Checklist — Pre-Delivery Gate

Run this before any deliverable ships. Any failure blocks delivery.

- [ ] `python scripts/verify_quotes.py <extraction.json> <source_dir>` exits 0
- [ ] Numeric tie-out sheet complete — every figure in the deliverable traces
      to a filing figure or a `financials.py`-derived calculation
      (see `templates/tie-out-sheet.csv`)
- [ ] Interpretation red-team questions answered in writing
      (see `prompts/04-red-team-interpretation.md`)
- [ ] `python scripts/lint_language.py <draft files>` exits 0
- [ ] Five exhibits present, each with a finding-based title and a source-line caption
- [ ] Scope/method section complete, including AI-assisted-drafting disclosure
- [ ] Open-questions section present and substantive
- [ ] No section implies a recommendation, rating, or reference to the client's holdings
- [ ] Shipping rubric scored (`templates/shipping-rubric.md`) — 85+ required to ship
- [ ] Standing disclaimer present on the cover (`templates/standing-disclaimer.txt`)

If any box is unchecked: do not ship. Fix at the source, not by hand-editing
the draft.

## Pre-Send Gate — outreach emails

Separate gate, same principle. Run before any outreach email goes out.

- [ ] `python scripts/lint_outreach.py --first-touch <draft.txt>` exits 0
- [ ] Every `{{merge_field}}` filled; no `[VERIFY]`/`[EXAMPLE]` markers left
- [ ] Recipient email verified from a primary source (firm team page,
      publication about page) — never guessed from a name/domain pattern
- [ ] First sentence names something the prospect actually published
- [ ] Price stated explicitly
- [ ] Touch logged in `outreach/tracking-sheet.csv` **at send time**, not
      retroactively — `objection_type` is unrecoverable if not captured live
- [ ] This is touch 1, 2, or 3 for this contact in this cycle — never a 4th
