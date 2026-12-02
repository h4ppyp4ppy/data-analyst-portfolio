
import pandas as pd
from pathlib import Path

# Locate project and master dataset
project_dir = Path(__file__).resolve().parents[1]

csv_path = (
    project_dir
    / "data"
    / "processed"
    / "january_2025_master.csv"
)

# Load master dataset
df = pd.read_csv(
    csv_path,
    dtype={"unique_key": "string"}
)

# Convert dates
df["created_date"] = pd.to_datetime(df["created_date"])
df["closed_date"] = pd.to_datetime(df["closed_date"])

# Calculate elapsed time
df["elapsed_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600


# 1. Status vs closure date
print("\nSTATUS VS CLOSURE DATE")
print("----------------------")

print(
    pd.crosstab(
        df["status"],
        df["closed_date"].isna(),
        margins=True
    )
)


# 2. Agency distribution
print("\nAGENCY BY CATEGORY")

print(
    pd.crosstab(
        df["complaint_type"],
        df["agency"],
        margins=True
    )
)


# 3. Check date range
print("\nCREATION DATE RANGE")

print("Earliest:", df["created_date"].min())
print("Latest:", df["created_date"].max())


# 4. Check elapsed-time quality
print("\nELAPSED TIME QUALITY")

print("Missing:", df["elapsed_hours"].isna().sum())

print("Negative:", (df["elapsed_hours"] < 0).sum())

print("Zero:", (df["elapsed_hours"] == 0).sum())


# 5. Check records by category and borough
print("\nCATEGORY BY BOROUGH")

print(
    pd.crosstab(
        df["complaint_type"],
        df["borough"],
        margins=True
    )
)


# Investigate records with zero elapsed time

zero_duration = df[
    df["elapsed_hours"] == 0
]

print("\nZERO-DURATION RECORDS")
print("---------------------")

print(f"Total records: {len(zero_duration)}")

print(
    zero_duration[
        [
            "unique_key",
            "complaint_type",
            "borough",
            "agency",
            "status",
            "created_date",
            "closed_date",
            "police_precinct"
        ]
    ].to_string(index=False)
)

print("\nTIMESTAMP EQUALITY CHECK")

print(
    "Identical timestamps:",
    (
        zero_duration["created_date"]
        == zero_duration["closed_date"]
    ).sum()
)
