# Prohibited-Language List

Keep this list in sync with `scripts/lint_language.py` — that script is the
enforced source of truth; this file is the human-readable reference.

Literal strings and phrase families that must never appear in a deliverable:

- "we recommend"
- "you should buy" / "you should sell" / "you should hold"
- "attractive entry point"
- "this belongs in your portfolio"
- "our price target"
- "risk-adjusted for your situation"
- "given your holdings" / "given your situation" / "given your objectives" / "given your portfolio"
- "guaranteed" / "guarantee(s)"
- "risk-free"
- "sure thing"
- "we advise" / "our advice"
- "strong buy" / "strong sell"
- "buy rating" / "sell rating"
- "exclusive information" / "exclusive access" / "non-public information"

Also prohibited, even without a fixed string match:

- Any performance promise.
- Any claim of exclusive or non-public information.
- Any statement of fact not verified to a primary source.
- Any price target framed as your view of what the client should do.
- Any reference to the client's portfolio, holdings, allocation, risk tolerance, or objectives.

**Why:** Section 206 of the Investment Advisers Act applies to all advisers —
registered, exempt, or unregistered — regardless of location. See
`docs/../` (curriculum Day 1) for the full reasoning. This list is what makes
that reasoning enforceable rather than aspirational.
