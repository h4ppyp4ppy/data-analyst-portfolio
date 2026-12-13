
# NYC 311 Service Request Analysis

## 1. Project Overview

This project analyses real public service requests submitted through NYC 311, New York City's non-emergency service request system.

The objective is to investigate service request patterns, compare recorded closure times, identify operational trends, and discover potential areas for improvement. Closure time is used throughout as a recorded administrative timestamp, not as evidence that a reported condition was resolved.

The analysis uses publicly available data from NYC Open Data.

## 2. Business Objectives

- Understand the volume and distribution of service requests.
- Identify the most frequently reported problems.
- Evaluate recorded closure times, within complaint type.
- Compare performance across agencies and boroughs.
- Identify seasonal and geographical patterns.
- Investigate unresolved requests and potential operational bottlenecks.

## 3. Research Questions

These follow the framing in §4.1: one primary question, the control it depends on, supporting descriptive questions, and two deferred questions that the single-month extract cannot answer.

**Primary question**

1. Do the five boroughs differ in recorded closure time once complaint type is held constant, and how much of any difference survives type reweighting and the exclusion of reporting anomalies?

**The control it depends on**

2. Which complaint types take longest to close, measured by median with p90 and share over 24 hours?
3. Which types generate the most requests, and how does the type mix differ by borough?

**Supporting descriptive questions**

4. What are the median and mean recorded closure times overall and by type? The median is the headline statistic; means are reported alongside it because long closures pull them upward.
5. Which agency handles each type? In this extract the mapping is one-to-one — `Noise - Residential` and `Illegal Parking` to NYPD, `HEAT/HOT WATER` to HPD — so agency comparisons are type comparisons.
6. What proportion of requests remain open at extract time, and of which type?

**Deferred until a longer extract exists**

7. How does the volume of service requests change over time? A single month supports no trend claim.
8. Are there seasonal patterns in service requests? Out of scope for January alone.

## 4. Data Source

NYC 311 Service Requests from 2020 to Present.

Source: NYC Open Data  
https://data.cityofnewyork.us/

The dataset contains real public service request records.

Due to its large size, the project retrieves a manageable selection of records through the NYC Open Data API.

The current extract covers January 2025, three complaint categories (`Noise - Residential`, `Illegal Parking`, `HEAT/HOT WATER`) and the five boroughs: 181,204 records across 15 partitions. Monthly and seasonal questions are deferred until a longer extract is built.

### 4.1 Analytical framing

The analysis rests on one substantive question, one required control, and two validity checks. They are not parallel findings: the control must be applied before the question can be answered, and the validity checks must be cleared before the answer can be trusted.

- **Substantive question — borough differences.** Do the five boroughs close requests at meaningfully different speeds once complaint type is held constant, and how much of any gap is a real borough effect?
- **Required control — complaint type.** `HEAT/HOT WATER` closes roughly 28× slower than `Illegal Parking` at the median, and the categories are distributed very unevenly across boroughs. Pooled borough numbers mostly measure complaint mix, so all borough comparisons are reported within category, with a type-standardised view alongside the raw one.
- **Validity check — reporting anomalies.** Precinct 47 accounts for 61% of all `Noise - Residential` records in a 13-day window, and a second 16-hour burst follows on 24–25 January. Borough results are reported with and without it; the same check applies to any time-of-week reading.
- **Validity check — what closure time measures.** A closure timestamp records that a ticket was closed, not that the condition was resolved, and no satisfaction or re-open field is used. Conclusions are scoped to recorded closure time throughout.

Volumes are reported as counts. The extract carries no population or housing-unit denominators, so borough volume is not interpreted as a per-capita rate.

## 5. Tools and Technologies

- Python 3, with pandas for data processing and NumPy for calculations.
- Matplotlib for the figures.
- `requests` for the NYC Open Data API.
- Git and GitHub for version control.

The analysis runs as scripts, not as a notebook, and it does not use SQL or a business-intelligence tool. See `requirements.txt` for the Python packages.

## 6. Project Workflow

