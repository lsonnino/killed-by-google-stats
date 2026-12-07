#!/usr/bin/env python3
"""Histogram of how many days Google products lived before being killed.

Reads the CSV made by scrape_killedbygoogle.py and draws a stacked
histogram of lifespan (End date - Start date, in days), one color per Type.

Usage:
    python3 plot_lifespan_histogram.py [input.csv] [output.png] [--bin-days N]
"""
import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Fixed categorical order -> color follows the type, never its rank.
TYPE_COLORS = {
    "Service": "#257de0",   # blue
    "App": "#f47230",       # orange
    "Hardware": "#00b894",  # aqua
}
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?", default="killedbygoogle.csv")
    ap.add_argument("out", nargs="?", default="lifespan_histogram.png")
    ap.add_argument("--bin-days", type=int, default=180, help="bin width in days (default 180)")
    args = ap.parse_args()

    df = pd.read_csv(args.csv, parse_dates=["Start date", "End date"])
    df["Days"] = (df["End date"] - df["Start date"]).dt.days
    df = df[df["Days"] >= 0]

    types = [t for t in TYPE_COLORS if t in set(df["Type"])]
    types += sorted(set(df["Type"]) - set(types))  # any unexpected type goes last, in gray
    data = [df.loc[df["Type"] == t, "Days"].to_numpy() for t in types]
    colors = [TYPE_COLORS.get(t, "#9c9c9c") for t in types]
    labels = [
        f"{t}  (n={len(d)}, median {int(np.median(d)):,} days)" for t, d in zip(types, data)
    ]

    bins = np.arange(0, df["Days"].max() + args.bin_days, args.bin_days)

    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=150)
    ax.hist(
        data, bins=bins, stacked=True, color=colors, label=labels,
        edgecolor="white", linewidth=1.0,  # surface gap between stacked segments and bars
    )

    overall_median = df["Days"].median()
    ax.axvline(overall_median, color=TEXT_2, linewidth=1, linestyle="--")
    ax.annotate(
        f"Median: {int(overall_median):,} days (~{overall_median / 365.25:.1f} yrs)",
        xy=(overall_median, 1), xycoords=("data", "axes fraction"),
        xytext=(6, -12), textcoords="offset points", color=TEXT_2, fontsize=9,
    )

    ax.set_title(
        f"How long Google products live before being killed ({len(df)} products)",
        loc="left", color=TEXT, fontsize=13, pad=12,
    )
    ax.set_xlabel(f"Lifespan in days (bins of {args.bin_days} days)", color=TEXT_2)
    ax.set_ylabel("Number of products", color=TEXT_2)
    ax.set_xlim(0, bins[-1])
    ax.xaxis.set_major_locator(plt.MultipleLocator(1000 if bins[-1] > 4000 else 500))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{int(round(x)):,}"))
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd")
    ax.tick_params(colors=TEXT_2, length=0, labelsize=9)
    leg = ax.legend(frameon=False, fontsize=9, loc="upper right")
    for text in leg.get_texts():
        text.set_color(TEXT)

    fig.text(0.99, 0.01, "Source: killedbygoogle.com", ha="right", color=TEXT_2, fontsize=8)
    fig.tight_layout()
    fig.savefig(args.out, facecolor="white")
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
