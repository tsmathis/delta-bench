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

parser = argparse.ArgumentParser(
    description="Compare benchmark results between two systems"
)
parser.add_argument("file1", help="First JSON file")
parser.add_argument("file2", help="Second JSON file")
parser.add_argument("--lang", choices=["python", "rust"], help="Filter by language")
parser.add_argument("--title", help="Plot Title")
parser.add_argument("-o", "--output", help="Save image to the given filename.")
parser.add_argument("--label1", default="System 1", help="Label for first system")
parser.add_argument("--label2", default="System 2", help="Label for second system")

args = parser.parse_args()

# Load data from both files
with open(args.file1, encoding="utf-8") as f:
    results1 = json.load(f)["results"]

with open(args.file2, encoding="utf-8") as f:
    results2 = json.load(f)["results"]

# Extract system names from filenames if not provided
if args.label1 == "System 1":
    args.label1 = args.file1.split("/")[-1].split("-")[0]
if args.label2 == "System 2":
    args.label2 = args.file2.split("/")[-1].split("-")[0]

# Filter by language if specified
lang_label = ""
if args.lang:
    if args.lang == "python":
        results1 = list(filter(lambda x: "python" in x["command"], results1))
        results2 = list(filter(lambda x: "python" in x["command"], results2))
        lang_label = " (Python)"
    elif args.lang == "rust":
        results1 = list(filter(lambda x: "rust" in x["command"], results1))
        results2 = list(filter(lambda x: "rust" in x["command"], results2))
        lang_label = " (Rust)"

df_system1 = pd.json_normalize(results1)
df_system2 = pd.json_normalize(results2)

# Get unique values
unique_tables = sorted(
    set(df_system1["parameters.table"].unique())
    | set(df_system2["parameters.table"].unique()),
    key=lambda x: (get_rg_size(x), x),
)
unique_queries = sorted(
    set(df_system1["parameters.query"].unique())
    | set(df_system2["parameters.query"].unique())
)

n_tables = len(unique_tables)

# Create figure with 3 subplots (one per query)
fig, axes = plt.subplots(3, 1, figsize=(14, 12), sharex=True)
fig.suptitle(
    args.title or f"{args.label1} vs {args.label2} Performance Comparison{lang_label}",
    fontsize=16,
    fontweight="bold",
)

# Define colors for systems
system_colors = {
    args.label1: "#FF6B6B",  # Coral red
    args.label2: "#4ECDC4",  # Teal
}

# Process each query type
for ax_idx, query in enumerate(unique_queries):
    ax = axes[ax_idx]

    # Filter data for this query
    system1_query_data = df_system1[df_system1["parameters.query"] == query]
    system2_query_data = df_system2[df_system2["parameters.query"] == query]

    # Prepare data for plotting
    plot_data = []
    plot_positions = []
    plot_colors = []

    for i, table in enumerate(unique_tables):
        base_pos = i

        # System 1 data
        system1_table_data = system1_query_data[
            system1_query_data["parameters.table"] == table
        ]
        if not system1_table_data.empty:
            plot_data.append(system1_table_data["times"].iloc[0])
            plot_positions.append(base_pos - 0.2)
            plot_colors.append(system_colors[args.label1])

        # System 2 data
        system2_table_data = system2_query_data[
            system2_query_data["parameters.table"] == table
        ]
        if not system2_table_data.empty:
            plot_data.append(system2_table_data["times"].iloc[0])
            plot_positions.append(base_pos + 0.2)
            plot_colors.append(system_colors[args.label2])

    # Create box plots
    bp = ax.boxplot(
        plot_data,
        positions=plot_positions,
        widths=0.35,
        patch_artist=True,
        notch=False,
        showfliers=True,
        flierprops=dict(marker="o", markerfacecolor="gray", markersize=3, alpha=0.5),
        medianprops=dict(color="black", linewidth=2),
        whiskerprops=dict(linewidth=1.5),
        capprops=dict(linewidth=1.5),
    )

    # Color the boxes
    color_idx = 0
    for patch in bp["boxes"]:
        patch.set_facecolor(plot_colors[color_idx])
        patch.set_alpha(0.7)
        color_idx += 1

    # Customize subplot
    ax.set_ylabel("Runtime (seconds)", fontsize=11, fontweight="bold")
    ax.set_title(f"Query Type: {query}", fontsize=12, fontweight="bold", pad=10)

    # Add grid
    ax.xaxis.set_minor_locator(ticker.FixedLocator(np.arange(n_tables + 1) - 0.5))
    ax.tick_params(axis="x", which="major", length=0)
    ax.xaxis.grid(True, which="minor", linestyle="-", alpha=0.8)
    ax.yaxis.grid(True, linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    # Set background
    ax.set_facecolor("#f8f9fa")

    # Add legend only to first subplot
    if ax_idx == 0:
        from matplotlib.patches import Patch

        legend_elements = [
            Patch(facecolor=system_colors[args.label1], alpha=0.7, label=args.label1),
            Patch(facecolor=system_colors[args.label2], alpha=0.7, label=args.label2),
        ]
        ax.legend(
            handles=legend_elements, loc="upper left", framealpha=0.9, fontsize=10
        )

# Set x-axis labels on bottom subplot
ax = axes[-1]
ax.set_xlabel("Table Configuration", fontsize=12, fontweight="bold")

# Apply the compact labels with color coding
formatted_labels = []
label_colors = []
for table in unique_tables:
    label, color = format_table_label_compact(table)
    formatted_labels.append(label)
    label_colors.append(color)

ax.set_xticks(range(len(unique_tables)))
ax.set_xticklabels(formatted_labels, fontsize=8, ha="center", linespacing=1.5)

# Color code the labels
for tick, color in zip(ax.xaxis.get_ticklabels(), label_colors):
    tick.set_color(color)
    tick.set_weight("bold")

# Add label format explanation
label_info = (
    "Label Format:\n"
    "Line 1: Z-Order (B=batch_id, CS=chemsys, FP=formula_pretty)\n"
    "Line 2: Row Group Size (∞=unlimited)\n"
    "Line 3: Max File Size"
)

axes[-1].text(
    0.98,
    0.70,
    label_info,
    transform=axes[-1].transAxes,
    fontsize=8,
    verticalalignment="bottom",
    horizontalalignment="right",
    bbox=dict(boxstyle="round", facecolor="white", alpha=0.8, edgecolor="gray"),
    weight="bold",
)

# Add statistics box
n_tables = len(unique_tables)
stats_text = "Runs per test: 10"
if args.lang:
    stats_text += f"\nLanguage: {args.lang.capitalize()}"
axes[0].text(
    0.1,
    0.98,
    stats_text,
    transform=axes[0].transAxes,
    fontsize=9,
    verticalalignment="top",
    bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5),
)

# Adjust layout
plt.tight_layout()
fig.patch.set_facecolor("white")

if args.output:
    plt.savefig(args.output, dpi=150, bbox_inches="tight")
    print(f"Plot saved to {args.output}")
else:
    plt.show()
