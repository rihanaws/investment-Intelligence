#!/usr/bin/env python3
"""Fail an outreach email that is not safe or not ready to send.

Outreach copy lives inside the same regulatory perimeter as the deliverables
(templates/prohibited-language.md), so this reuses lint_language.py's
PROHIBITED list rather than maintaining a second, drifting copy of it. On top
of that it enforces the send-readiness rules from
outreach/email-templates.md, which the deliverable linter has no reason to
know about:

  - unfilled {{merge_fields}} — worse in a live send than no send at all
  - unfilled [VERIFY] / [EXAMPLE] markers carried over from target-list.csv
  - prospect-portfolio references ("your position in", "if you hold")
  - unearned superlatives about the service itself
  - first-touch word count over the 150-word limit

Word count is advisory-by-default because follow-ups and the templates file
itself are legitimately longer; pass --first-touch to enforce it.

Usage:
    python lint_outreach.py <draft.txt> [<draft2.txt> ...]
    python lint_outreach.py --first-touch <draft.txt>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_language import PROHIBITED  # noqa: E402  single source of truth

# Outreach-specific additions. These are phrases that are unremarkable in a
# report but are perimeter violations or credibility leaks in sales copy.
OUTREACH_PROHIBITED = [
    r"\byour (position|stake|exposure) in\b",
    r"\bif you (own|hold)\b",
    r"\byour portfolio\b",
    r"\bstocks? (you|your firm) (own|holds?)\b",
    # Unearned superlatives — the product is sold on verifiability, not adjectives.
    r"\bbest[- ]in[- ]class\b",
    r"\bcutting[- ]edge\b",
    r"\brevolutionary\b",
    r"\bgame[- ]chang(er|ing)\b",
    r"\bworld[- ]class\b",
    r"\bunparalleled\b",
    r"\bAI[- ]powered\b",
    # Overpromises about outcomes.
    r"\bwill (beat|outperform) the market\b",
    r"\balpha[- ]generating\b",
]

# Placeholders that must never survive into a live send.
UNFILLED = [
    (r"\{\{[a-z0-9_]+\}\}", "unfilled merge field"),
    (r"\[VERIFY[^\]]*\]", "unverified target-list value"),
    (r"\[EXAMPLE[^\]]*\]", "example placeholder"),
    (r"\[PREPARER\]|\[Preparer\]", "unfilled preparer name"),
]

FIRST_TOUCH_WORD_LIMIT = 150


def scan(path: Path, first_touch: bool = False) -> int:
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = 0

    # Emails are wrapped much harder than reports, so a prohibited phrase
    # routinely straddles a line break ("...has a price\ntarget that...").
    # lint_language.py scans line-by-line and would miss those, so match
    # against a newline-flattened copy and map offsets back to line numbers
    # for reporting. Confirmed against samples/sample_outreach_broken.txt,
    # where "price target" is split across lines 6-7 and was silently passing.
    flat = re.sub(r"\s+", " ", text)
    line_starts = []
    offset = 0
    for line in text.splitlines(keepends=True):
        line_starts.append(offset)
        offset += len(re.sub(r"\s+", " ", line))

    def line_of(pos: int) -> int:
        lo = 1
        for i, start in enumerate(line_starts, start=1):
            if start <= pos:
                lo = i
            else:
                break
        return lo

    for pattern in PROHIBITED + OUTREACH_PROHIBITED:
        for match in re.finditer(pattern, flat, flags=re.IGNORECASE):
            line_no = line_of(match.start())
            print(f"{path.name}:{line_no}: BLOCKED [{pattern}] -> {match.group(0)}")
            hits += 1

    for line_no, line in enumerate(text.splitlines(), start=1):
        for pattern, label in UNFILLED:
            for match in re.finditer(pattern, line):
                print(f"{path.name}:{line_no}: BLOCKED [{label}] -> {match.group(0)}")
                hits += 1

    if first_touch:
        # Signature lines are excluded from the count per prompt 06's rule 1;
        # the convention is that the signature follows the last blank line.
        body = text.rsplit("\n\n", 1)[0] if "\n\n" in text else text
        words = len(body.split())
        if words > FIRST_TOUCH_WORD_LIMIT:
            print(
                f"{path.name}: BLOCKED [word count] -> {words} words, "
                f"limit is {FIRST_TOUCH_WORD_LIMIT} excluding signature"
            )
            hits += 1

    return hits


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--first-touch"]
    first_touch = "--first-touch" in sys.argv
    if not args:
        sys.exit("usage: lint_outreach.py [--first-touch] <file1> [<file2> ...]")
    total = sum(scan(Path(p), first_touch=first_touch) for p in args)
    print(f"\n{total} blocked item(s).")
    raise SystemExit(1 if total else 0)
