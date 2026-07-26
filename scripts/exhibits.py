#!/usr/bin/env python3
"""Generate the five canonical research-desk exhibits at 200 dpi.

Chart discipline (enforced by finalize() below):
  - Finding-based titles: the caller supplies the title text, never
    auto-generated filler ("Segment Revenue" is wrong; "Segment B drove
    100% of the revenue decline since Q2 FY2024" is right).
  - Every exhibit carries a source-line caption.
  - No dual axes, no 3D, no decorative color: two colors plus grey.
  - Y-axis starts at zero for any bar chart of levels.
  - Readable in greyscale.

Usage:
    python exhibits.py segment-revenue --in financials.csv --out out/01.png \
        --title "Finding: ..." --source "Source: 10-Q Q3 FY2025"
    python exhibits.py all --data-dir sample-data/ --out-dir out/
"""
from __future__ import annotations

import argparse
from pathlib import Path

import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DPI = 200
COLOR_PRIMARY = "#1f4e79"
COLOR_SECONDARY = "#a6a6a6"
COLOR_ACCENT = "#c00000"
FIGSIZE = (10, 6)


def escape_mathtext(text: str) -> str:
    """Escape literal '$' so matplotlib doesn't treat dollar amounts as mathtext.

    Titles and captions in this domain routinely contain dollar figures
    (e.g. "+$107.7M"); matplotlib's default mathtext parser treats text
    between a pair of unescaped '$' as an inline math expression and
    silently mangles everything inside it (spaces vanish, words run
    together). Escaping every '$' avoids that regardless of how many
    dollar signs appear in the string.
    """
    return text.replace("$", r"\$")


def finalize(fig, ax, title: str, source: str, out_path: Path, y_starts_at_zero: bool = False) -> None:
    wrapped_title = "\n".join(textwrap.wrap(escape_mathtext(title), width=70))
    ax.set_title(wrapped_title, fontsize=13, fontweight="bold", loc="left")
    if y_starts_at_zero:
        _, top = ax.get_ylim()
        ax.set_ylim(0, top)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.text(0.01, 0.01, escape_mathtext(source), fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=DPI)
    plt.close(fig)
    print(f"Wrote {out_path}")


def exhibit_segment_revenue(df: pd.DataFrame, title: str, source: str, out_path: Path, ylabel: str = "Revenue ($M)") -> None:
    """Stacked bar: a value by category over periods. Expects columns:
    period, segment, revenue — despite the column/function names, this works
    for any stacked-category-over-time series (e.g. restaurant counts), not
    only revenue; pass --ylabel to correct the axis label when reusing it
    for non-revenue data (a mislabeled "Revenue ($M)" axis on a restaurant-
    count chart was a real bug found during speed run #3)."""
    period_order = list(dict.fromkeys(df["period"]))  # preserve first-seen (source) order
    pivot = df.pivot_table(index="period", columns="segment", values="revenue", aggfunc="sum").fillna(0)
    pivot = pivot.reindex(period_order)
    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = [COLOR_PRIMARY, COLOR_SECONDARY, COLOR_ACCENT]
    pivot.plot(kind="bar", stacked=True, ax=ax, color=colors[: len(pivot.columns)])
    ax.set_ylabel(ylabel)
    ax.legend(frameon=False)
    finalize(fig, ax, title, source, out_path, y_starts_at_zero=True)


