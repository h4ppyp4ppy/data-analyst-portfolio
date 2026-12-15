# Project 02 — Citi Bike and the weather

How rain changes Citi Bike ridership, station by station and bike by bike.

**New here?** Read [the overview](findings/00-overview.md) first. It gives the three
findings in plain words. The full method is in this file, and the evidence is in
[`findings/`](findings/).

## 1. The question

Does the weather change how New Yorkers use Citi Bike?

Sub-questions:

1. How much does rain cut ridership, and does it cut commuter trips
   harder than weekend trips?
2. Does temperature matter more than rain, and where is the turning
   point?
3. Which stations lose the most rides on a wet day, and which keep
   going?
4. Do e-bike and classic-bike rides lose the same share of rides?

## 2. Data

| Source | What it gives | How it is fetched |
|---|---|---|
| [Citi Bike trip data](https://s3.amazonaws.com/tripdata/index.html), public S3 bucket | Every trip: start and end time, start and end station, bike type, rider type | `python/01_fetch_month.py` |
| [Open-Meteo archive API](https://open-meteo.com/en/docs/historical-weather-api) | Daily rain, temperature, wind for New York | `python/02_fetch_weather.py` |

Scope: **April to September 2025**, six months, about 5.1 GB to
download. Only about 10% of that stays on disk, because each month is
converted to Parquet and the raw files are deleted.

## 3. Why Parquet and DuckDB

A month is 3–5 million rows. Pandas can hold it, but loading six months
into memory is wasteful. DuckDB reads Parquet from disk and answers the
SQL queries directly, so the work stays fast and the disk stays small.

## 4. How the pipeline runs

```
python/01_fetch_month.py 202504   # download, unzip, convert, delete raw
python/02_fetch_weather.py        # daily weather for the same period
python/03_build_database.py       # views over the Parquet files
sql/*.sql                         # the questions, as SQL
python/04_run_sql.py              # runs every SQL file (add a prefix to pick)
python/05_charts.py               # the four figures
python/06_check_station_stability.py  # does the station order hold?
```

Set up once from the repository root: `python3 -m venv venv` and
`venv/bin/pip install -r 02-citibike-weather/requirements.txt`. Then run
from this folder with `../venv/bin/python`. The SQL files run in
name order, and `04_run_sql.py` takes an optional prefix, for example
`python/04_run_sql.py 03`.

## 5. Data notes

- Timestamps in the trip files are already local New York time. No
  conversion is needed before joining to weather.
- Each monthly zip can contain more than one CSV. April had four.
- About 0.25% of rides have an empty end station. These are dropped from
  station-level results and kept for citywide counts.
- A handful of rides (101 in April) fall before the month starts.

## 6. Rain result

Six months loaded: **28,206,527 trips**, April to September 2025.

Average rides per day, wet day (1 mm or more of rain) against dry day:

| Day kind | Dry days | Wet days | Member change | Casual change | Total change |
|---|---:|---:|---:|---:|---:|
| Weekday | 81 | 50 | −13.1% | −21.4% | −14.6% |
| Weekend | 34 | 18 | −15.5% | −25.5% | −18.3% |

Rain costs more rides at the weekend, and it costs casual riders more
than members. That is the opposite of the guess that commuters suffer
most. Section 7 checks whether cool weather, not rain, drives the drop.
The full result, with its limits, is in
[`findings/01-rain-and-ridership.md`](findings/01-rain-and-ridership.md).

## 7. Temperature control

Wet days could have fewer rides simply because they were cooler. To test
this, I put wet and dry days into three bands of daily mean temperature
(under 18 °C, 18 to 24 °C, 24 °C and above) and compared only days in
the same band and of the same day kind. Then I averaged the band results,
weighing each band by its number of dry days.

Result, change in average rides per day from dry to wet weather:

| Day kind | Riders | No control | Same temperature band |
|---|---|---:|---:|
| All days | Members | −13.2% | −11.5% |
| All days | Casual | −23.9% | −22.2% |
| All days | Total | −15.4% | −13.7% |
| Weekday | Total | −14.6% | −12.7% |
| Weekend | Total | −18.3% | −15.4% |

What this says:

- Temperature explains only a small part of the rain effect. Holding it
  fixed removes about 1.7 points of the 15.4% total drop.
- The finding holds: rain costs casual riders more than members, and it
  costs more at the weekend than on a weekday.
- The size of the drop changes a lot with temperature. On weekdays the
  total drop is −24.2% below 18 °C, −9.7% at 18–24 °C, and −6.8% at
  24 °C and above. See `data/results/03_rain_by_temperature_band.csv`.

Limits of this method:

- A 1 mm wet day includes a short summer storm. Hot wet days are often
  brief storms, so the small drop on hot days may come from the storm
  type, not from heat.
- The warm weekend band holds only 4 wet days. Treat its numbers as a
  hint, not a fact.
- The gap between the two columns is not a formal decomposition.

## 8. Charts

Four figures, all made by `python/05_charts.py` from the CSV files in
`data/results/`. Three are below, and the fourth is in §10.

![Citi Bike rides per day, April to September 2025, with wet days in red](findings/figures/01-daily-rides-and-wet-days.png)

**01 — Daily rides, with wet days marked.** The season grows from about
124,000 rides a day in April to about 176,000 in September. Red dots are
wet days. Most of them sit below the days around them, but not all: a
warm wet day can still be a busy day.

![Average rides per day, wet against dry, by rider type and day kind](findings/figures/02-wet-against-dry-by-rider-type.png)

**02 — Wet against dry, by rider type.** Casual riders on a weekend lose
the largest share of rides. Weekday members lose the smallest share.
The bars have different heights, so a small share of a big group can
still be many rides.

![Change in total rides per day on wet days, by temperature band](findings/figures/03-rain-drop-by-temperature-band.png)

**03 — The drop by temperature band.** Below 18 °C a wet weekday loses
24% of its rides and a wet weekend day loses 31%. Above 24 °C the drop
is small. The warm weekend bar rests on only 4 wet days, so read it with
care.

## 9. Stations

Does the rain fall the same way across the city? I compared each station's
wet days with its own dry days in the same month, and kept only stations
that ran all 183 days and had at least 20,000 rides. That leaves 347
stations, holding 44% of all trips.

The median station loses 13.3% of its rides, close to the city figure of
14.7% measured the same way. But the range is wide, from −2.7% to −35.6%:

| Group of stations | Mean change |
|---|---:|
| Lowest casual share (9 to 15%) | −11.1% |
| Second (15 to 18%) | −12.9% |
| Third (18 to 20%) | −14.2% |
| Highest casual share (20 to 51%) | −17.4% |

Seven of the ten biggest losses are within two blocks of the Hudson, and
the ten smallest are Midtown offices and residential streets. The drop
follows the rider mix: the correlation between casual share and the size
of the drop is −0.65. A single station's rank is noisy, so read the
groups, not the order.

The full result is in
[`findings/02-station-level-rain.md`](findings/02-station-level-rain.md).

## 10. Bike type

The city runs classic bikes and pedal-assist e-bikes. E-bikes carry 70.2%
of all trips. Rain cuts both kinds, but not by the same amount. Month
matched, classic-bike rides fall 18.1% and e-bike rides 13.4%:

| Day kind | Classic change | E-bike change | Gap |
|---|---:|---:|---:|
| Weekday | −19.0% | −13.4% | 5.6 |
| Weekend | −15.4% | −13.5% | 1.8 |
| All days | −18.1% | −13.4% | 4.7 |

![Change in rides per day on wet days, classic bikes and e-bikes, by day kind](findings/figures/04-rain-drop-by-bike-kind.png)

**04 — The drop by bike kind.** Each pair of bars comes from the same days, so the
difference is the bike, not the weather. The gap is widest on weekdays and almost
gone at the weekend.

The gap is not a rider effect: it is 4.6 points inside member trips and
6.7 points inside casual trips. The direction holds in both halves of the
season. The cause is not in the file. E-bikes cost more per minute, and
that is one likely reason, but the trip data has no price and no record
of the bikes left at each dock.

The full result is in
[`findings/03-rain-by-bike-type.md`](findings/03-rain-by-bike-type.md).

## 11. Status

- [x] Download and convert six months (28,206,527 trips)
- [x] Weather data (183 days, 68 of them wet)
- [x] Database and views
- [x] Eight SQL questions, results in `data/results/`
- [x] Overview: [`findings/00-overview.md`](findings/00-overview.md)
- [x] Temperature control
- [x] Four charts
- [x] Finding note: [`findings/01-rain-and-ridership.md`](findings/01-rain-and-ridership.md)
- [x] Station analysis, and a check that it holds: [`findings/02-station-level-rain.md`](findings/02-station-level-rain.md)
- [x] Bike type analysis: [`findings/03-rain-by-bike-type.md`](findings/03-rain-by-bike-type.md)
