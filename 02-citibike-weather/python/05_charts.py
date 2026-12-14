"""Make the four charts for the Citi Bike weather project.

Usage:
    python python/05_charts.py

Reads the CSV files in data/results (written by python/04_run_sql.py) and
writes four PNG files to findings/figures/.

1. Daily rides, with wet days marked.
2. Average rides per day, wet against dry, by rider type and day kind.
3. Percentage drop on wet days, by temperature band.
4. Percentage drop on wet days, classic bikes against e-bikes.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
import pandas as pd

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

project_dir = Path(__file__).resolve().parents[1]
results_dir = project_dir / "data" / "results"
figure_dir = project_dir / "findings" / "figures"

WET_COLOUR = "#8c2f39"
DRY_COLOUR = "#9aa3ab"
MEMBER_COLOUR = "#3d5a80"
CASUAL_COLOUR = "#ee8434"
CLASSIC_COLOUR = "#6d7b8d"
EBIKE_COLOUR = "#2a7f62"

figure_dir.mkdir(parents=True, exist_ok=True)

# Shared look: light grid on y only, no top or right frame.
def style_axes(ax) -> None:
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


thousands = FuncFormatter(lambda value, _: f"{value:,.0f}")


# --------------------------------------------------
# 2. CHART 1 — DAILY RIDES AND WET DAYS
# --------------------------------------------------

def chart_daily_rides() -> Path:
    daily = pd.read_csv(results_dir / "01_daily_rides_with_weather.csv")
    daily["trip_date"] = pd.to_datetime(daily["trip_date"])

    dry = daily[daily["day_type"] == "dry"]
    wet = daily[daily["day_type"] == "wet"]

    fig, ax = plt.subplots(figsize=(11, 5))

    ax.plot(
        daily["trip_date"],
        daily["rides"],
        color="#d0d4d8",
        linewidth=1.2,
        zorder=1,
    )
    ax.scatter(
        dry["trip_date"],
        dry["rides"],
        s=22,
        color=DRY_COLOUR,
        label="Dry day",
        zorder=2,
    )
    ax.scatter(
        wet["trip_date"],
        wet["rides"],
        s=30,
        color=WET_COLOUR,
        label="Wet day (1 mm or more)",
        zorder=3,
    )

    ax.set_title(
        "Citi Bike rides per day, April to September 2025\n"
        "Red dots mark days with 1 mm of rain or more",
        fontsize=12,
    )
    ax.set_ylabel("Rides per day")
    ax.yaxis.set_major_formatter(thousands)
    ax.set_ylim(0, daily["rides"].max() * 1.12)

    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

    style_axes(ax)
    ax.legend(
        frameon=False,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=2,
    )

    fig.tight_layout()
    output_path = figure_dir / "01-daily-rides-and-wet-days.png"
    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return output_path


# --------------------------------------------------
# 3. CHART 2 — WET AGAINST DRY, BY RIDER TYPE
# --------------------------------------------------

def chart_wet_against_dry() -> Path:
    data = pd.read_csv(results_dir / "02_rain_by_rider_type.csv")
    data = data.set_index("day_kind")

    groups = [
        ("Weekday members", "weekday", "member"),
        ("Weekday casual", "weekday", "casual"),
        ("Weekend members", "weekend", "member"),
        ("Weekend casual", "weekend", "casual"),
    ]

    positions = range(len(groups))
    width = 0.36

    fig, ax = plt.subplots(figsize=(10, 5))

    for index, (label, day_kind, rider) in enumerate(groups):
        dry_value = data.loc[day_kind, f"{rider}_dry"]
        wet_value = data.loc[day_kind, f"{rider}_wet"]

        ax.bar(
            index - width / 2,
            dry_value,
            width,
            color=DRY_COLOUR,
            label="Dry day" if index == 0 else None,
        )
        ax.bar(
            index + width / 2,
            wet_value,
            width,
            color=WET_COLOUR,
            label="Wet day" if index == 0 else None,
        )

        change = 100.0 * (wet_value - dry_value) / dry_value
        ax.text(
            index + width / 2,
            wet_value * 1.02,
            f"{change:+.1f}%",
            ha="center",
            va="bottom",
            fontsize=9,
            color=WET_COLOUR,
        )

    ax.set_xticks(list(positions))
    ax.set_xticklabels([label for label, *_ in groups])
    ax.set_ylabel("Average rides per day")
    ax.yaxis.set_major_formatter(thousands)
    ax.set_ylim(0, data[["member_dry", "casual_dry"]].to_numpy().max() * 1.18)

    ax.set_title(
        "Average rides per day, wet against dry weather\n"
        "Rain costs casual riders the most rides",
        fontsize=12,
    )

    style_axes(ax)
    ax.legend(
        frameon=False,
        loc="upper right",
    )

    fig.tight_layout()
    output_path = figure_dir / "02-wet-against-dry-by-rider-type.png"
    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return output_path


# --------------------------------------------------
# 4. CHART 3 — THE DROP BY TEMPERATURE BAND
# --------------------------------------------------

def chart_drop_by_temperature() -> Path:
    data = pd.read_csv(results_dir / "03_rain_by_temperature_band.csv")

    bands = ["under 18 C", "18 to 24 C", "24 C and above"]
    positions = range(len(bands))
    width = 0.36

    fig, ax = plt.subplots(figsize=(10, 5))

    for offset, day_kind, colour, label in (
        (-width / 2, "weekday", MEMBER_COLOUR, "Weekday"),
        (width / 2, "weekend", CASUAL_COLOUR, "Weekend"),
    ):
        values = [
            data.loc[
                (data["day_kind"] == day_kind) & (data["temp_band"] == band),
                "total_pct_change",
            ].iloc[0]
            for band in bands
        ]

        bars = ax.bar(
            [index + offset for index in positions],
            values,
            width,
            color=colour,
            label=label,
        )

        for bar, value in zip(bars, values):
            # Negative bars get their label under the bar end, positive
            # bars above it, so both stay off the zero line.
            if value < 0:
                y, va = value - 0.8, "top"
            else:
                y, va = value + 0.4, "bottom"

            ax.text(
                bar.get_x() + bar.get_width() / 2,
                y,
                f"{value:+.1f}%",
                ha="center",
                va=va,
                fontsize=9,
                color=colour,
            )

    ax.axhline(0, color="#333333", linewidth=1)

    ax.set_xticks(list(positions))
    ax.set_xticklabels(bands)
    ax.set_xlabel("Daily mean temperature")
    ax.set_ylabel("Change in rides per day on wet days (%)")
    ax.set_ylim(min(data["total_pct_change"]) * 1.2, 5)

    ax.set_title(
        "The rain drop shrinks as the day gets warmer\n"
        "Change in total rides per day, wet against dry weather",
        fontsize=12,
    )

    style_axes(ax)
    ax.legend(frameon=False, loc="upper left")

    fig.tight_layout()
    output_path = figure_dir / "03-rain-drop-by-temperature-band.png"
    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return output_path


# --------------------------------------------------
# 5. CHART 4 — THE DROP BY BIKE KIND
# --------------------------------------------------

def chart_drop_by_bike_kind() -> Path:
    data = pd.read_csv(results_dir / "06_rain_by_bike_type.csv")
    data = data.set_index("day_kind")

    groups = [
        ("Weekday", "weekday"),
        ("Weekend", "weekend"),
        ("All days", "total"),
    ]

    positions = range(len(groups))
    width = 0.36

    fig, ax = plt.subplots(figsize=(10, 5))

    for offset, column, colour, label in (
        (-width / 2, "classic_pct_change", CLASSIC_COLOUR, "Classic bike"),
        (width / 2, "electric_pct_change", EBIKE_COLOUR, "E-bike"),
    ):
        values = [data.loc[key, column] for _, key in groups]

        bars = ax.bar(
            [index + offset for index in positions],
            values,
            width,
            color=colour,
            label=label,
        )

        for bar, value in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value - 0.7,
                f"{value:+.1f}%",
                ha="center",
                va="top",
                fontsize=9,
                color=colour,
            )

    for index, (_, key) in enumerate(groups):
        gap = data.loc[key, "gap_points"]
        ax.text(
            index,
            2.5,
            f"gap {gap:.1f} points",
            ha="center",
            va="bottom",
            fontsize=9,
            color="#555555",
        )

    ax.axhline(0, color="#333333", linewidth=1)

    ax.set_xticks(list(positions))
    ax.set_xticklabels([label for label, _ in groups])
    ax.set_ylabel("Change in rides per day on wet days (%)")
    ax.set_ylim(data[["classic_pct_change", "electric_pct_change"]].min().min() * 1.4, 9)

    ax.set_title(
        "E-bike rides lose less to the rain than classic-bike rides\n"
        "Change in rides per day, wet against dry days in the same month",
        fontsize=12,
    )

    style_axes(ax)
    ax.legend(frameon=False, loc="lower left", ncol=2)

    fig.tight_layout()
    output_path = figure_dir / "04-rain-drop-by-bike-kind.png"
    fig.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return output_path


# --------------------------------------------------
# 6. MAIN
# --------------------------------------------------

def main() -> None:
    """Make the four charts and report what they hold."""

    for path in (
        chart_daily_rides(),
        chart_wet_against_dry(),
        chart_drop_by_temperature(),
        chart_drop_by_bike_kind(),
    ):
        print(f"Saved: {path.relative_to(project_dir)}")


if __name__ == "__main__":
    main()
