
import requests

# NYC 311 API endpoint
url = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"

# Define our new research scope

params = {
    "$select": (
        "complaint_type, borough, "
        "COUNT(*) AS total_requests"
    ),

    "$where": (
        "created_date >= '2025-01-01T00:00:00' "
        "AND created_date < '2025-02-01T00:00:00' "

        "AND complaint_type IN "
        "('Noise - Residential', "
        "'Illegal Parking', "
        "'HEAT/HOT WATER') "

        "AND borough IN "
        "('BRONX', 'BROOKLYN', 'MANHATTAN', "
        "'QUEENS', 'STATEN ISLAND')"
    ),

    "$group": "complaint_type, borough",

    "$order": "complaint_type ASC, borough ASC"
}


# Send API request
response = requests.get(
    url,
    params=params,
    timeout=(10, 120)
)

if not response.ok:
    print("API error details:")
    print(response.text)

response.raise_for_status()

# Process results
data = response.json()

# Display results

print("\nJANUARY 2025 — PARTITION COUNTS")
print("--------------------------------")

grand_total = 0

for row in data:
    category = row["complaint_type"]
    borough = row["borough"]
    count = int(row["total_requests"])

    grand_total += count

    print(
        f"{category:<25} | "
        f"{borough:<18} | "
        f"{count:>10,}"
    )

print("\nTOTAL RECORDS:", f"{grand_total:,}")
print("PARTITIONS:", len(data))
