"""
EDA — January 2025 NYC 311 service requests.

Descriptive analysis of the prepared dataset:
  1. Volume by category and borough
  2. Closure-time distribution by category and borough
  2b. Borough medians: raw, directly standardised, and a weighted index
  2c. Sensitivity: both Precinct 47 bursts excluded
  2d. Sensitivity: all Precinct 47 noise excluded
  3. Noise - Residential with and without Precinct 47
  4. Descriptor and channel mix
  5. Day-of-week and hour-of-day patterns
  5d. Noise - Residential by date (burst check)
  6. Open requests
  7. Agency mix
  8. Outliers and long closures

Run python/12_build_analysis_dataset.py first if the dataset is missing.
"""

import numpy as np
import pandas as pd
from pathlib import Path

# Locate the project directory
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

# Load the prepared dataset
df = pd.read_csv(
    csv_path,
    dtype={"unique_key": "string"},
    low_memory=False
)

df["created_date"] = pd.to_datetime(df["created_date"])

# Closure-time figures use only records with a usable closure timestamp
duration = df[df["duration_eligible"]].copy()

CATEGORIES = [
    "Noise - Residential",
    "Illegal Parking",
    "HEAT/HOT WATER",
]

BOROUGHS = [
    "BRONX",
    "BROOKLYN",
    "MANHATTAN",
    "QUEENS",
    "STATEN ISLAND",
]

pd.set_option("display.width", 140)


def print_table(title, frame):
    print(f"\n{title}")
    print("-" * len(title))
    print(frame.to_string(float_format=lambda value: f"{value:,.2f}"))


print("\nANALYSIS DATASET")
print("----------------")
print(f"Records: {len(df):,}")
print(f"Columns: {len(df.columns)}")
print(f"Duration-eligible: {len(duration):,}")
print(f"Open / no closure date: {(~df['duration_eligible']).sum():,}")
print(f"Precinct 47 noise: {df['is_p47_noise'].sum():,}")
print(f"  in either burst: {df['in_p47_burst'].sum():,}")


# --------------------------------------------------
# 1. VOLUME BY CATEGORY AND BOROUGH
# --------------------------------------------------

volume = pd.crosstab(
    df["complaint_type"],
    df["borough"],
    margins=True,
    margins_name="Total"
)

volume = volume.reindex(index=CATEGORIES + ["Total"], columns=BOROUGHS + ["Total"])

print_table("1. REQUESTS BY CATEGORY AND BOROUGH", volume)

borough_share = (
    pd.crosstab(df["complaint_type"], df["borough"], normalize="columns") * 100
).round(1)

print_table("SHARE OF EACH BOROUGH'S REQUESTS (%)", borough_share)


# --------------------------------------------------
# 2. CLOSURE-TIME DISTRIBUTION
# --------------------------------------------------

stats = duration.groupby(
    ["complaint_type", "borough"]
)["elapsed_hours"].agg(
    requests="count",
    mean="mean",
    median="median"
)

stats["q1"] = duration.groupby(
    ["complaint_type", "borough"]
)["elapsed_hours"].quantile(0.25)

stats["q3"] = duration.groupby(
    ["complaint_type", "borough"]
)["elapsed_hours"].quantile(0.75)

stats["iqr"] = stats["q3"] - stats["q1"]

stats = stats.reindex(
    pd.MultiIndex.from_product(
        [CATEGORIES, BOROUGHS],
        names=["complaint_type", "borough"]
    )
).round(2)

print_table(
    "2. RECORDED CLOSURE TIME (HOURS) BY CATEGORY AND BOROUGH",
    stats
)



# --------------------------------------------------
# 2b–2d. BOROUGH MEDIANS AND THE TWO PRECINCT 47 SENSITIVITY CHECKS
# --------------------------------------------------

