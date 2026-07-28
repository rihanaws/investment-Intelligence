# Outreach Email Templates

The five message variants referenced by `tracking-sheet.csv`'s `variant`
column. Tier-A prospects get `tier_a_personalized` (generated per-prospect
via `prompts/06-outreach-personalization.md`); Tier-B gets
`tier_b_template` below with merge fields filled and nothing else changed.

Merge fields are `{{like_this}}`. **Every one must be filled before
sending** — an unfilled `{{}}` in a live send is worse than no send.
`scripts/lint_outreach.py` checks for both unfilled merge fields and
perimeter violations; run it on a drafted email file before sending.

## The perimeter applies to sales copy too

`templates/prohibited-language.md` governs these emails, not just the
deliverables. A recommendation, rating, or price target in a sales email is
the same regulatory problem as one in a report — and to a compliance-literate
RIA principal it is a louder signal, because it says the preparer does not
understand the line they are selling adherence to. Never reference a
prospect's holdings or portfolio, even as a hypothetical.

---

## `tier_b_template` — first touch

**Subject:** `Sourced filing research for {{firm}}`

```text
{{person}} — I read {{specific_piece}} and noticed {{specific_observation_from_it}}.

I produce fixed-scope equity research from primary filings: every numeric claim
and every quote traces to a cited SEC source, and quotes are verified verbatim
against the filing text before delivery. No recommendations, no ratings, no
price targets — factual extraction only.

A recent example: for {{sample_company}}, {{sample_finding}}.

An Earnings Brief (one company, one quarter, 3 pages) is {{brief_price}} and
turns around in 24 hours from transcript availability. I'll send the full
{{sample_company}} sample if useful — no call needed.

{{preparer_name}}
{{preparer_domain_email}}
```

Merge fields: `person`, `firm`, `specific_piece`,
`specific_observation_from_it`, `sample_company`, `sample_finding`,
`brief_price`, `preparer_name`, `preparer_domain_email`.

Note that even the "template" tier requires two genuinely prospect-specific
fields (`specific_piece`, `specific_observation_from_it`). That is
deliberate — a Tier-B email is a *shorter* research effort, not a zero
research effort. If you cannot fill those two fields, the prospect does not
belong on the list.

---

## `follow_up_1` — day +4

Sent only if no reply. **Carries a new, specific observation and makes no
ask.** The entire point of this touch is to demonstrate the product rather
than describe it.

**Subject:** reply in-thread to the first touch — do not start a new thread.

```text
{{person}} — one thing I noticed since I wrote, in case it's useful for
{{firm}}:

{{new_specific_observation}}

Source: {{primary_source_citation_with_url}}

No ask — just thought it was worth flagging.

{{preparer_name}}
```

Merge fields: `person`, `firm`, `new_specific_observation`,
`primary_source_citation_with_url`, `preparer_name`.

`new_specific_observation` must be a real, sourced finding you actually
derived — a segment-reporting change, a risk-factor delta, a
guidance-language shift. Fabricating or hand-waving here destroys exactly
the credibility this touch exists to build, and it is trivially checkable
by the recipient.

---

## `follow_up_2` — day +9

Sent only if no reply to either prior touch. Closes the loop. **This is the
last touch in the cycle — never a fourth.**

**Subject:** reply in-thread again.

```text
{{person}} — closing the loop on this. If sourced filing research is useful
for {{firm}} later, I'm at {{preparer_domain_email}}.

{{preparer_name}}
```

Merge fields: `person`, `firm`, `preparer_domain_email`, `preparer_name`.

---

## `linkedin` — alternate channel

Used when an email bounces or no address can be verified. LinkedIn's
connection-request note limit is short, so this is a single line.

```text
{{person}} — read {{specific_piece}}. I produce fixed-scope, primary-source
equity research (no ratings or targets); happy to send a sample if useful.
```

Merge fields: `person`, `specific_piece`.

---

## Sending discipline

- **Send from a real business domain**, not Gmail. This materially affects
  both deliverability and reply rate, and it is the cheapest credibility
  signal available.
- **One segment at a time.** Running RIA and Newsletter sends in parallel
  means the response data tells you nothing about either — see
  `README.md`'s segment-selection note.
- **Log every touch** in `tracking-sheet.csv` at send time, not
  retroactively. The `objection_type` field is the highest-value output of
  this whole phase and it is unrecoverable if not captured live.
- **Three touches, then stop.** A fourth touch in the same cycle converts a
  neutral non-response into a negative impression.
- **Never attach the sample unprompted** on a first touch — attachments hurt
  deliverability. Offer it; send it on reply.