def exhibit_margin_bridge(df: pd.DataFrame, title: str, source: str, out_path: Path) -> None:
    """Waterfall bridge from a starting total to an ending total, via named
    delta components. Expects columns: label, value, is_total (bool); the
    FIRST row must be is_total=True (the starting total) and delta rows walk
    forward from it — this also works for a dollar-revenue bridge, not only
    a percentage-point margin bridge, despite the "Margin (pp)" y-axis label
    (label is domain-specific; override by editing this function if your
    bridge isn't a margin).

    A running "cumulative" is the current bridge level: it starts at the
    first total's value (NOT zero — a bug fixed after speed run #3 drew every
    delta bar from zero instead of from the prior total, making a
    multi-billion-dollar starting total swallow every delta bar into an
    invisible sliver near the x-axis) and each delta bar is drawn from the
    current cumulative to the next. An is_total row (other than the first)
    draws as a full bar from zero, for a visual "landing point" check against
    the running cumulative — they should match; if they don't, the deltas
    don't sum to the stated ending total and the input data is wrong."""
    fig, ax = plt.subplots(figsize=FIGSIZE)
    cumulative = None
    for _, row in df.iterrows():
        is_total = bool(row["is_total"])
        if is_total and cumulative is None:
            # starting total: full bar from zero, and the bridge begins here
            ax.bar(row["label"], row["value"], bottom=0.0, color=COLOR_SECONDARY)
            cumulative = row["value"]
            continue
        if is_total:
            # ending (or intermediate) total: full bar from zero as a landing-point check
            ax.bar(row["label"], row["value"], bottom=0.0, color=COLOR_SECONDARY)
            cumulative = row["value"]
            continue
        base = min(cumulative, cumulative + row["value"])
        ax.bar(row["label"], abs(row["value"]), bottom=base, color=COLOR_PRIMARY)
        cumulative += row["value"]
    ax.set_ylabel("Margin (pp)")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    finalize(fig, ax, title, source, out_path, y_starts_at_zero=False)


def exhibit_guidance_vs_actual(df: pd.DataFrame, title: str, source: str, out_path: Path) -> None:
    """Scatter of guided vs. actual with a y=x reference line.

    Expects columns: period, metric, guided_value, actual_value."""
    fig, ax = plt.subplots(figsize=FIGSIZE)
    beat = df["actual_value"] >= df["guided_value"]
    ax.scatter(df.loc[beat, "guided_value"], df.loc[beat, "actual_value"],
               color=COLOR_PRIMARY, label="Met or beat", zorder=3)
    ax.scatter(df.loc[~beat, "guided_value"], df.loc[~beat, "actual_value"],
               color=COLOR_ACCENT, label="Missed", zorder=3)
    lo = min(df["guided_value"].min(), df["actual_value"].min())
    hi = max(df["guided_value"].max(), df["actual_value"].max())
    ax.plot([lo, hi], [lo, hi], linestyle="--", color=COLOR_SECONDARY, zorder=1)
    ax.set_xlabel("Guided value")
    ax.set_ylabel("Actual value")
    ax.legend(frameon=False)
    finalize(fig, ax, title, source, out_path, y_starts_at_zero=False)


