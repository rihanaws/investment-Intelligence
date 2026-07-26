# Earnings-Call Language-Delta Prompt

Used to build the "prepared-remarks language delta" section of the 24-hour
Earnings Brief SKU.

```
You have two earnings call transcripts (prior quarter, current quarter) for
one company.

Identify up to 8 topics where management's PREPARED REMARKS language changed
materially. For each: topic | prior-quarter verbatim phrase | current-quarter
verbatim phrase | the change in one factual sentence (e.g. "confidence qualifier
added", "specific figure replaced with directional language", "timeline extended").

Rules:
- Both phrases must be verbatim. If you cannot quote both, exclude the topic.
- Describe the change factually. Do not characterize it as positive or negative.
- Do not speculate about motive.
- Output a table, then a list of topics you considered and excluded, with reasons.
```

"Do not characterize it as positive or negative" enforces the perimeter at
the prompt level — the cheapest place to prevent a violation.