# The standardised median compares boroughs using the same complaint-type
# composition: the citywide shares of Noise, Heat and Illegal Parking.
#
# We calculate the target shares from duration-eligible records, because
# these are the records used in the closure-time analysis.
#
# For each borough, every complaint type receives its citywide target share.
# We then calculate the median of the reweighted closure-time distribution.
#
# The weighted index below is a separate descriptive measure:
# a weighted average of the three category-specific medians.
# It is NOT a median of a reweighted population.


# 1. Calculate citywide complaint-type weights

type_weights = (
    duration["complaint_type"]
    .value_counts(normalize=True)
    .reindex(CATEGORIES)
)

if type_weights.isna().any():
    missing_categories = type_weights[type_weights.isna()].index.tolist()
    raise ValueError(
        f"Missing complaint categories in duration data: {missing_categories}"
    )

type_weights = type_weights / type_weights.sum()

category_medians = (
    duration.groupby("complaint_type")["elapsed_hours"]
    .median()
    .reindex(CATEGORIES)
)


# 2. Calculate a weighted median

def weighted_median(values, weights):
    """
    Calculate a weighted median.

    If cumulative weight reaches exactly 50% between two observations,
    return the midpoint between those observations.

    This convention agrees with the ordinary Pandas median when all
    observations have equal weights.
    """

    values = np.asarray(values, dtype=float)
    weights = np.asarray(weights, dtype=float)

    if len(values) != len(weights):
        raise ValueError("Values and weights must have the same length.")

    if len(values) == 0:
        raise ValueError("Cannot calculate a median from an empty dataset.")

    if not np.isfinite(values).all():
        raise ValueError("Values contain non-finite numbers.")

    if not np.isfinite(weights).all():
        raise ValueError("Weights contain non-finite numbers.")

    if (weights < 0).any():
        raise ValueError("Weights cannot be negative.")

    # Ignore observations with zero weight
    positive_weight = weights > 0
    values = values[positive_weight]
    weights = weights[positive_weight]

    if len(values) == 0:
        raise ValueError("At least one observation must have positive weight.")

    # Sort values and keep their corresponding weights together
    order = np.argsort(values, kind="mergesort")
    values = values[order]
    weights = weights[order]

    cumulative_weights = np.cumsum(weights)
    half_weight = weights.sum() / 2

    # Find the first observation reaching 50% cumulative weight
    position = np.searchsorted(
        cumulative_weights,
        half_weight,
        side="left"
    )

    # If exactly 50% is reached, take the midpoint between
    # this observation and the next one.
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


# 3. Calculate a standardised median for ONE borough at a time

def standardised_median(frame):
    """
    Calculate a borough's median closure time after adjusting its
    complaint-type composition to the citywide distribution.
    """

    if frame.empty:
        raise ValueError("Cannot standardise an empty dataset.")

    boroughs = frame["borough"].dropna().unique()

    if len(boroughs) != 1:
        raise ValueError(
            "Pass records from exactly one borough at a time."
        )

    present_categories = set(frame["complaint_type"].unique())
    missing_categories = set(type_weights.index) - present_categories

    if missing_categories:
        raise ValueError(
            f"Missing categories in {boroughs[0]}: {missing_categories}"
        )

    # Number of requests in each category within this borough
    cell_size = (
        frame.groupby("complaint_type")["elapsed_hours"]
        .transform("size")
    )

    # Each category receives its citywide share in total
    request_weights = (
        frame["complaint_type"].map(type_weights) / cell_size
    )

    return weighted_median(
        frame["elapsed_hours"],
        request_weights
    )


# 4. Compare raw and standardised borough medians

raw_borough = duration.groupby("borough")["elapsed_hours"].agg(
    requests="count",
    median_raw="median"
)

standardised = pd.Series(
    {
        borough: standardised_median(
            duration[duration["borough"].eq(borough)]
        )
        for borough in BOROUGHS
    },
    name="median_std"
)


# 5. Keep the original weighted average of category medians
#    as a separate descriptive index — not as a median.

