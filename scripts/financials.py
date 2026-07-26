#!/usr/bin/env python3
"""Fetch and normalize a company's reported financial series from SEC XBRL company facts.

Usage: python financials.py 0000320193 Revenues GrossProfit --out aapl.csv
"""
from __future__ import annotations

import argparse
import sys
import time

import pandas as pd
import requests

USER_AGENT = "ResearchDesk research@yourdomain.com"  # required by SEC; replace with your own contact
BASE_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
MIN_INTERVAL_S = 0.15  # stay well under SEC's published request-rate guidance
PERIODS_TO_KEEP = 12


def normalize_cik(raw_cik: str) -> str:
    """Zero-pad a CIK to the 10 digits the SEC API requires."""
    digits = "".join(ch for ch in raw_cik if ch.isdigit())
    if not digits:
        raise SystemExit(f"Invalid CIK: {raw_cik!r}")
    return digits.zfill(10)


def fetch_company_facts(cik: str) -> dict:
    time.sleep(MIN_INTERVAL_S)
    resp = requests.get(
        BASE_URL.format(cik=cik),
        headers={"User-Agent": USER_AGENT},
        timeout=30,
    )
    if resp.status_code == 404:
        raise SystemExit(f"CIK {cik} not found at SEC (404). Check the CIK.")
    resp.raise_for_status()
    return resp.json()


def series(facts: dict, tag: str, unit: str = "USD") -> pd.DataFrame:
    """Extract one us-gaap tag as a tidy frame, keeping only the latest filing per period."""
    node = facts.get("facts", {}).get("us-gaap", {}).get(tag)
    if node is None:
        print(f"WARN: tag {tag!r} not present for this filer", file=sys.stderr)
        return pd.DataFrame()

    rows = node.get("units", {}).get(unit, [])
    if not rows:
        print(f"WARN: no {unit} observations for tag {tag!r}", file=sys.stderr)
        return pd.DataFrame()

    df = pd.DataFrame(rows)
    df = df[df["form"].isin(["10-K", "10-Q"])].copy()
    if df.empty:
        return df

    df["end"] = pd.to_datetime(df["end"])
    df["filed"] = pd.to_datetime(df["filed"])

    if "start" in df.columns:
        df["start"] = pd.to_datetime(df["start"])
        # Duration facts (revenue, income, etc.) are reported for multiple
        # spans in the same filing — e.g. a 3-month quarterly figure AND a
        # 6-month YTD figure can share the same (end, fp). Restrict to the
        # single-quarter span (~80-100 days) so we don't compare a YTD value
        # against a quarterly value and mistake the difference for a
        # restatement. FY/10-K annual figures have no "start" collision risk
        # in the same way but are still ~350-380 days, which the filter keeps.
        span_days = (df["end"] - df["start"]).dt.days
        df = df[span_days.between(80, 100) | span_days.between(350, 380)]
    if df.empty:
        return df

    # A period can legitimately appear in multiple filings (e.g. a prior-year
    # comparative repeated in each subsequent 10-K) with the SAME value — that
    # is not a restatement. Only flag was_restated when the reported value for
    # a given period actually differs across filings. Key on (start, end, fp)
    # so quarterly and YTD spans of the same tag are never conflated. Keep the
    # most recently filed observation either way.
    period_key = ["start", "end", "fp"] if "start" in df.columns else ["end", "fp"]
    df = df.sort_values(["end", "filed"])
    distinct_vals = df.groupby(period_key)["val"].transform("nunique")
    df["was_restated"] = distinct_vals > 1
    df = df.drop_duplicates(subset=period_key, keep="last")

    out = df[["end", "fy", "fp", "form", "val", "filed", "was_restated"]].copy()
    return out.rename(columns={"val": tag}).reset_index(drop=True)


def build(cik: str, tags: list[str]) -> pd.DataFrame:
    facts = fetch_company_facts(cik)
    entity_name = facts.get("entityName", "UNKNOWN")
    print(f"Entity: {entity_name}", file=sys.stderr)

    frames = []
    for tag in tags:
        frame = series(facts, tag)
        if not frame.empty:
            frames.append(frame.set_index(["end", "fy", "fp", "form"]))

    if not frames:
        raise SystemExit("No requested tags available for this filer.")

    merged = pd.concat(frames, axis=1).reset_index().sort_values("end")
    merged.insert(0, "entity_name", entity_name)
    merged.insert(1, "cik", cik)
    return merged.tail(PERIODS_TO_KEEP)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Fetch and normalize SEC XBRL company facts.")
    ap.add_argument("cik", help="Company CIK, with or without leading zeros")
    ap.add_argument("tags", nargs="+", help="One or more us-gaap XBRL tags, e.g. Revenues Assets")
    ap.add_argument("--out", default="financials.csv")
    ap.add_argument("--periods", type=int, default=PERIODS_TO_KEEP)
    args = ap.parse_args()

    PERIODS_TO_KEEP = args.periods
    cik = normalize_cik(args.cik)
    frame = build(cik, args.tags)
    frame.to_csv(args.out, index=False)
    print(frame.to_string(index=False))
    print(f"\nWrote {len(frame)} rows to {args.out}", file=sys.stderr)
