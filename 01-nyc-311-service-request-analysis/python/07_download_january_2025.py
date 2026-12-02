
import requests
import time
import csv
from pathlib import Path

# NYC 311 API endpoint
API_URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"

# API configuration
BATCH_SIZE = 1000
MAX_RETRIES = 5

# Fields required for our analysis
FIELDS = [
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

# Create a reusable HTTP session
session = requests.Session()



def get_api_data(params):

    """
    Send a request to NYC Open Data.
    Retry temporary connection and server errors.
    Return the JSON response.
    """

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            response = session.get(
                API_URL,
                params=params,
                timeout=(10, 120)
            )

            # Retry temporary server errors
            if response.status_code in (429, 500, 502, 503, 504):

                if attempt < MAX_RETRIES:
                    delay = min(2 ** (attempt - 1), 30)

                    print(
                        f"Temporary API error. "
                        f"Retrying in {delay} seconds..."
                    )

                    time.sleep(delay)
                    continue

            if not response.ok:
                print("API error details:")
                print(response.text)

            response.raise_for_status()

            return response.json()

        except (requests.Timeout, requests.ConnectionError):

            if attempt == MAX_RETRIES:
                raise

            delay = min(2 ** (attempt - 1), 30)

            print(
                f"Connection problem. "
                f"Retrying in {delay} seconds..."
            )

            time.sleep(delay)

    raise RuntimeError("API request failed after all retries.")


def count_partition(category, borough, start_date, end_date):

    """
    Count all matching requests for a category,
    borough and date period.
    Includes all request statuses.
    """

    where = (
        f"created_date >= '{start_date}' "
        f"AND created_date < '{end_date}' "
        f"AND complaint_type = '{category}' "
        f"AND borough = '{borough}'"
    )

    params = {
        "$select": "COUNT(*) AS total_requests",
        "$where": where
    }

    result = get_api_data(params)

    return int(result[0]["total_requests"])


def download_partition(category, borough, start_date, end_date):

    """
    Download all matching records for one category,
    borough and date period.
    """

    # Step 1: Count eligible records
    expected_count = count_partition(
        category,
        borough,
        start_date,
        end_date
    )

    print(f"\nPartition: {category} — {borough}")
    print(f"Expected records: {expected_count:,}")

    if expected_count == 0:
        print("No matching records found.")
        return

    # Step 2: Prepare output directory
    project_dir = Path(__file__).resolve().parents[1]

    output_dir = (
        project_dir
        / "data"
        / "raw"
        / "january_2025"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    # Create a readable filename
    category_name = (
        category.lower()
        .replace(" - ", "_")
        .replace("/", "_")
        .replace(" ", "_")
    )

    borough_name = borough.lower().replace(" ", "_")

    output_file = output_dir / (
        f"{category_name}_{borough_name}.csv"
    )

    # Use a temporary file until validation succeeds
    temp_file = output_file.with_suffix(".csv.tmp")

    # Step 3: Initialise pagination
    last_id = None
    downloaded = 0
    batch_number = 0
    seen_ids = set()

    # Step 4: Download and write batches
    with temp_file.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as csvfile:

        writer = csv.DictWriter(
            csvfile,
            fieldnames=FIELDS
        )

        writer.writeheader()

        while downloaded < expected_count:

            # Build the query
            where = (
                f"created_date >= '{start_date}' "
                f"AND created_date < '{end_date}' "
                f"AND complaint_type = '{category}' "
                f"AND borough = '{borough}'"
            )

            # Continue after the previous batch
            if last_id is not None:
                where += f" AND unique_key > '{last_id}'"

            params = {
                "$select": ", ".join(FIELDS),
                "$where": where,
                "$order": "unique_key ASC",
                "$limit": min(
                    BATCH_SIZE,
                    expected_count - downloaded
                )
            }

            batch = get_api_data(params)

            if not batch:
                raise RuntimeError(
                    "API returned an empty batch before "
                    "all expected records were downloaded."
                )

            # Extract IDs as strings
            batch_ids = [
                str(record["unique_key"])
                for record in batch
            ]

            # Check sorting
            if batch_ids != sorted(batch_ids):
                raise ValueError(
                    "Batch is not sorted correctly."
                )

            # Check duplicates within the batch
            if len(batch_ids) != len(set(batch_ids)):
                raise ValueError(
                    "Duplicate IDs found within batch."
                )

            # Check pagination boundary
            if last_id is not None and batch_ids[0] <= last_id:
                raise ValueError(
                    "Pagination boundary error."
                )

            # Check duplicates across batches
            if seen_ids.intersection(batch_ids):
                raise ValueError(
                    "Duplicate IDs found across batches."
                )

            # Write records directly to CSV
            writer.writerows(batch)
            csvfile.flush()

            seen_ids.update(batch_ids)

            # Update counters and cursor
            downloaded += len(batch)
            batch_number += 1
            last_id = batch_ids[-1]

            print(
                f"Batch {batch_number}: "
                f"{len(batch):,} records | "
                f"Total: {downloaded:,}/{expected_count:,}"
            )

            # Small pause between API requests
            time.sleep(0.2)

    # Step 5: Validate the complete partition
    print("\nPARTITION VALIDATION")
    print("--------------------")
    print(f"Expected: {expected_count:,}")
    print(f"Downloaded: {downloaded:,}")
    print(f"Unique IDs: {len(seen_ids):,}")

    if downloaded != expected_count:
        raise ValueError("Record count mismatch.")

    if len(seen_ids) != downloaded:
        raise ValueError("Duplicate IDs detected.")

    # Step 6: Publish the completed CSV
    temp_file.replace(output_file)

    print("\nPARTITION EXPORT SUCCESSFUL")
    print(f"File: {output_file}")


if __name__ == "__main__":

    START_DATE = "2025-01-01T00:00:00"
    END_DATE = "2025-02-01T00:00:00"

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

    for category in CATEGORIES:
        for borough in BOROUGHS:
            download_partition(
                category=category,
                borough=borough,
                start_date=START_DATE,
                end_date=END_DATE
            )