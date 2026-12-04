
"""
Chart 3 — Median closure time by complaint type and borough.

Uses the January 2025 NYC 311 analysis dataset.
Creates three horizontal dot plots:
1. Noise - Residential
2. Illegal Parking
3. HEAT/HOT WATER
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

project_dir = Path(__file__).resolve().parents[1]

csv_path = (
    project_dir
    / "data"
    / "processed"
    / "january_2025_analysis.csv"
)

if not csv_path.exists():
    raise FileNotFoundError(
        f"{csv_path} not found. "
        "Run python/12_build_analysis_dataset.py first."
    )

df = pd.read_csv(
    csv_path,
    dtype={"unique_key": "string"},
    low_memory=False
)

required_columns = {
    "borough",
    "complaint_type",
    "elapsed_hours",
    "duration_eligible"
}

missing_columns = required_columns - set(df.columns)

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")


# Keep records with usable closure times
eligible = (
    df["duration_eligible"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

duration = df.loc[eligible].copy()

duration["elapsed_hours"] = pd.to_numeric(
    duration["elapsed_hours"],
    errors="coerce"
)

duration = duration.dropna(subset=["elapsed_hours"])


# --------------------------------------------------
# 2. DEFINE CATEGORY AND BOROUGH ORDER
# --------------------------------------------------

CATEGORIES = [
    "Noise - Residential",
    "Illegal Parking",
    "HEAT/HOT WATER"
]

BOROUGHS = [
    "BRONX",
    "BROOKLYN",
    "MANHATTAN",
    "QUEENS",
    "STATEN ISLAND"
]


# --------------------------------------------------
# 3. CALCULATE MEDIANS AND SAMPLE SIZES
# --------------------------------------------------

summary = (
    duration.groupby(
        ["complaint_type", "borough"]
    )["elapsed_hours"]
    .agg(
        requests="count",
        median_hours="median"
    )
    .reset_index()
)

# Check that all category/borough combinations are present
expected_pairs = len(CATEGORIES) * len(BOROUGHS)

if len(summary) != expected_pairs:
    raise ValueError(
        f"Expected {expected_pairs} category/borough combinations, "
        f"but found {len(summary)}."
    )


# --------------------------------------------------
# 4. CREATE THREE HORIZONTAL DOT PLOTS
# --------------------------------------------------

fig, axes = plt.subplots(
    nrows=3,
    ncols=1,
    figsize=(10, 11)
)

y_positions = np.arange(len(BOROUGHS))

for ax, category in zip(axes, CATEGORIES):

    category_data = (
        summary[
            summary["complaint_type"].eq(category)
        ]
        .set_index("borough")
        .reindex(BOROUGHS)
    )

    medians = category_data["median_hours"].to_numpy()
    counts = category_data["requests"].to_numpy()

    # Plot one point for each borough
    ax.scatter(
        medians,
        y_positions,
        s=90,
        zorder=3
    )

    # Add the median value beside each point
    for y, median, count in zip(
        y_positions,
        medians,
        counts
    ):
        ax.annotate(
            f"{median:.2f} h",
            (median, y),
            xytext=(7, 0),
            textcoords="offset points",
            va="center",
            fontsize=9
        )

    # Borough labels
    ax.set_yticks(y_positions)
    ax.set_yticklabels([
        f"{borough.title()} (n={int(count):,})"
        for borough, count in zip(BOROUGHS, counts)
    ])

    ax.invert_yaxis()

    # Each category has its own horizontal scale
    maximum = np.max(medians)
    ax.set_xlim(0, maximum * 1.25)

    ax.set_title(
        category,
        loc="left",
        fontsize=12,
        fontweight="bold",
        pad=10
    )

    ax.set_xlabel("Median closure time (hours)")

    ax.grid(
        axis="x",
        linestyle="--",
        alpha=0.3
    )

    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# --------------------------------------------------
# 5. ADD OVERALL TITLE AND FOOTNOTE
# --------------------------------------------------

fig.suptitle(
    "Median closure time by complaint type and borough",
    fontsize=15,
    fontweight="bold",
    x=0.10,
    ha="left",
    y=0.99
)

fig.text(
    0.10,
    0.015,
    (
        f"January 2025 | Duration-eligible requests only "
        f"(n={len(duration):,}). "
        "Each panel uses its own horizontal scale."
    ),
    fontsize=9,
    color="0.4"
)

fig.tight_layout(
    rect=(0, 0.045, 1, 0.96)
)


# --------------------------------------------------
# 6. SAVE THE CHART
# --------------------------------------------------

figure_dir = project_dir / "findings" / "figures"
figure_dir.mkdir(parents=True, exist_ok=True)

output_path = (
    figure_dir
    / "03-closure-time-by-category-and-borough.png"
)

fig.savefig(
    output_path,
    dpi=200,
    bbox_inches="tight"
)

plt.close(fig)


# --------------------------------------------------
# 7. PRINT THE NUMBERS USED IN THE CHART
# --------------------------------------------------

print("\nMEDIAN CLOSURE TIME BY CATEGORY AND BOROUGH")
print("-------------------------------------------")

print(
    summary.to_string(
        index=False,
        float_format=lambda value: f"{value:,.2f}"
    )
)

print(f"\nChart saved to: {output_path}")
