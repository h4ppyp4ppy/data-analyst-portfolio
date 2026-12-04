
"""
Chart 1 — Raw vs standardised median closure time by borough.

Uses the January 2025 NYC 311 analysis dataset.
Saves the chart to findings/figures/.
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


# Keep only records with usable closure times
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
# 2. CALCULATE CITYWIDE COMPLAINT-TYPE WEIGHTS
# --------------------------------------------------

type_weights = (
    duration["complaint_type"]
    .value_counts(normalize=True)
    .reindex(CATEGORIES)
)

if type_weights.isna().any():
    raise ValueError(
        "One or more complaint categories are missing "
        "from the duration dataset."
    )

type_weights = type_weights / type_weights.sum()


# --------------------------------------------------
# 3. WEIGHTED MEDIAN FUNCTION
# --------------------------------------------------

def weighted_median(values, weights):
    """Calculate a weighted median."""

    values = np.asarray(values, dtype=float)
    weights = np.asarray(weights, dtype=float)

    if len(values) != len(weights):
        raise ValueError(
            "Values and weights must have the same length."
        )

    if len(values) == 0:
        raise ValueError("Cannot calculate an empty median.")

    if not np.isfinite(values).all():
        raise ValueError("Values contain non-finite numbers.")

    if not np.isfinite(weights).all() or (weights < 0).any():
        raise ValueError("Weights must be finite and non-negative.")

    positive_weight = weights > 0
    values = values[positive_weight]
    weights = weights[positive_weight]

    if len(values) == 0:
        raise ValueError("No observations have positive weight.")

    order = np.argsort(values, kind="mergesort")

    values = values[order]
    weights = weights[order]

    cumulative_weights = np.cumsum(weights)
    half_weight = weights.sum() / 2

    position = np.searchsorted(
        cumulative_weights,
        half_weight,
        side="left"
    )

    # When exactly half the weight has accumulated,
    # take the midpoint between the two boundary values.
    if (
        position + 1 < len(values)
        and np.isclose(
            cumulative_weights[position],
            half_weight,
            rtol=1e-10,
            atol=1e-12
        )
    ):
        return float(
            (values[position] + values[position + 1]) / 2
        )

    return float(values[position])


# --------------------------------------------------
# 4. CALCULATE BOROUGH MEDIANS
# --------------------------------------------------

def standardised_median(frame):
    """Median after applying the citywide complaint-type mix."""

    cell_size = (
        frame.groupby("complaint_type")["elapsed_hours"]
        .transform("size")
    )

    weights = (
        frame["complaint_type"].map(type_weights) / cell_size
    )

    return weighted_median(
        frame["elapsed_hours"],
        weights
    )


records = []

for borough in BOROUGHS:

    borough_data = duration[
        duration["borough"].eq(borough)
    ].copy()

    if borough_data.empty:
        raise ValueError(f"No duration records found for {borough}.")

    if set(borough_data["complaint_type"].unique()) != set(CATEGORIES):
        raise ValueError(
            f"{borough} does not contain all three complaint categories."
        )

    records.append({
        "borough": borough,
        "requests": len(borough_data),
        "median_raw": borough_data["elapsed_hours"].median(),
        "median_std": standardised_median(borough_data)
    })


results = pd.DataFrame(records)

results["change"] = (
    results["median_std"] - results["median_raw"]
)

# Order boroughs by standardised median, lowest to highest
results = results.sort_values(
    "median_std",
    ascending=True
).reset_index(drop=True)


# --------------------------------------------------
# 5. CREATE THE DUMBBELL CHART
# --------------------------------------------------

fig, ax = plt.subplots(figsize=(10, 6))

y_positions = np.arange(len(results))

# Connecting lines show the change between the two medians
for y, row in zip(y_positions, results.itertuples()):
    ax.plot(
        [row.median_std, row.median_raw],
        [y, y],
        color="0.75",
        linewidth=2,
        zorder=1
    )

# Raw medians
ax.scatter(
    results["median_raw"],
    y_positions,
    marker="o",
    s=85,
    label="Raw median",
    zorder=3
)

# Standardised medians
ax.scatter(
    results["median_std"],
    y_positions,
    marker="s",
    s=85,
    label="Standardised median",
    zorder=3
)

# Add numerical labels to both points
for y, row in zip(y_positions, results.itertuples()):

    ax.annotate(
        f"{row.median_raw:.2f}",
        (row.median_raw, y),
        xytext=(0, 10),
        textcoords="offset points",
        ha="center",
        fontsize=9
    )

    ax.annotate(
        f"{row.median_std:.2f}",
        (row.median_std, y),
        xytext=(0, -17),
        textcoords="offset points",
        ha="center",
        fontsize=9
    )


# --------------------------------------------------
# 6. FORMAT THE CHART
# --------------------------------------------------

ax.set_yticks(y_positions)
ax.set_yticklabels(results["borough"].str.title())

ax.set_xlabel("Median closure time (hours)", fontsize=11)

ax.set_title(
    "Raw vs standardised median closure time by borough",
    fontsize=15,
    fontweight="bold",
    loc="left",
    pad=28
)

ax.text(
    0,
    1.02,
    "Standardised to the citywide mix of the three complaint categories",
    transform=ax.transAxes,
    fontsize=10,
    color="0.35"
)

ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.3
)

ax.set_axisbelow(True)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.legend(
    frameon=False,
    loc="lower right"
)

max_hours = results[
    ["median_raw", "median_std"]
].to_numpy().max()

ax.set_xlim(0, max_hours * 1.12)

fig.text(
    0.12,
    0.02,
    (
        f"Duration-eligible requests only (n={len(duration):,}). "
        "Values are in hours."
    ),
    fontsize=9,
    color="0.4"
)

fig.tight_layout(rect=(0, 0.06, 1, 1))


# --------------------------------------------------
# 7. SAVE THE CHART
# --------------------------------------------------

figure_dir = project_dir / "findings" / "figures"
figure_dir.mkdir(parents=True, exist_ok=True)

output_path = (
    figure_dir
    / "02-borough-raw-vs-standardised-median.png"
)

fig.savefig(
    output_path,
    dpi=200,
    bbox_inches="tight"
)

plt.close(fig)


# --------------------------------------------------
# 8. PRINT RESULTS
# --------------------------------------------------

print("\nBOROUGH MEDIAN COMPARISON")
print("-------------------------")

print(
    results.to_string(
        index=False,
        float_format=lambda value: f"{value:,.2f}"
    )
)

print(f"\nChart saved to: {output_path}")

print("\nCitywide complaint-type weights:")
for category, weight in type_weights.items():
    print(f"  {category}: {weight:.1%}")
