# Project 02 — Citi Bike and the weather

Work in progress. This file records the plan; results follow once the
data is loaded.

## 1. The question

Does the weather change how New Yorkers use Citi Bike?

Sub-questions:

1. How much does rain cut ridership, and does it cut commuter trips
   harder than weekend trips?
2. Does temperature matter more than rain, and where is the turning
   point?
3. Which stations lose the most rides on a wet day, and which keep
   going?

## 2. Data

| Source | What it gives | How it is fetched |
|---|---|---|
| Citi Bike trip data, public S3 bucket | Every trip: start and end time, start and end station, bike type, rider type | `python/01_fetch_month.py` |
| Open-Meteo archive API | Daily rain, temperature, wind for New York | `python/02_fetch_weather.py` |

Scope so far: **April to September 2025**, six months, about 5.1 GB to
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
python/04_charts.py               # figures
```

Run from this folder with `../venv/bin/python`.

## 5. Data notes found so far

- Timestamps in the trip files are already local New York time. No
  conversion is needed before joining to weather.
- Each monthly zip can contain more than one CSV. April had four.
- About 0.25% of rides have an empty end station. These are dropped from
  station-level results and kept for citywide counts.
- A handful of rides (101 in April) fall before the month starts.

## 6. First result

Six months loaded: **28,206,527 trips**, April to September 2025.

Average rides per day, wet day (1 mm or more of rain) against dry day:

| Day kind | Dry days | Wet days | Member change | Casual change | Total change |
|---|---:|---:|---:|---:|---:|
| Weekday | 81 | 50 | −13.1% | −21.4% | −14.6% |
| Weekend | 34 | 18 | −15.5% | −25.5% | −18.3% |

Rain costs more rides at the weekend, and it costs casual riders more
than members. That is the opposite of the guess that commuters suffer
most, so the note will report it as found and test the temperature
confound before saying more.

## 7. Status

- [x] Download and convert six months (28,206,527 trips)
- [x] Weather data (183 days, 96 of them wet)
- [x] Database and views
- [x] Two SQL questions, results in `data/results/`
- [ ] Temperature control, station analysis, charts, findings
