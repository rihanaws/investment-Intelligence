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
