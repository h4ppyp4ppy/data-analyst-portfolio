"""Build a local DuckDB database with views over the Parquet files.

Usage:
    python python/03_build_database.py

The database file is small: it holds views, not copies of the data.
"""

from pathlib import Path

import duckdb

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

project_dir = Path(__file__).resolve().parents[1]
processed_dir = project_dir / "data" / "processed"
database_path = project_dir / "citibike.duckdb"


# --------------------------------------------------
# 2. BUILD THE DATABASE
# --------------------------------------------------

def main() -> None:
    """Create the views, then report what they hold."""

    if database_path.exists():
        database_path.unlink()

    con = duckdb.connect(str(database_path))

    con.execute(
        f"""
        CREATE VIEW trips AS
        SELECT *
        FROM read_parquet('{processed_dir}/citibike_*.parquet')
        """
    )

    con.execute(
        f"""
        CREATE VIEW weather AS
        SELECT *
        FROM read_parquet('{processed_dir}/weather_nyc_2025.parquet')
        """
    )

    con.execute(
        """
        CREATE VIEW daily_rides AS
        SELECT
            CAST(started_at AS DATE) AS trip_date,
            count(*) AS rides,
            count(*) FILTER (WHERE member_casual = 'member') AS member_rides,
            count(*) FILTER (WHERE member_casual = 'casual') AS casual_rides,
            round(avg(date_diff('second', started_at, ended_at) / 60.0), 2)
                AS mean_minutes
        FROM trips
        GROUP BY 1
        """
    )

    summary = con.execute(
        """
        SELECT
            count(*) AS trips,
            min(CAST(started_at AS DATE)) AS first_day,
            max(CAST(started_at AS DATE)) AS last_day
        FROM trips
        """
    ).fetchone()

    days = con.execute("SELECT count(*) FROM daily_rides").fetchone()[0]

    con.close()

    print(f"Trips: {summary[0]:,}")
    print(f"Dates: {summary[1]} to {summary[2]}")
    print(f"Days with rides: {days}")
    print(f"Database: {database_path}")


if __name__ == "__main__":
    main()
