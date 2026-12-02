
import pandas as pd
from pathlib import Path

# Locate the project directory
project_dir = Path(__file__).resolve().parents[1]

# Define input and output directories
raw_dir = project_dir / "data" / "raw" / "january_2025"
processed_dir = project_dir / "data" / "processed"

# Expected columns in every partition
expected_columns = [
    "unique_key",
    "complaint_type",
    "borough",
    "agency",
    "status",
    "created_date",
    "closed_date",
    "police_precinct",
    "descriptor",
    "open_data_channel_type"
]

# Record counts observed when the partitions were downloaded. The source
# updates daily, so these are reported for reference and compared against
# each file, but a difference is a warning rather than an error.
reference_counts = {
    "heat_hot_water_bronx.csv": 25341,
    "heat_hot_water_brooklyn.csv": 16794,
    "heat_hot_water_manhattan.csv": 15538,
    "heat_hot_water_queens.csv": 8927,
    "heat_hot_water_staten_island.csv": 629,

    "illegal_parking_bronx.csv": 5921,
    "illegal_parking_brooklyn.csv": 17849,
    "illegal_parking_manhattan.csv": 4903,
    "illegal_parking_queens.csv": 13285,
    "illegal_parking_staten_island.csv": 1181,

    "noise_residential_bronx.csv": 52688,
    "noise_residential_brooklyn.csv": 7114,
    "noise_residential_manhattan.csv": 5666,
    "noise_residential_queens.csv": 4728,
    "noise_residential_staten_island.csv": 640
}


# Find all CSV files
csv_files = sorted(raw_dir.glob("*.csv"))

print("\nPARTITION FILE CHECK")
print("--------------------")
print(f"CSV files found: {len(csv_files)}")

# Check that we have exactly 15 expected files
if len(csv_files) != len(reference_counts):
    raise ValueError(
        f"Expected 15 CSV files, found {len(csv_files)}."
    )

# Store individual DataFrames
dataframes = []

# Files whose record count differs from the reference count
count_changes = []

for csv_file in csv_files:

    # Verify that this is an expected file
    if csv_file.name not in reference_counts:
        raise ValueError(
            f"Unexpected CSV file: {csv_file.name}"
        )

    # Read request IDs as text
    df = pd.read_csv(
        csv_file,
        dtype={"unique_key": "string"}
    )

    # Check column structure
    if list(df.columns) != expected_columns:
        raise ValueError(
            f"Unexpected columns in {csv_file.name}"
        )

    # Compare the individual file count against the reference count
    actual_count = len(df)
    reference_count = reference_counts[csv_file.name]

    print(
        f"{csv_file.name}: "
        f"{actual_count:,} / {reference_count:,}"
    )

    if actual_count == 0:
        raise ValueError(
            f"No records in {csv_file.name}"
        )

    if actual_count != reference_count:
        count_changes.append(
            (csv_file.name, reference_count, actual_count)
        )

    dataframes.append(df)


# Combine all 15 DataFrames
master_df = pd.concat(
    dataframes,
    ignore_index=True
)


# Validate the combined dataset

print("\nMASTER DATASET VALIDATION")
print("-------------------------")

print(f"Total records: {len(master_df):,}")
print(f"Total columns: {len(master_df.columns)}")

# Compare the total against the sum of the reference counts
reference_total = sum(reference_counts.values())

print(f"Reference total: {reference_total:,}")

if count_changes:
    print("\nRECORD COUNTS DIFFERENT FROM REFERENCE")
    print("-------------------------------------")

    for name, reference_count, actual_count in count_changes:
        print(
            f"{name}: {reference_count:,} -> {actual_count:,} "
            f"({actual_count - reference_count:+,})"
        )

    print(
        "\nThe source is live, so the dataset differs from the counts "
        "recorded at download time. Figures computed from this dataset "
        "describe this snapshot; regenerate any reported numbers."
    )
else:
    print("All record counts match the reference counts.")

# Check duplicate request IDs across all partitions
duplicate_ids = master_df["unique_key"].duplicated().sum()

print(f"Duplicate request IDs: {duplicate_ids}")

if duplicate_ids > 0:
    duplicates = master_df[
        master_df["unique_key"].duplicated(keep=False)
    ]

    print("\nDuplicate records:")
    print(duplicates[["unique_key", "complaint_type", "borough"]].head(20))

    raise ValueError("Duplicate IDs found in master dataset.")

# Check category distribution
print("\nRECORDS BY CATEGORY")
print(master_df["complaint_type"].value_counts())

# Check borough distribution
print("\nRECORDS BY BOROUGH")
print(master_df["borough"].value_counts())

# Check category and borough combinations
print("\nCATEGORY BY BOROUGH")
print(
    pd.crosstab(
        master_df["complaint_type"],
        master_df["borough"],
        margins=True
    )
)

# Check missing values
print("\nMISSING VALUES")
print(master_df.isna().sum())


# Create processed directory
processed_dir.mkdir(parents=True, exist_ok=True)

# Define output file
output_file = processed_dir / "january_2025_master.csv"

# Save master dataset
master_df.to_csv(
    output_file,
    index=False,
    encoding="utf-8"
)

print("\nMASTER DATASET SAVED")
print("--------------------")
print(f"Records: {len(master_df):,}")
print(f"Columns: {len(master_df.columns)}")
print(f"Location: {output_file}")