median_index = (
    duration.groupby(["borough", "complaint_type"])["elapsed_hours"]
    .median()
    .unstack()
    .reindex(index=BOROUGHS, columns=CATEGORIES)
    .mul(type_weights, axis=1)
    .sum(axis=1)
)


# 6. Build the comparison table

borough_comparison = raw_borough.copy()

borough_comparison["median_std"] = standardised

borough_comparison["change_std"] = (
    borough_comparison["median_std"]
    - borough_comparison["median_raw"]
)

borough_comparison["median_index"] = median_index

borough_comparison["heat_share_pct"] = (
    borough_share.loc["HEAT/HOT WATER"]
)

borough_comparison["requests"] = (
    borough_comparison["requests"].astype(int)
)

borough_comparison = borough_comparison[[
    "requests",
    "median_raw",
    "median_std",
    "change_std",
    "median_index",
    "heat_share_pct"
]].round(2)


print_table(
    "2b. BOROUGH MEDIANS (HOURS) — RAW VS STANDARDISED TO CITYWIDE TYPE MIX",
    borough_comparison
)


# 2c. SENSITIVITY ANALYSIS — BOTH PRECINCT 47 BURSTS EXCLUDED
#
# Only the two identified bursts are removed. Precinct 47 noise requests
# outside those periods stay in the data.
# The weights stay at the original citywide complaint-type shares.

duration_no_bursts = duration[
    ~duration["in_p47_burst"]
].copy()

standardised_no_bursts = pd.Series(
    {
        borough: standardised_median(
            duration_no_bursts[
                duration_no_bursts["borough"].eq(borough)
            ]
        )
        for borough in BOROUGHS
    },
    name="median_std"
)

no_bursts_comparison = pd.DataFrame({
    "requests": duration_no_bursts.groupby("borough").size(),

    "median_raw": duration_no_bursts.groupby("borough")[
        "elapsed_hours"
    ].median(),

    "median_std": standardised_no_bursts
})

no_bursts_comparison["change_std"] = (
    no_bursts_comparison["median_std"]
    - no_bursts_comparison["median_raw"]
)

no_bursts_comparison = (
    no_bursts_comparison
    .reindex(BOROUGHS)
    .round(2)
)

print_table(
    "2c. EXCLUDING BOTH PRECINCT 47 BURSTS — RAW VS STANDARDISED",
    no_bursts_comparison
)


# 2d. SENSITIVITY ANALYSIS — ALL PRECINCT 47 NOISE EXCLUDED
#
# Every Precinct 47 noise request is removed, inside and outside the bursts.
# The original citywide complaint-type weights are retained, so this tests
# the removal without changing the target complaint-type composition.

duration_no_p47 = duration[
    ~duration["is_p47_noise"]
].copy()

standardised_no_p47 = pd.Series(
    {
        borough: standardised_median(
            duration_no_p47[
                duration_no_p47["borough"].eq(borough)
            ]
        )
        for borough in BOROUGHS
    },
    name="median_std"
)

no_p47_comparison = pd.DataFrame({
    "requests": duration_no_p47.groupby("borough").size(),

    "median_raw": duration_no_p47.groupby("borough")[
        "elapsed_hours"
    ].median(),

    "median_std": standardised_no_p47
})

no_p47_comparison["change_std"] = (
    no_p47_comparison["median_std"]
    - no_p47_comparison["median_raw"]
)

no_p47_comparison = (
    no_p47_comparison
    .reindex(BOROUGHS)
    .round(2)
)

print_table(
    "2d. EXCLUDING ALL PRECINCT 47 NOISE — RAW VS STANDARDISED",
    no_p47_comparison
)


# 8. Citywide benchmark: the same standardisation applied to the pooled
#    population, alongside the descriptive weighted index.

# Pool the borough-reweighted records: each (type, borough) cell receives
# its citywide target share, exactly as in the per-borough calculation.
citywide_cell_size = duration.groupby(
    ["complaint_type", "borough"]
)["elapsed_hours"].transform("size")

