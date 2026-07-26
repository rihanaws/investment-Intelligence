#!/usr/bin/env python3
"""Fail a draft that contains advisory or unsupported language.

Scans one or more text files for the prohibited phrases defined in
templates/prohibited-language.md (kept in sync with the PROHIBITED list
below). Any match blocks shipping — a machine enforcing the day-1 perimeter
is more reliable than judgment at hour seven of a delivery.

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


def scan(path: Path) -> int:
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = 0
    for line_no, line in enumerate(text.splitlines(), start=1):
        for pattern in PROHIBITED:
            if re.search(pattern, line, flags=re.IGNORECASE):
                print(f"{path.name}:{line_no}: BLOCKED [{pattern}] -> {line.strip()[:120]}")
                hits += 1
    return hits


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: lint_language.py <file1> [<file2> ...]")
    total = sum(scan(Path(p)) for p in sys.argv[1:])
    print(f"\n{total} blocked phrase(s).")
    raise SystemExit(1 if total else 0)