def exhibit_risk_factor_delta(df: pd.DataFrame, title: str, source: str, out_path: Path) -> None:
    """Verbatim before/after risk-factor table rendered as an image, not a chart.

    Expects columns: risk_factor, prior_language, current_language, change_type."""
    cols = ["risk_factor", "prior_language", "current_language", "change_type"]
    wrap_widths = [24, 40, 40, 24]

    def cell_text(value, width):
        if pd.isna(value) or value == "":
            return "—"  # em dash for not-applicable/empty, never the literal "nan"
        return "\n".join(textwrap.wrap(str(value), width=width)) or "—"

    wrapped_rows = [
        [cell_text(row[c], w) for c, w in zip(cols, wrap_widths)]
        for _, row in df[cols].iterrows()
    ]
    # size the figure to the tallest wrapped cell in each row so nothing overflows
    row_lines = [max(cell.count("\n") + 1 for cell in row) for row in wrapped_rows]
    fig_height = 1.2 + sum(0.35 * lines + 0.25 for lines in row_lines)

    fig, ax = plt.subplots(figsize=(13, fig_height))
    ax.axis("off")
    tbl = ax.table(
        cellText=wrapped_rows,
        colLabels=["Risk Factor", "Prior Language", "Current Language", "Change"],
        loc="center",
        cellLoc="left",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    for (row, _col), cell in tbl.get_celld().items():
        cell.PAD = 0.02
        if row == 0:
            cell.set_facecolor(COLOR_PRIMARY)
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#f2f2f2" if row % 2 == 0 else "white")
            n_lines = row_lines[row - 1]
            cell.set_height(0.35 * n_lines / fig_height + 0.25 / fig_height)
    finalize(fig, ax, title, source, out_path, y_starts_at_zero=False)


def exhibit_peer_comparison(df: pd.DataFrame, title: str, source: str, out_path: Path) -> None:
    """Horizontal bar comparing the subject company to disclosed peers.

    Expects columns: company, value, is_subject (bool)."""
    fig, ax = plt.subplots(figsize=FIGSIZE)
    colors = [COLOR_PRIMARY if s else COLOR_SECONDARY for s in df["is_subject"]]
    ax.barh(df["company"], df["value"], color=colors)
    ax.set_xlabel("Value")
    finalize(fig, ax, title, source, out_path, y_starts_at_zero=True)


REGISTRY = {
    "segment-revenue": exhibit_segment_revenue,
    "margin-bridge": exhibit_margin_bridge,
    "guidance-vs-actual": exhibit_guidance_vs_actual,
    "risk-factor-delta": exhibit_risk_factor_delta,
    "peer-comparison": exhibit_peer_comparison,
}

DEFAULT_FILENAMES = {
    "segment-revenue": "01_segment_revenue.png",
    "margin-bridge": "02_margin_bridge.png",
    "guidance-vs-actual": "03_guidance_vs_actual.png",
    "risk-factor-delta": "04_risk_factor_delta.png",
    "peer-comparison": "05_peer_comparison.png",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate research-desk chart exhibits.")
    sub = parser.add_subparsers(dest="command", required=True)

    for name in REGISTRY:
        p = sub.add_parser(name)
        p.add_argument("--in", dest="input_csv", type=Path, required=True)
        p.add_argument("--out", dest="output_png", type=Path, required=True)
        p.add_argument("--title", required=True, help="Finding-based title, e.g. 'Finding: ...'")
        p.add_argument("--source", required=True, help="Source-line caption, e.g. 'Source: 10-K FY2025'")
        if name == "segment-revenue":
            p.add_argument("--ylabel", default="Revenue ($M)",
                            help="Y-axis label; override when reusing this chart for non-revenue data (e.g. 'Restaurant Count')")

    p_all = sub.add_parser("all", help="Generate all five exhibits from sample data")
    p_all.add_argument("--data-dir", type=Path, default=Path("sample-data"))
    p_all.add_argument("--out-dir", type=Path, default=Path("out"))

    args = parser.parse_args()

    if args.command == "all":
        mapping = {
            "segment-revenue": ("sample_financials.csv", "Finding: illustrative segment revenue trend (sample data)"),
            "margin-bridge": ("sample_margin_bridge.csv", "Finding: illustrative margin drivers (sample data)"),
            "guidance-vs-actual": ("sample_guidance.csv", "Finding: illustrative guidance track record (sample data)"),
            "risk-factor-delta": ("sample_riskfactors.csv", "Finding: illustrative risk-factor changes (sample data)"),
            "peer-comparison": ("sample_peers.csv", "Finding: illustrative peer positioning (sample data)"),
        }
        for name, (filename, title) in mapping.items():
            in_csv = args.data_dir / filename
            df = pd.read_csv(in_csv)
            out_path = args.out_dir / DEFAULT_FILENAMES[name]
            REGISTRY[name](df, title, f"Source: {filename} (sample data, not a real filing)", out_path)
        return

    df = pd.read_csv(args.input_csv)
    if args.command == "segment-revenue":
        REGISTRY[args.command](df, args.title, args.source, args.output_png, ylabel=args.ylabel)
    else:
        REGISTRY[args.command](df, args.title, args.source, args.output_png)


if __name__ == "__main__":
    main()