citywide_standardised = weighted_median(
    duration["elapsed_hours"],
    duration["complaint_type"].map(type_weights)
    / citywide_cell_size
)

citywide_index = (
    category_medians * type_weights
).sum()

print(f"\nCitywide, standardised: {citywide_standardised:,.2f} h")

print(
    f"Citywide descriptive weighted index "
    f"(not a median): {citywide_index:,.2f} h"
)

print(
    "Type weights: "
    + ", ".join(
        f"{name} {share:.1%}"
        for name, share in type_weights.items()
    )
)


# --------------------------------------------------
# 3. NOISE - RESIDENTIAL WITH AND WITHOUT PRECINCT 47
# --------------------------------------------------

noise = df[df["complaint_type"].eq("Noise - Residential")]
noise_duration = noise[noise["duration_eligible"]]
noise_without_p47 = noise[~noise["is_p47_noise"]]
noise_without_p47_duration = noise_without_p47[
    noise_without_p47["duration_eligible"]
]
noise_p47 = noise[noise["is_p47_noise"]]

p47_comparison = pd.DataFrame({
    "requests_all": noise.groupby("borough").size(),

    "median_all": noise_duration.groupby("borough")[
        "elapsed_hours"
    ].median(),

    "requests_excl_p47": noise_without_p47.groupby("borough").size(),

    "median_excl_p47": noise_without_p47_duration.groupby("borough")[
        "elapsed_hours"
    ].median(),

    "requests_p47": noise_p47.groupby("borough").size(),

    "median_p47": noise_p47[
        noise_p47["duration_eligible"]
    ].groupby("borough")["elapsed_hours"].median()
}).reindex(BOROUGHS)

# Counts are whole numbers; empty cells mean "no such requests"
count_columns = [
    "requests_all",
    "requests_excl_p47",
    "requests_p47",
]

p47_comparison[count_columns] = (
    p47_comparison[count_columns]
    .fillna(0)
    .astype(int)
)

p47_comparison = p47_comparison.round(2)

print_table(
    "3. NOISE - RESIDENTIAL: ALL VS EXCLUDING PRECINCT 47",
    p47_comparison
)

# Precinct 47 records split by the two filing bursts documented in Finding 01

period_summary = (
    noise_p47
    .groupby("p47_period")
    .agg(
        requests=("unique_key", "size"),
        median_hours=("elapsed_hours", "median"),
        mean_hours=("elapsed_hours", "mean")
    )
    .reindex([
        "1-13 Jan burst",
        "24-25 Jan burst",
        "outside bursts",
    ])
    .round(2)
)

print("\nPrecinct 47 noise by period:")
print(period_summary)

print(
    "\nStatus of Precinct 47 noise records:",
    noise_p47["status"].value_counts().to_dict()
)


# --------------------------------------------------
# 4. DESCRIPTOR AND CHANNEL MIX
# --------------------------------------------------

for category in CATEGORIES:

    top_descriptors = (
        df[df["complaint_type"].eq(category)]["descriptor"]
        .value_counts()
        .head(10)
    )

    print_table(
        f"4a. TOP DESCRIPTORS — {category.upper()}",
        top_descriptors.to_frame("requests")
    )


channel_mix = (
    pd.crosstab(
        df["complaint_type"],
        df["open_data_channel_type"],
        normalize="index"
    )
    * 100
).reindex(CATEGORIES).round(1)

print_table(
    "4b. SUBMISSION CHANNEL SHARE BY CATEGORY (%)",
    channel_mix
)


# --------------------------------------------------
# 5. DAY-OF-WEEK AND HOUR-OF-DAY PATTERNS
# --------------------------------------------------

day_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

day_mix = (
    pd.crosstab(
        df["created_date"].dt.day_name(),
        df["complaint_type"]
    )
    .reindex(day_order)
    .reindex(CATEGORIES, axis="columns")
)

print_table("5a. REQUESTS BY DAY OF WEEK", day_mix)


