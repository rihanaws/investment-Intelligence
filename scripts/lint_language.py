#!/usr/bin/env python3
"""Fail a draft that contains advisory or unsupported language.

Scans one or more text files for the prohibited phrases defined in
templates/prohibited-language.md (kept in sync with the PROHIBITED list
below). Any match blocks shipping — a machine enforcing the day-1 perimeter
is more reliable than judgment at hour seven of a delivery.

Matching is done against a newline-flattened copy of the text, so a phrase
that straddles a line break ("...set a price\ntarget of...") is still caught;
see find_prohibited() for why that matters.

Usage: python lint_language.py <file1> [<file2> ...]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PROHIBITED = [
    r"\bwe recommend\b",
    r"\byou should (buy|sell|hold)\b",
    r"\bprice target\b",
    r"\battractive entry\b",
    r"\bbelongs in your portfolio\b",
    r"\byour holdings\b",
    r"\brisk[- ]adjusted for your (situation|objectives|portfolio)\b",
    r"\bgiven your (situation|objectives|portfolio|holdings)\b",
    r"\bguarantee(d|s)?\b",
    r"\brisk[- ]free\b",
    r"\bsure thing\b",
    r"\bwe advise\b",
    r"\bour advice\b",
    r"\bstrong buy\b",
    r"\bstrong sell\b",
    r"\bbuy rating\b",
    r"\bsell rating\b",
    r"\bexclusive (information|access)\b",
    r"\bnon-public information\b",
]


def find_prohibited(text: str, patterns: list[str]) -> list[tuple[int, str, str]]:
    """Find prohibited phrases, including ones split across a line break.

    Returns (line_no, pattern, matched_text) tuples.

    A naive line-by-line scan silently misses any phrase that straddles a
    newline — and both report drafts and outreach emails are wrapped, so
    "price target" landing as "...set a price\ntarget of $X" reads as clean
    to a per-line regex. That is the worst possible failure mode for a
    shipping gate: it passes the exact phrase it exists to block.

    So match against a whitespace-flattened copy, then map each match's
    offset back to a line number for reporting. The flattening is
    whitespace-only, so it cannot create a match that isn't really there —
    it only closes the gap where a real one was being split in two.

    Confirmed against samples/sample_outreach_broken.txt, where "price
    target" is split across lines 6-7 and passed under the old per-line scan.
    """
    flat = re.sub(r"\s+", " ", text)

    # Cumulative length of each line *after* the same flattening, so offsets
    # into `flat` line up with the original line boundaries.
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

    found = []
    for pattern in patterns:
        for match in re.finditer(pattern, flat, flags=re.IGNORECASE):
            found.append((line_of(match.start()), pattern, match.group(0)))
    return found


def scan(path: Path) -> int:
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = find_prohibited(text, PROHIBITED)
    for line_no, pattern, matched in hits:
        print(f"{path.name}:{line_no}: BLOCKED [{pattern}] -> {matched}")
    return len(hits)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: lint_language.py <file1> [<file2> ...]")
    total = sum(scan(Path(p)) for p in sys.argv[1:])
    print(f"\n{total} blocked phrase(s).")
    raise SystemExit(1 if total else 0)
