#!/usr/bin/env python3
"""Verify that every extracted quote exists verbatim in its source document.

Tier-1 of the verification gauntlet: a mechanical, scriptable check that every
"exact_quote" field in an extraction JSON appears, word-for-word (after
whitespace/unicode normalization), in at least one .txt source document.

Usage: python verify_quotes.py <extraction.json> <source_dir>

Exits 0 if every quote is found. Exits 1 if any quote is missing — the
deliverable does not ship on a non-zero exit, no exceptions.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path


def normalize(text: str) -> str:
    """Collapse whitespace and unify quote/dash/unicode characters for robust matching."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("’", "'").replace("‘", "'")
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("—", "-").replace("–", "-")
    text = text.replace(" ", " ")
    return re.sub(r"\s+", " ", text).strip().lower()


def load_sources(source_dir: Path) -> dict[str, str]:
    files = sorted(source_dir.rglob("*.txt"))
    if not files:
        sys.exit(f"No .txt sources found in {source_dir}")
    return {str(p): normalize(p.read_text(encoding="utf-8", errors="replace")) for p in files}


def find_exact_quotes(obj, path="root"):
    """Recursively yield (json_path, quote) for every value under a key named 'exact_quote'."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            new_path = f"{path}.{key}"
            if key == "exact_quote" and isinstance(value, str):
                yield (new_path, value)
            else:
                yield from find_exact_quotes(value, new_path)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from find_exact_quotes(item, f"{path}[{i}]")


def verify(extraction_path: Path, source_dir: Path) -> int:
    sources = load_sources(source_dir)
    records = json.loads(extraction_path.read_text(encoding="utf-8"))
    quotes = list(find_exact_quotes(records))

    if not quotes:
        print("WARNING: no exact_quote fields found in extraction JSON.", file=sys.stderr)

    failures = 0
    for json_path, quote in quotes:
        needle = normalize(quote)
        if not needle:
            print(f"FAIL {json_path}: empty quote")
            failures += 1
            continue
        if not any(needle in hay for hay in sources.values()):
            preview = quote[:120] + ("..." if len(quote) > 120 else "")
            print(f"FAIL {json_path}: quote not found in any source -> {preview!r}")
            failures += 1

    print(f"\nChecked {len(quotes)} exact_quote field(s): {len(quotes) - failures} verified, {failures} failed.")
    return failures


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: verify_quotes.py <extraction.json> <source_dir>")
    raise SystemExit(1 if verify(Path(sys.argv[1]), Path(sys.argv[2])) else 0)