hour_mix = (
    pd.crosstab(
        df["created_date"].dt.hour,
        df["complaint_type"]
    )
    .reindex(CATEGORIES, axis="columns")
)

print_table("5b. REQUESTS BY HOUR OF DAY", hour_mix)

peak_hours = hour_mix.idxmax().rename("busiest_hour")

print_table("5c. BUSIEST HOUR BY CATEGORY", peak_hours.to_frame())


# --------------------------------------------------
# 5d. NOISE - RESIDENTIAL BY DATE (BURST CHECK)
# --------------------------------------------------

noise_by_date = (
    noise
    .assign(date=noise["created_date"].dt.date)
    .groupby("date")
    .agg(
        requests=("unique_key", "size"),
        p47=("is_p47_noise", "sum"),
        p47_in_burst=("in_p47_burst", "sum")
    )
)

noise_by_date["p47"] = noise_by_date["p47"].astype(int)
noise_by_date["p47_in_burst"] = noise_by_date["p47_in_burst"].astype(int)
noise_by_date["other"] = noise_by_date["requests"] - noise_by_date["p47"]
noise_by_date["weekday"] = pd.to_datetime(
    noise_by_date.index
).day_name()
noise_by_date["burst_day"] = np.where(
    noise_by_date["p47_in_burst"].gt(0),
    "yes",
    ""
)

print_table(
    "5d. NOISE - RESIDENTIAL BY DATE (BURST CHECK)",
    noise_by_date[[
        "weekday",
        "requests",
        "p47",
        "p47_in_burst",
        "other",
        "burst_day",
    ]]
)

print_table(
    "TUESDAY NOISE REQUESTS BY DATE",
    noise_by_date.loc[
        noise_by_date["weekday"].eq("Tuesday"),
        ["requests", "p47"]
    ]
)


# --------------------------------------------------
# 6. OPEN REQUESTS
# --------------------------------------------------

open_requests = (
    df[~df["duration_eligible"]]
    .groupby(["complaint_type", "borough"])
    .size()
    .unstack(fill_value=0)
    .reindex(
        index=CATEGORIES,
        columns=BOROUGHS,
        fill_value=0
    )
)

print_table(
    "6. OPEN / NO CLOSURE DATE BY CATEGORY AND BOROUGH",
    open_requests
)

open_share = (
    open_requests
    / volume.loc[CATEGORIES, BOROUGHS]
    * 100
).round(2)

print_table("SHARE OF REQUESTS OPEN (%)", open_share)


# --------------------------------------------------
# 7. AGENCY MIX
# --------------------------------------------------

agency_mix = (
    pd.crosstab(df["complaint_type"], df["agency"])
    .reindex(CATEGORIES)
)

print_table(
    "7. REQUESTS BY AGENCY WITHIN EACH CATEGORY",
    agency_mix
)


# --------------------------------------------------
# 8. OUTLIERS AND LONG CLOSURES
# --------------------------------------------------

quantiles = (
    duration
    .groupby("complaint_type")["elapsed_hours"]
    .quantile([0.5, 0.9, 0.95, 0.99])
    .unstack()
    .reindex(CATEGORIES)
    .rename(columns={
        0.5: "p50",
        0.9: "p90",
        0.95: "p95",
        0.99: "p99",
    })
)

quantiles["max"] = (
    duration.groupby("complaint_type")["elapsed_hours"].max()
)

quantiles["requests"] = (
    duration.groupby("complaint_type").size()
)

quantiles["over_24h_pct"] = (
    duration
    .assign(over=duration["elapsed_hours"].gt(24))
    .groupby("complaint_type")["over"]
    .mean()
    * 100
)

quantiles["over_7d_pct"] = (
    duration
    .assign(over=duration["elapsed_hours"].gt(168))
    .groupby("complaint_type")["over"]
    .mean()
    * 100
)

print_table(
    "8. CLOSURE-TIME TAIL (HOURS) AND LONG-CLOSURE SHARES",
    quantiles.reindex(CATEGORIES).round(2)
)
