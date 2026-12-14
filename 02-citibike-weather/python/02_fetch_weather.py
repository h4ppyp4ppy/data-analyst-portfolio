"""Fetch daily New York weather and store it as Parquet.

Source: Open-Meteo historical archive. Free, no account or key needed.

Usage:
    python python/02_fetch_weather.py
"""

import json
from pathlib import Path

import duckdb
import pandas as pd
import requests

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

# Midtown Manhattan, in the middle of the Citi Bike service area.
latitude = 40.7306
longitude = -73.9866

start_date = "2025-04-01"
end_date = "2025-09-30"

url = "https://archive-api.open-meteo.com/v1/archive"

daily_fields = [
    "precipitation_sum",
    "rain_sum",
    "temperature_2m_mean",
    "temperature_2m_max",
    "temperature_2m_min",
    "wind_speed_10m_max",
]

params = {
    "latitude": latitude,
    "longitude": longitude,
    "start_date": start_date,
    "end_date": end_date,
    "daily": ",".join(daily_fields),
    "timezone": "America/New_York",
}

project_dir = Path(__file__).resolve().parents[1]
processed_dir = project_dir / "data" / "processed"

processed_dir.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. FETCH WEATHER
# --------------------------------------------------

def fetch_weather() -> dict:
    """Return the daily block of the API response."""

    response = requests.get(url, params=params, timeout=(10, 120))
    response.raise_for_status()

    payload = response.json()

    if "daily" not in payload:
        raise RuntimeError(f"Unexpected response: {payload}")

    return payload["daily"]


# --------------------------------------------------
# 3. SAVE AS PARQUET
# --------------------------------------------------

def save_daily(daily: dict) -> Path:
    """Write the daily rows to Parquet through DuckDB."""

    day_count = len(daily["time"])

    for field in daily_fields:
        if len(daily[field]) != day_count:
            raise ValueError(f"Length mismatch in field {field}")

    frame = pd.DataFrame({"date": daily["time"]})

    for field in daily_fields:
        frame[field] = daily[field]

    frame["date"] = pd.to_datetime(frame["date"]).dt.date

    output_path = processed_dir / "weather_nyc_2025.parquet"

    con = duckdb.connect()

    con.execute(
        f"""
        COPY (
            SELECT * FROM frame ORDER BY date
        )
        TO '{output_path}'
        (FORMAT PARQUET, COMPRESSION ZSTD)
        """
    )

    con.close()

    with (processed_dir / "weather_query.json").open("w") as handle:
        json.dump(params, handle, indent=2)

    return output_path


# --------------------------------------------------
# 4. MAIN
# --------------------------------------------------

def main() -> None:
    """Fetch, check and save the daily weather."""

    daily = fetch_weather()

    output_path = save_daily(daily)

    con = duckdb.connect()

    summary = con.execute(
        f"""
        SELECT
            count(*) AS days,
            min(date) AS first_day,
            max(date) AS last_day,
            count(*) FILTER (WHERE precipitation_sum > 0) AS wet_days,
            round(avg(temperature_2m_mean), 1) AS mean_temp_c,
            round(sum(precipitation_sum), 0) AS total_rain_mm
        FROM '{output_path}'
        """
    ).df()

    con.close()

    print(summary.to_string(index=False))
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
