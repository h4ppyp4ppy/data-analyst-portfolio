
import csv
import time
import requests
from pathlib import Path

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

url = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"

batch_size = 1000
max_retries = 5

base_where = (
    "created_date >= '2025-01-01T00:00:00' "
    "AND created_date < '2025-02-01T00:00:00' "
    "AND status = 'Closed' "
    "AND closed_date IS NOT NULL "
    "AND complaint_type = 'Noise - Residential' "
    "AND borough = 'BRONX'"
)

fieldnames = [
    "unique_key",
    "complaint_type",
    "borough",
    "agency",
    "created_date",
    "closed_date"
]

session = requests.Session()


# --------------------------------------------------
# 2. FUNCTION FOR API REQUESTS WITH RETRIES
# --------------------------------------------------

def get_api_data(params):

    for attempt in range(1, max_retries + 1):

        try:
            response = session.get(
                url,
                params=params,
                timeout=(10, 120)
            )

            # Retry temporary server errors
            if response.status_code in (429, 500, 502, 503, 504):

                if attempt < max_retries:
                    delay = min(2 ** (attempt - 1), 30)

                    print(f"Temporary API error. Retrying in {delay}s...")
                    time.sleep(delay)
                    continue

            if not response.ok:
                print("API error details:")
                print(response.text)

            response.raise_for_status()

            return response.json()

        except (requests.Timeout, requests.ConnectionError) as error:

            if attempt == max_retries:
                raise

            delay = min(2 ** (attempt - 1), 30)

            print(f"Connection problem: {error}")
            print(f"Retrying in {delay}s...")

            time.sleep(delay)

    raise RuntimeError("API request failed after all retries.")


# --------------------------------------------------
# 3. COUNT ELIGIBLE RECORDS
# --------------------------------------------------

count_params = {
    "$select": "COUNT(*) AS total_requests",
    "$where": base_where
}

count_data = get_api_data(count_params)

expected_count = int(count_data[0]["total_requests"])

print("\nJANUARY 2025 — BRONX")
print("--------------------")
print(f"Expected records: {expected_count:,}")


# --------------------------------------------------
# 4. DOWNLOAD RECORDS IN BATCHES
# --------------------------------------------------

all_records = []
seen_ids = set()

last_id = None
batch_number = 0

while len(all_records) < expected_count:

    current_where = base_where

    if last_id is not None:
        current_where += f" AND unique_key > '{last_id}'"

    current_params = {
        "$select": ", ".join(fieldnames),
        "$where": current_where,
        "$order": "unique_key ASC",
        "$limit": min(batch_size, expected_count - len(all_records))
    }

    batch = get_api_data(current_params)

    if not batch:
        break

    batch_ids = [
        str(record["unique_key"])
        for record in batch
    ]

    # Check order and duplicates
    if batch_ids != sorted(batch_ids):
        raise ValueError("Batch is not sorted by unique_key.")

    if len(batch_ids) != len(set(batch_ids)):
        raise ValueError("Duplicate IDs found within a batch.")

    if last_id is not None and batch_ids[0] <= last_id:
        raise ValueError("Pagination boundary error.")

    if seen_ids.intersection(batch_ids):
        raise ValueError("Duplicate IDs found across batches.")

    # Store batch
    all_records.extend(batch)
    seen_ids.update(batch_ids)

    # Update pagination cursor
    last_id = batch_ids[-1]
    batch_number += 1

    print(
        f"Batch {batch_number}: "
        f"{len(batch):,} records | "
        f"Total: {len(all_records):,}/{expected_count:,}"
    )

    # Small pause between API requests
    time.sleep(0.2)


# --------------------------------------------------
# 5. VALIDATE DOWNLOAD
# --------------------------------------------------

downloaded_count = len(all_records)

print("\nDOWNLOAD VALIDATION")
print("-------------------")
print(f"Expected records: {expected_count:,}")
print(f"Downloaded records: {downloaded_count:,}")
print(f"Unique IDs: {len(seen_ids):,}")

if downloaded_count != expected_count:
    raise ValueError(
        "Downloaded record count does not match expected count."
    )

if len(seen_ids) != downloaded_count:
    raise ValueError("Duplicate request IDs detected.")


# --------------------------------------------------
# 6. SAVE RAW DATA
# --------------------------------------------------

project_dir = Path(__file__).resolve().parents[1]

output_dir = (
    project_dir
    / "data"
    / "raw"
    / "noise_residential_2025"
)

output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "2025-01_BRONX.csv"

# Write to a temporary file first
temp_file = output_file.with_suffix(".csv.tmp")

with temp_file.open("w", newline="", encoding="utf-8") as csvfile:

    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(all_records)

# Replace the final file only after successful writing
temp_file.replace(output_file)

print("\nDATA EXPORT SUCCESSFUL")
print("----------------------")
print(f"Records saved: {downloaded_count:,}")
print(f"File location: {output_file}")
