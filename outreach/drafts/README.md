# Tier-A First-Touch Drafts

Seven personalized first-touch emails, one per Tier-A prospect in
`../target-list.csv`. Generated per `prompts/06-outreach-personalization.md`.

## Status: NOT SENDABLE YET — one field per email is deliberately blank

Every draft opens with `{{specific_piece_and_observation}}` and every one
currently fails `lint_outreach.py` on exactly that field. **That is the
intended state, not an oversight.**

Rule 2 of prompt 06 requires the first sentence to reference something the
prospect actually published, and the prompt is explicit that if you cannot
fill that in, you should stop — the email will read as generic. The `hook`
column in `target-list.csv` holds *category* descriptions ("writes about
quality businesses with durable moats"), not specific pieces, and five of
the seven rows point `evidence_url` at `substack.com/investing-and-business`
— a category page, not the publication.

Inventing a plausible-sounding article title would be fabrication: the
precise failure this toolkit exists to prevent, applied to prospects instead
of filings. So the drafts are complete except for that sentence, which
requires ~10 minutes per prospect of actually reading their recent work.

### Filling it

Replace `{{specific_piece_and_observation}}` with one or two sentences
naming a specific piece and what it argued, in your own words. Good:

> your November piece on why reinvestment rates matter more than reported
> margins stuck with me — particularly the point that segment tables show
> the shift before the consolidated statement does.

Bad (generic, will not earn a reply): "I've been enjoying your work" /
"I'm a longtime reader."

Then re-run the gate:

```bash
python scripts/lint_outreach.py --first-touch outreach/drafts/01-todd-wenning.txt
```

Exit 0 means sendable. Non-zero means do not send.

## Word budget

The 150-word limit (signature excluded) is enforced by
`lint_outreach.py --first-touch`. Bodies are sized so a normal opener fits:

| Draft | Body words | Opener budget |
|---|---|---|
| 01 Wenning | 103 | ~47 |
| 02 Mead | 106 | ~44 |
| 03 Clapham | 102 | ~48 |
| 04 Fritzell | 115 | ~35 |
| 05 Schafer | 112 | ~38 |
| 06 Leandro | 106 | ~44 |
| 07 Morris | 106 | ~44 |

Verified: all seven pass with a 26-word opener; 04 and 05 need an opener
under ~35 words. If yours runs long, cut from the method paragraph — not
from the sourced finding, which is what differentiates the email.

## Which sample each email cites

Every factual claim comes from a real proof-run evidence index in
`engagements/` (gitignored). None are invented. Matched to each prospect's
stated focus:

| Draft | Sample | Why this one |
|---|---|---|
| 01 Wenning | Block FY2025 | Headline flat vs. underlying divergence — fits moat/quality thesis-testing |
| 02 Mead | Chipotle FY2025 | Revenue up, comps down; the bridge quantifies it |
| 03 Clapham | Datadog FY2025 | Margin compression detail; verification method is the pitch for a citable buyer |
| 04 Fritzell | Shopify FPI | Cross-border 40-F→10-K trap, directly relevant to Asia coverage |
| 05 Schafer | Block FY2025 | Segment restructuring — his hook names segment-level work |
| 06 Leandro | Datadog FY2025 | Turnaround speed, for a high-frequency publisher |
| 07 Morris | Chipotle FY2025 | Lightest ask; his row notes referral potential |

Re-verify any figure against `engagements/<company>/evidence-index.csv`
before sending if it's been a while — filings get amended.

## Before sending

1. Fill `{{specific_piece_and_observation}}` (above).
2. Fill in a real, verified email address in `target-list.csv` — every row
   is still `[VERIFY]`. Check the publication's about/contact page; do not
   guess a format.
3. Confirm the landing page form actually delivers (see
   `../../landing/README.md`) — a reply that vanishes is worse than no send.
4. `lint_outreach.py --first-touch` exits 0.
5. Log the touch in `../tracking-sheet.csv` **at send time**.
6. Send from a business domain, not Gmail.

Three touches per contact, then stop. Follow-up copy is in
`../email-templates.md`.
