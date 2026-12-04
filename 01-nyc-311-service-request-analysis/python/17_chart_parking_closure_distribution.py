
"""
Chart 5 — Illegal Parking closure-time distribution by borough.

Uses the January 2025 NYC 311 analysis dataset.
Creates a horizontal box plot and saves it to findings/figures/.
Individual outlier markers are hidden, but observations are retained.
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


# --------------------------------------------------
# 2. FILTER ELIGIBLE ILLEGAL PARKING REQUESTS
# --------------------------------------------------

eligible = (
    df["duration_eligible"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

parking = df[
    eligible
    & df["complaint_type"].eq("Illegal Parking")
].copy()

parking["elapsed_hours"] = pd.to_numeric(
    parking["elapsed_hours"],
    errors="coerce"
)

parking = parking.dropna(subset=["elapsed_hours"])


BOROUGHS = [
    "BRONX",
    "BROOKLYN",
    "MANHATTAN",
    "QUEENS",
    "STATEN ISLAND"
]


# --------------------------------------------------
# 3. PREPARE DATA FOR THE BOXPLOT
# --------------------------------------------------

boxplot_data = []
borough_labels = []
summary_records = []

for borough in BOROUGHS:

    values = parking.loc[
        parking["borough"].eq(borough),
        "elapsed_hours"
    ].to_numpy()

    if len(values) == 0:
        raise ValueError(
            f"No eligible Illegal Parking records for {borough}."
        )

    boxplot_data.append(values)

    borough_labels.append(
        f"{borough.title()} (n={len(values):,})"
    )

    series = pd.Series(values)

    q1 = series.quantile(0.25)
    median = series.median()
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    # Conventional 1.5 × IQR fences
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr

    hidden_fliers = (
        (series < lower_fence)
        | (series > upper_fence)
    ).sum()

    summary_records.append({
        "borough": borough,
        "requests": len(values),
        "q1": q1,
        "median": median,
        "q3": q3,
        "iqr": iqr,
        "minimum": series.min(),
        "maximum": series.max(),
        "fliers_not_displayed": int(hidden_fliers)
    })


summary = pd.DataFrame(summary_records)


# --------------------------------------------------
# 4. CREATE HORIZONTAL BOXPLOT
# --------------------------------------------------

fig, ax = plt.subplots(figsize=(11, 6))

positions = np.arange(1, len(BOROUGHS) + 1)

ax.boxplot(
    boxplot_data,
    orientation="horizontal",
    positions=positions,
    widths=0.55,
    whis=1.5,
    showfliers=False
)

ax.set_yticks(positions)
ax.set_yticklabels(borough_labels)

# Keep Bronx at the top, consistent with Chart 04
ax.invert_yaxis()

ax.set_xlabel(
    "Closure time (hours)",
    fontsize=11
)

ax.set_title(
    "Illegal Parking: closure-time distribution by borough",
    fontsize=14,
    fontweight="bold",
    loc="left",
    pad=18
)

ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.3
)

ax.set_axisbelow(True)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.set_xlim(left=0)


# --------------------------------------------------
# 5. ADD FOOTNOTES
# --------------------------------------------------

fig.text(
    0.10,
    0.025,
    (
        "Boxes: Q1–Q3 | Centre line: median | "
        "Whiskers: within 1.5 × IQR. "
        "Outlier observations are retained but not displayed."
    ),
    fontsize=9,
    color="0.4"
)

fig.text(
    0.10,
    0.005,
    (
        f"January 2025 | Duration-eligible Illegal Parking requests "
        f"(n={len(parking):,})."
    ),
    fontsize=9,
    color="0.4"
)

fig.tight_layout(rect=(0, 0.08, 1, 1))


# --------------------------------------------------
# 6. SAVE CHART
# --------------------------------------------------

figure_dir = project_dir / "findings" / "figures"
figure_dir.mkdir(parents=True, exist_ok=True)

output_path = (
    figure_dir
    / "05-illegal-parking-closure-time-distribution.png"
)

fig.savefig(
    output_path,
    dpi=200,
    bbox_inches="tight"
)

plt.close(fig)


# --------------------------------------------------
# 7. PRINT DISTRIBUTION SUMMARY
# --------------------------------------------------

print("\nILLEGAL PARKING CLOSURE-TIME DISTRIBUTION")
print("-----------------------------------------")

print(
    summary.to_string(
        index=False,
        float_format=lambda value: f"{value:,.2f}"
    )
)

print(f"\nChart saved to: {output_path}")
