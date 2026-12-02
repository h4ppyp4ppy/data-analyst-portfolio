"""
Chart: Precinct 47 noise - residential requests per day, January 2025.

Daily volume is split into records filed inside a Precinct 47 burst window
and records filed outside one, so both windows (1-13 January and 10:00 on
24 January to 02:00 on 25 January) are marked on the same axis as the
ordinary days around them.

Reads data/processed/january_2025_analysis.csv (built by script 12) and
writes findings/figures/01-p47-noise-by-date.png.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path

# Locate the project directory
project_dir = Path(__file__).resolve().parents[1]

input_path = project_dir / "data" / "processed" / "january_2025_analysis.csv"
output_dir = project_dir / "findings" / "figures"
output_path = output_dir / "01-p47-noise-by-date.png"

# Burst windows (start inclusive, end exclusive)
BURST_1 = (pd.Timestamp("2025-01-01"), pd.Timestamp("2025-01-14"))
BURST_2 = (pd.Timestamp("2025-01-24 10:00"), pd.Timestamp("2025-01-25 02:00"))

# Read request IDs as text, as in the other scripts
df = pd.read_csv(
    input_path,
    dtype={"unique_key": "string"},
    low_memory=False
)
df["created_date"] = pd.to_datetime(df["created_date"])

p47 = df[df["is_p47_noise"]].copy()

# Counts per day, split by burst window
daily = (
    p47.assign(date=p47["created_date"].dt.normalize())
    .groupby("date")
    .agg(
        requests=("unique_key", "size"),
        burst=("in_p47_burst", "sum"),
    )
)

daily["burst"] = daily["burst"].astype(int)
daily["outside"] = daily["requests"] - daily["burst"]

# Show every day of the month, including any day with no records
daily = daily.reindex(
    pd.date_range("2025-01-01", "2025-01-31", freq="D"),
    fill_value=0,
)

fig, ax = plt.subplots(figsize=(11, 5))

ax.bar(
    daily.index,
    daily["outside"],
    width=0.8,
    color="#c9ccd1",
    label="Outside a burst window",
)
ax.bar(
    daily.index,
    daily["burst"],
    bottom=daily["outside"],
    width=0.8,
    color="#8c2f39",
    label="Inside a burst window",
)

# Mark both burst windows
ax.axvspan(
    *BURST_1,
    color="#8c2f39",
    alpha=0.08,
    zorder=0,
)
ax.axvspan(
    *BURST_2,
    color="#8c2f39",
    alpha=0.08,
    zorder=0,
)

# Label the burst totals above their windows
peak = daily["requests"].max()

ax.text(
    pd.Timestamp("2025-01-07 12:00"),
    peak * 1.06,
    f"1-13 Jan burst\n{daily.loc[:'2025-01-13', 'burst'].sum():,} requests",
    ha="center",
    va="bottom",
    fontsize=9,
    color="#8c2f39",
)
ax.text(
    pd.Timestamp("2025-01-24 12:00"),
    peak * 1.06,
    f"24-25 Jan burst\n{daily.loc['2025-01-24':'2025-01-25', 'burst'].sum():,} requests",
    ha="center",
    va="bottom",
    fontsize=9,
    color="#8c2f39",
)

ax.set_title(
    "Precinct 47 noise - residential requests per day, January 2025",
    fontsize=12,
)
ax.set_ylabel("Requests")
ax.set_xlabel("Date (January 2025)")
ax.set_ylim(0, peak * 1.25)
ax.set_xlim(pd.Timestamp("2024-12-31 12:00"), pd.Timestamp("2025-01-31 12:00"))

ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d"))
ax.xaxis.set_minor_locator(mdates.DayLocator(interval=1))

ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)

for side in ("top", "right"):
    ax.spines[side].set_visible(False)

ax.legend(
    frameon=False,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.15),
    ncol=2,
)

fig.tight_layout()

output_dir.mkdir(parents=True, exist_ok=True)
fig.savefig(output_path, dpi=150, bbox_inches="tight")
plt.close(fig)

print("CHART SAVED")
print("-----------")
print(f"Precinct 47 noise records: {len(p47):,}")
print(f"  inside burst windows: {int(daily['burst'].sum()):,}")
print(f"  outside burst windows: {int(daily['outside'].sum()):,}")
print(f"Peak day: {daily['requests'].idxmax():%Y-%m-%d} ({peak:,} requests)")
print(f"Location: {output_path}")
