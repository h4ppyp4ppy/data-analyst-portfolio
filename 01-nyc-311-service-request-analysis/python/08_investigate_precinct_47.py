
import pandas as pd
from pathlib import Path

# Locate the project directory
project_dir = Path(__file__).resolve().parents[1]

# Load the Bronx Noise - Residential partition
csv_path = (
    project_dir
    / "data"
    / "raw"
    / "january_2025"
    / "noise_residential_bronx.csv"
)

df = pd.read_csv(
    csv_path,
    dtype={"unique_key": "string"}
)

df["created_date"] = pd.to_datetime(df["created_date"])
df["closed_date"] = pd.to_datetime(df["closed_date"])

df["elapsed_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

# Investigate Precinct 47
print("\nPOLICE PRECINCT DISTRIBUTION")
print(df["police_precinct"].value_counts().head(10))

# Examine the Precinct 47 records
precinct_47 = df[
    df["police_precinct"] == "Precinct 47"
]

print("\nPRECINCT 47 SUMMARY")
print(f"Total records: {len(precinct_47):,}")

print("\nTop descriptors:")
print(precinct_47["descriptor"].value_counts().head(5))

print("\nSubmission channels:")
print(precinct_47["open_data_channel_type"].value_counts())


# Compare Precinct 47 with other Bronx precincts

df["precinct_group"] = df["police_precinct"].apply(
    lambda x: (
        "Precinct 47"
        if x == "Precinct 47"
        else "Other precincts"
    )
)

print("\nCLOSURE TIME: PRECINCT 47 VS OTHER PRECINCTS")

precinct_comparison = df.groupby("precinct_group")[
    "elapsed_hours"
].agg(
    ["count", "mean", "median", "min", "max"]
).round(2)

print(precinct_comparison)



# Compare precinct groups across two time periods

df["period_group"] = df["created_date"].apply(
    lambda date: (
        "January 1-13"
        if date < pd.Timestamp("2025-01-14")
        else "January 14-31"
    )
)

# Create two precinct groups
df["precinct_group"] = df["police_precinct"].apply(
    lambda x: (
        "Precinct 47"
        if x == "Precinct 47"
        else "Other precincts"
    )
)

# Calculate statistics for all four combinations
period_comparison = df.groupby(
    ["period_group", "precinct_group"]
)["elapsed_hours"].agg(
    ["count", "mean", "median", "min", "max"]
).round(2)

print("\nCLOSURE TIMES BY PRECINCT AND PERIOD")
print(period_comparison)
