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
    # a given period actually differs across filings. Key on (start, end) —
    # NOT (start, end, fp) — because a filer's own fp label for an identical
    # (start, end) window can differ between tags (e.g. Chipotle tags
    # Revenues for 2024-04-01..2024-06-30 as fp="Q2" but NetIncomeLoss for the
    # SAME window as fp="Q3" in the same filing set). fp/fy/form describe how
    # the filer labeled the filing, not what period the fact covers — (start,
    # end) is the only reliable period identity. Keep the most recently filed
    # observation either way.
    period_key = ["start", "end"] if "start" in df.columns else ["end"]
    df = df.sort_values(["end", "filed"])
    distinct_vals = df.groupby(period_key)["val"].transform("nunique")
    df["was_restated"] = distinct_vals > 1
    df = df.drop_duplicates(subset=period_key, keep="last")

    cols = ["start", "end", "fy", "fp", "form", "val", "filed", "was_restated"]
    cols = [c for c in cols if c in df.columns]
    out = df[cols].copy()
    return out.rename(columns={"val": tag}).reset_index(drop=True)


def build(cik: str, tags: list[str]) -> pd.DataFrame:
    facts = fetch_company_facts(cik)
    entity_name = facts.get("entityName", "UNKNOWN")
    print(f"Entity: {entity_name}", file=sys.stderr)

    # Join across tags on (start, end) — the only period identity that's
    # stable across tags for this filer. A filer's own fy/fp/form/filed
    # labels for a given tag can legitimately differ from another tag's
    # labels for the identical (start, end) window (see the comment in
    # series() re: Chipotle: Revenues tags 2024-04-01..2024-06-30 as
    # fp="Q2" while NetIncomeLoss tags the SAME window as fp="Q3"). Display
    # metadata (fy/fp/form/filed) is taken from whichever requested tag
    # reports first, purely for readability — treat (start, end) as the
    # real period identity. was_restated stays per-tag (suffixed
    # "<tag>_was_restated") since restatement is a property of one series,
    # not of the period as a whole.
    meta_cols = ["fy", "fp", "form", "filed"]
    frames = []
    meta = None
    for tag in tags:
        frame = series(facts, tag)
        if frame.empty:
            continue
        keys = ["start", "end"] if "start" in frame.columns else ["end"]
        if meta is None:
            meta = frame[keys + meta_cols].set_index(keys)
        value_frame = frame[keys + [tag, "was_restated"]].set_index(keys)
        value_frame = value_frame.rename(columns={"was_restated": f"{tag}_was_restated"})
        frames.append(value_frame)

    if not frames:
        raise SystemExit("No requested tags available for this filer.")

    frames = [meta] + frames

    merged = pd.concat(frames, axis=1).reset_index().sort_values("end")
    merged.insert(0, "entity_name", entity_name)
    merged.insert(1, "cik", cik)
    result = merged.tail(PERIODS_TO_KEEP)

    if len(result) < PERIODS_TO_KEEP:
        print(
            f"WARNING: requested {PERIODS_TO_KEEP} periods but only {len(result)} are "
            "available in SEC XBRL company facts for the requested tags. This script "
            'only reads facts tagged under form "10-K"/"10-Q" — a filer that was a '
            "foreign private issuer (filing 40-F/20-F/6-K) for part of its reporting "
            "history will have NO XBRL facts here for those years, even though the "
            "company existed and filed with the SEC. Confirmed on Shopify Inc. "
            "(CIK 1594805): its SEC XBRL company facts only go back to FY2022 "
            "(as a comparative in its first domestic 10-K, filed 2025), even though "
            "Shopify filed 40-F annual reports back to 2016. Do not assume the period "
            "count returned here is the company's full reporting history — check "
            "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK="
            f"{cik}&type=10-K for the full filing history, and pull pre-domestic-filing "
            "figures directly from 40-F/20-F filings by hand if an engagement needs them.",
            file=sys.stderr,
        )

    return result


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
