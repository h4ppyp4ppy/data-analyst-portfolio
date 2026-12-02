
import pandas as pd
from pathlib import Path

# Locate the project directory
project_dir = Path(__file__).resolve().parents[1]

# Locate the downloaded CSV
csv_path = (
    project_dir
    / "data"
    / "raw"
    / "january_2025"
    / "noise_residential_staten island.csv"
)

# Load raw data, preserving request IDs as text
df = pd.read_csv(
    csv_path,
    dtype={"unique_key": "string"}
)

print("\nRAW DATA VALIDATION")
print("-------------------")

print(f"Total records: {len(df):,}")

print(
    "Duplicate IDs:",
    df["unique_key"].duplicated().sum()
)

print("\nStatus distribution:")
print(df["status"].value_counts(dropna=False))

print("\nAgency distribution:")
print(df["agency"].value_counts(dropna=False))

print("\nMissing values:")
print(df.isna().sum())

# Convert dates
df["created_date"] = pd.to_datetime(
    df["created_date"],
    errors="coerce"
)

df["closed_date"] = pd.to_datetime(
    df["closed_date"],
    errors="coerce"
)

# Calculate elapsed time where closure dates exist
df["elapsed_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

print("\nCLOSED RECORDS WITHOUT CLOSURE DATE:")
print(
    (
        df["status"].eq("Closed")
        & df["closed_date"].isna()
    ).sum()
)

print("\nNEGATIVE ELAPSED TIMES:")
print(df["elapsed_hours"].lt(0).sum())

# Check missing closure dates by status
print("\nSTATUS VS MISSING CLOSURE DATE")

print(
    pd.crosstab(
        df["status"],
        df["closed_date"].isna(),
        margins=True
    )
)

# Recalculate elapsed time
df["elapsed_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

print(
    "\nMissing elapsed times:",
    df["elapsed_hours"].isna().sum()
)
