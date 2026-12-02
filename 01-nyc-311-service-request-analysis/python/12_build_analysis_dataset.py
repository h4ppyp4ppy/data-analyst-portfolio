"""
Build the analysis-ready January 2025 dataset.

Reads data/processed/january_2025_master.csv, adds closure-time and
Precinct 47 flags, validates the result, and writes
data/processed/january_2025_analysis.csv.

No records are removed. Open requests stay in the dataset and are excluded
from duration statistics through the duration_eligible flag.
"""

import pandas as pd
from pathlib import Path

# Locate the project directory
project_dir = Path(__file__).resolve().parents[1]

master_path = (
    project_dir
    / "data"
    / "processed"
    / "january_2025_master.csv"
)

output_path = (
    project_dir
    / "data"
    / "processed"
    / "january_2025_analysis.csv"
)

# The Precinct 47 anomaly contains two filing bursts (see findings/01):
# a long one from 1 January to the end of 13 January, and a 16-hour one
# on 24-25 January. Boundaries include the start hour and exclude the
# end hour.
BURST_1_END = pd.Timestamp("2025-01-14")
BURST_2_START = pd.Timestamp("2025-01-24 10:00")
BURST_2_END = pd.Timestamp("2025-01-25 02:00")

EXPECTED_CATEGORIES = {
    "Noise - Residential",
    "Illegal Parking",
    "HEAT/HOT WATER",
}

EXPECTED_BOROUGHS = {
    "BRONX",
    "BROOKLYN",
    "MANHATTAN",
    "QUEENS",
    "STATEN ISLAND",
}


# --------------------------------------------------
# 1. LOAD MASTER DATASET
# --------------------------------------------------

df = pd.read_csv(
    master_path,
    dtype={"unique_key": "string"}
)

print("\nMASTER DATASET LOADED")
print("---------------------")
print(f"Records: {len(df):,}")
print(f"Columns: {len(df.columns)}")


# --------------------------------------------------
# 2. CONVERT TIMESTAMPS
# --------------------------------------------------

df["created_date"] = pd.to_datetime(
    df["created_date"],
    errors="coerce"
)

df["closed_date"] = pd.to_datetime(
    df["closed_date"],
    errors="coerce"
)


# --------------------------------------------------
# 3. ADD ANALYSIS FLAGS
# --------------------------------------------------

# Closure time in hours; missing when there is no closure date
df["elapsed_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

df["has_closed_date"] = df["closed_date"].notna()

# Records usable for closure-time statistics
df["duration_eligible"] = (
    df["has_closed_date"]
    & df["elapsed_hours"].ge(0)
)

# The Precinct 47 noise anomaly (see findings/01)
df["is_p47_noise"] = (
    df["complaint_type"].eq("Noise - Residential")
    & df["police_precinct"].eq("Precinct 47")
)

# Either burst inside that anomaly
df["in_p47_burst"] = (
    df["is_p47_noise"]
    & (
        df["created_date"].lt(BURST_1_END)
        | df["created_date"].between(
            BURST_2_START, BURST_2_END, inclusive="left"
        )
    )
)

# Which part of the anomaly a record belongs to, for period reporting.
# Missing for records that are not Precinct 47 noise.
df["p47_period"] = pd.Series(pd.NA, index=df.index, dtype="object")
df.loc[
    df["is_p47_noise"] & df["created_date"].lt(BURST_1_END),
    "p47_period"
] = "1-13 Jan burst"
df.loc[
    df["is_p47_noise"]
    & df["created_date"].between(BURST_2_START, BURST_2_END, inclusive="left"),
    "p47_period"
] = "24-25 Jan burst"
df.loc[
    df["is_p47_noise"] & df["p47_period"].isna(),
    "p47_period"
] = "outside bursts"
df["p47_period"] = pd.Categorical(
    df["p47_period"],
    categories=["1-13 Jan burst", "24-25 Jan burst", "outside bursts"],
    ordered=True,
)


# --------------------------------------------------
# 4. VALIDATE BEFORE WRITING
# --------------------------------------------------

print("\nANALYSIS DATASET VALIDATION")
print("---------------------------")

# Required columns must be present
required_columns = [
    "unique_key",
    "complaint_type",
    "borough",
    "status",
    "created_date",
    "closed_date",
    "police_precinct",
    "is_p47_noise",
    "in_p47_burst",
    "p47_period",
    "duration_eligible",
]

missing_columns = [
    column for column in required_columns if column not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

# Request IDs must be unique
duplicate_ids = df["unique_key"].duplicated().sum()

if duplicate_ids:
    raise ValueError(f"{duplicate_ids} duplicate request IDs.")

# Creation timestamps must be present and inside January 2025
if df["created_date"].isna().any():
    raise ValueError("Unparseable creation timestamps found.")

if not df["created_date"].between(
    "2025-01-01",
    "2025-01-31 23:59:59.999"
).all():
    raise ValueError("Creation timestamps outside January 2025.")

# A record marked Closed must have a closure date
closed_without_date = (
    df["status"].eq("Closed")
    & df["closed_date"].isna()
).sum()

if closed_without_date:
    raise ValueError(
        f"{closed_without_date} Closed records have no closure date."
    )

# Closure times must not be negative
negative_durations = df["elapsed_hours"].lt(0).sum()

if negative_durations:
    raise ValueError(
        f"{negative_durations} records have negative closure times."
    )

# Every Precinct 47 noise record must fall in exactly one period, and the
# burst flag must agree with those periods
p47_records = df["is_p47_noise"]

if df.loc[p47_records, "p47_period"].isna().any():
    raise ValueError("Precinct 47 noise records without a period.")

if df["p47_period"].notna().sum() != p47_records.sum():
    raise ValueError("Non-Precinct 47 records carry a period.")

burst_periods = df["p47_period"].isin(
    ["1-13 Jan burst", "24-25 Jan burst"]
)

if not (burst_periods == df["in_p47_burst"]).all():
    raise ValueError("in_p47_burst disagrees with p47_period.")

# Scope must match the documented extract
categories = set(df["complaint_type"].unique())
boroughs = set(df["borough"].unique())

if categories != EXPECTED_CATEGORIES:
    raise ValueError(f"Unexpected categories: {categories}")

if boroughs != EXPECTED_BOROUGHS:
    raise ValueError(f"Unexpected boroughs: {boroughs}")

print("All validation checks passed.")


# --------------------------------------------------
# 5. REPORT COMPOSITION
# --------------------------------------------------

print("\nANALYSIS FRAME")
print("--------------")

print(f"Total records: {len(df):,}")
print(f"Duration-eligible records: {df['duration_eligible'].sum():,}")
print(f"Open / no closure date: {(~df['has_closed_date']).sum():,}")
print(f"Precinct 47 noise records: {df['is_p47_noise'].sum():,}")
print(f"  of which in either burst: {df['in_p47_burst'].sum():,}")
print(df["p47_period"].value_counts().sort_index().to_string())


# --------------------------------------------------
# 6. SAVE ANALYSIS DATASET
# --------------------------------------------------

df.to_csv(
    output_path,
    index=False,
    encoding="utf-8"
)

print("\nANALYSIS DATASET SAVED")
print("----------------------")
print(f"Records: {len(df):,}")
print(f"Columns: {len(df.columns)}")
print(f"Location: {output_path}")
