#!/usr/bin/env python
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "matplotlib",
#     "pyqt6",
#     "pandas",
#     "numpy",
# ]
# ///
import argparse
import json

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd

from helpers import format_table_label_compact, get_rg_size

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("file", help="JSON file with benchmark results")
parser.add_argument("--lang", help="benchmark language")
parser.add_argument("--title", help="Plot Title")
parser.add_argument("-o", "--output", help="Save image to the given filename.")

args = parser.parse_args()

with open(args.file, encoding="utf-8") as f:
    results = json.load(f)["results"]

match args.lang:
    case "python":
        results = list(filter(lambda x: "python" in x["command"], results))
        lang_label = "Python"
    case "rust":
        results = list(filter(lambda x: "rust" in x["command"], results))
        lang_label = "Rust"
    case _:
        lang_label = "All Languages"

df = pd.json_normalize(results)
unique_tables = df["parameters.table"].unique()
unique_queries = df["parameters.query"].unique()

unique_tables = sorted(unique_tables, key=lambda x: (get_rg_size(x), x))
unique_queries = sorted(unique_queries)

fig, ax = plt.subplots(figsize=(14, 8))

colors = {
    "BATCH": "#2E86AB",
    "FORMULA": "#A23B72",
    "CHEMSYS": "#F18F01",
}

n_tables = len(unique_tables)
n_queries = len(unique_queries)
group_width = 0.8
box_width = group_width / (n_queries + 0.5)

legend_handles = []
legend_labels = []

for i, query in enumerate(unique_queries):
    query_data = df[df["parameters.query"] == query]

    plot_data = []
    plot_positions = []

    for j, table in enumerate(unique_tables):
        table_query_data = query_data[query_data["parameters.table"] == table]
        if not table_query_data.empty:
            times = table_query_data["times"].iloc[0]
            plot_data.append(times)
            pos = j + (i - (n_queries - 1) / 2) * box_width
            plot_positions.append(pos)

    if plot_data:
        bp = ax.boxplot(
            plot_data,
            positions=plot_positions,
            widths=box_width * 0.8,
            patch_artist=True,
            notch=False,
            showfliers=True,
            flierprops=dict(
                marker="o", markerfacecolor="gray", markersize=4, alpha=0.5
            ),
            medianprops=dict(color="black", linewidth=2),
            boxprops=dict(facecolor=colors.get(query, "#888888"), alpha=0.7),
            whiskerprops=dict(linewidth=1.5),
            capprops=dict(linewidth=1.5),
        )

        if bp["boxes"]:
            legend_handles.append(bp["boxes"][0])
            legend_labels.append(query)

ax.set_xlabel("Table Configuration", fontsize=12, fontweight="bold")
ax.set_ylabel("Runtime (seconds)", fontsize=12, fontweight="bold")

formatted_labels = []
label_colors = []
for table in unique_tables:
    label, color = format_table_label_compact(table)
    formatted_labels.append(label)
    label_colors.append(color)

ax.set_xticks(range(n_tables))
ax.set_xticklabels(formatted_labels, fontsize=8, ha="center", linespacing=1.5)

for tick, color in zip(ax.xaxis.get_ticklabels(), label_colors):
    tick.set_color(color)
    tick.set_weight("bold")


ax.tick_params(axis="x", which="major", length=0)
ax.xaxis.set_minor_locator(ticker.FixedLocator(np.arange(n_tables + 1) - 0.5))
ax.xaxis.grid(True, which="minor", linestyle="-", alpha=0.8)
ax.yaxis.grid(True, linestyle="--", alpha=0.3)
ax.set_axisbelow(True)

if legend_handles:
    ax.legend(
        legend_handles,
        legend_labels,
        title="Query Type",
        loc="upper left",
        framealpha=0.9,
        fontsize=10,
    )

if args.title:
    title = args.title
else:
    title = (
        f"Delta Table Benchmark Results: Query vs. Table Optimization - {lang_label}"
    )
ax.set_title(title, fontsize=14, fontweight="bold", pad=20)

ax.text(
    0.1,
    0.98,
    "Runs per test: 10",
    transform=ax.transAxes,
    fontsize=9,
    verticalalignment="top",
    bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5),
)


label_info = (
    "Label Format:\n"
    "Line 1: Z-Order (B=batch_id, CS=chemsys, FP=formula_pretty)\n"
    "Line 2: Row Group Size (∞=unlimited)\n"
    "Line 3: Max File Size"
)

ax.text(
    0.98,
    0.90,
    label_info,
    transform=ax.transAxes,
    fontsize=8,
    verticalalignment="bottom",
    horizontalalignment="right",
    bbox=dict(boxstyle="round", facecolor="white", alpha=0.8, edgecolor="gray"),
    weight="bold",
)

plt.tight_layout()
ax.set_facecolor("#f8f9fa")
fig.patch.set_facecolor("white")

if args.output:
    plt.savefig(args.output, dpi=150, bbox_inches="tight")
    print(f"Plot saved to {args.output}")
else:
    plt.show()
