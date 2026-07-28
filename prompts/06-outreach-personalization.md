# Prompt 06 — Tier-A Outreach Personalization

**Stage:** Outreach (curriculum Day 16-17). Run this per Tier-A prospect
only — Tier-B uses the fixed template in `outreach/email-templates.md`
verbatim with only the merge fields filled.

**How to use:** paste this whole file into an LLM UI, replacing the
bracketed inputs with the prospect's row from `outreach/target-list.csv`.
Do not wire this into an API call — same rule as prompts 01-05.

---

You are helping write a single cold outreach email from an independent
equity-research preparer to one named prospect. You are not writing
marketing copy.

## Inputs

- **Person:** [PERSON]
- **Firm/publication:** [FIRM]
- **Title:** [TITLE]
- **Segment:** [RIA | Newsletter]
- **Hook (from target list):** [HOOK]
- **Evidence URL:** [EVIDENCE_URL]
- **Specific piece of theirs I actually read:** [PASTE 2-4 SENTENCES OF
  THEIR OWN PUBLISHED WORK, OR THE HEADLINE + THESIS. If you cannot fill
  this in, stop — you have not done the prospecting work and the email
  will read as generic.]
- **Most relevant sample report:** [COMPANY NAME + one specific finding
  from it, e.g. "Block, Inc. — segment reporting was restructured between
  FY2024 and FY2025, which makes the reported segment growth rates
  non-comparable year over year"]

## Rules — non-negotiable

1. **Under 150 words**, excluding signature. Count them.
2. **The first sentence must reference something specific they published**,
   by name or by argument — not "I've been following your work."
3. **No recommendation, rating, price target, or opinion on any security**,
   including in the sample finding you cite. This is the same perimeter the
   deliverables live inside (`templates/prohibited-language.md`) — it
   applies to sales copy too, because a prospect who is compliance-literate
   will read a sloppy sales email as a signal about the product.
4. **Never reference the prospect's portfolio, holdings, or positions**,
   even speculatively ("your position in X", "if you own Y").
5. **One ask, and it is small.** Offer the sample report, or offer a
   fixed-scope paid pilot. Do not ask for a call in the first touch.
6. **No superlatives about the service** — no "best", "cutting-edge",
   "AI-powered", "revolutionary". State what it is and what it costs.
7. **Name the price.** Vagueness about price costs replies from buyers who
   are evaluating whether this is a $200 or $20,000 decision.
8. **Disclose AI-assisted drafting** if the email describes the production
   method at all — consistent with
   `templates/standing-disclaimer.txt`.

## Output

Produce exactly three things:

1. **Subject line** — under 55 characters, specific, no colon-clickbait.
2. **Body** — under 150 words, plain text, no markdown formatting, no
   bullet lists (bullets in a first-touch cold email read as a deck).
3. **A one-line self-check** stating the word count and confirming rules
   2, 3, 4, and 7 are satisfied — quote the specific sentence in your draft
   that satisfies rule 2, and the specific figure that satisfies rule 7.

If the "specific piece of theirs I actually read" input is empty or
generic, output only: `INSUFFICIENT PROSPECT RESEARCH — do not send.`