1. Explore the source dataset and understand its structure.
2. Identify relevant columns and data types.
3. Retrieve the extract through the API.
4. Perform data quality checks.
5. Clean and prepare the data.
6. Run the exploratory analysis in Python.
7. Calculate the closure-time measures.
8. Build the figures.
9. Present findings and recommendations.

## 7. Deliverables

- Documented data source and extraction process (`data/README.md`).
- Python scripts that run from download to analysis dataset, in numbered order.
- Six figures, listed in §10.
- Two written findings, each with its sensitivity checks, plus a plain-language overview.
- `requirements.txt`, so the pipeline can be rebuilt.

## 8. Findings

New to the project? Read **[Overview — what this project does, in plain words](findings/00-overview.md)** first. It explains the question, both findings and the limits in about four minutes.

- **[Finding 01 — Precinct 47 dominates 2025 Bronx Noise - Residential data](findings/01-precinct-47-noise-anomaly.md)**
  About 43,000 `Noise - Residential` requests were recorded against Precinct 47 in the Bronx
  between 1 and 13 January 2025 — 93.6% of the borough's noise requests in that window, and
  roughly one every 26 seconds, evenly spread across all 24 hours. The signature (one descriptor,
  one submission channel, no day/night cycle) points to an automated or bulk filing source rather
  than resident behaviour, the ramp began in September 2024, and a second 16-hour burst on
  24–25 January repeats the signature. This is a data-quality issue, not a service-performance
  result: Bronx `Noise - Residential` volume and closure times for 2025 must be reported with and
  without this precinct.

- **[Finding 02 — Borough differences in closure time are mostly complaint mix](findings/02-borough-closure-time-analysis.md)**
  Raw median closure times rank Manhattan about 15× slower than Staten Island, but that ordering is
  largely explained by complaint-type composition: standardising each borough to the citywide
  complaint-type mix drops Manhattan from 25.13 h to 3.16 h and narrows the spread from 23.5 h to
  8.0 h, while the Bronx stays slowest because a single precinct's filing burst dominates its
  volume. Two within-category differences remain descriptively — a 1.8× spread in heat closure
  time (Manhattan 65.58 h vs Bronx 35.78 h) and a roughly 2× residual gap in Bronx noise — with no
  significance testing applied.

## 9. Project Status

Extraction, validation and analysis are complete for January 2025: three categories × five
boroughs, 181,204 records. The primary research question is answered in Finding 02, and every table
in Finding 02 reproduces from the pipeline. The borough comparison, including the standardised
view (sections 2b–2d) and the weekday-by-date check (section 5d), runs from
`python/11_eda_january_2025.py`. The six figures come from `python/13` to `python/18`. The
data-quality finding is documented in Finding 01 and is carried into the analysis design.

Scope limits: one month of data, so no trend or seasonal claim is made, and no significance
testing is applied to any difference.

## 10. Figures

All figures are in `findings/figures/`. Script 13 makes figure 01; scripts 14 to 18 make
figures 02 to 06.

| Figure | Shows |
|---|---|
| [01 — P47 noise requests by day](findings/figures/01-p47-noise-by-date.png) | Daily `Noise - Residential` volume in the Bronx, with both burst windows shaded. Supports Finding 01. |
| [02 — Raw vs standardised median by borough](findings/figures/02-borough-raw-vs-standardised-median.png) | Raw and type-standardised median closure time for each borough. Supports Finding 02 §4.2. |
| [03 — Closure time by category and borough](findings/figures/03-closure-time-by-category-and-borough.png) | Median closure time for each complaint type in each borough. Supports Finding 02 §4.1. |
| [04 — Noise closure time distribution](findings/figures/04-noise-closure-time-distribution.png) | Distribution of recorded closure times for `Noise - Residential`. |
| [05 — Illegal parking closure time distribution](findings/figures/05-illegal-parking-closure-time-distribution.png) | Distribution of recorded closure times for `Illegal Parking`. |
| [06 — Heat/hot water closure time distribution](findings/figures/06-heat-hot-water-closure-time-distribution.png) | Distribution of recorded closure times for `HEAT/HOT WATER`. |