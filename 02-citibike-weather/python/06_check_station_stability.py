"""Check whether the station results hold when the wet days are split.

Usage:
    python python/06_check_station_stability.py

Two splits are used:

1. Odd and even wet days. The two halves hold the same months, so only the
   day-to-day noise is tested.
2. First and second half of the season (April to June, July to September).
   This also tests warm against cool months, where the rain effect is
   known to differ.

For each split the script reports the correlation between the two halves
and how many of the 20 stations with the largest loss appear in both.
"""

from pathlib import Path

import duckdb
import pandas as pd

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

project_dir = Path(__file__).resolve().parents[1]
results_dir = project_dir / "data" / "results"
database_path = project_dir / "citibike.duckdb"

# --------------------------------------------------
# 2. LOAD THE STATIONS AND THEIR DAILY RIDES
# --------------------------------------------------


def station_days() -> pd.DataFrame:
    """Every kept station, every day, with that day's rain flag."""

    stations = pd.read_csv(results_dir / "05_station_rain_response.csv")
    stations["sid"] = stations["start_station_id"].astype(str)
    ids = tuple(stations["sid"])

    con = duckdb.connect(str(database_path), read_only=True)

    rides = con.execute(
        "SELECT start_station_id AS sid, CAST(started_at AS DATE) AS d,"
        " count(*) AS r FROM trips"
        " WHERE start_station_id IN %s GROUP BY 1, 2" % str(ids)
    ).df()
    weather = con.execute(
        "SELECT date, precipitation_sum FROM weather"
    ).df()

    con.close()

    rides["sid"] = rides["sid"].astype(str)
    rides = rides.merge(weather, left_on="d", right_on="date")
    rides["wet"] = rides["precipitation_sum"] >= 1.0
    rides["month"] = pd.to_datetime(rides["d"]).dt.month

    wet_days = rides[rides["wet"]][["d"]].drop_duplicates()
    wet_days = wet_days.sort_values("d").reset_index(drop=True)
    wet_days["parity"] = wet_days.index % 2

    return rides.merge(wet_days, on="d", how="left")


# --------------------------------------------------
# 3. THE SPLITS
# --------------------------------------------------


def compare(rides: pd.DataFrame) -> pd.DataFrame:
    """Station result on each split of the wet days."""

    rows = []

    for sid, group in rides.groupby("sid"):
        # Dry-day rate per month, from the whole station series.
        rate = group[~group["wet"]].groupby("month")["r"].mean()

        splits = {
            "odd": group[group["wet"] & (group["parity"] == 0)],
            "even": group[group["wet"] & (group["parity"] == 1)],
            "first_half": group[group["wet"] & (group["month"] < 7)],
            "second_half": group[group["wet"] & (group["month"] >= 7)],
        }

        for name, part in splits.items():
            expected = 0.0
            actual = 0.0
            for month, days in part.groupby("month"):
                expected += rate[month] * len(days)
                actual += days["r"].sum()

            if expected == 0:
                continue

            rows.append(
                {
                    "sid": sid,
                    "split": name,
                    "pct_change": 100 * (actual - expected) / expected,
                    "lost_per_wet_day": (expected - actual) / len(part),
                }
            )

    return pd.DataFrame(rows)


def main() -> None:
    """Print the comparison for both splits."""

    table = compare(station_days())

    pct = table.pivot(index="sid", columns="split", values="pct_change")
    lost = table.pivot(
        index="sid", columns="split", values="lost_per_wet_day"
    )

    for label, left, right in (
        ("Odd / even wet days", "odd", "even"),
        ("First / second half of season", "first_half", "second_half"),
    ):
        pct_overlap = len(
            set(pct[left].nlargest(20).index) & set(pct[right].nlargest(20).index)
        )
        lost_overlap = len(
            set(lost[left].nlargest(20).index)
            & set(lost[right].nlargest(20).index)
        )
        print(f"\n{label}")
        print(f"  stations: {len(pct)}")
        print(f"  pct change correlation: {pct[left].corr(pct[right]):.2f}")
        print(
            "  rides lost correlation: "
            f"{lost[left].corr(lost[right]):.2f}"
        )
        print(f"  top 20 by pct change in both: {pct_overlap} of 20")
        print(f"  top 20 by rides lost in both: {lost_overlap} of 20")


if __name__ == "__main__":
    main()
