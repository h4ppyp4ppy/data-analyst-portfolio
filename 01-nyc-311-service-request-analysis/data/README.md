
# Data Source and Documentation

## 1. Source

**NYC 311 Service Requests from 2020 to Present**

Official source:
https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9

Dataset ID: `erm2-nwe9`

## 2. Dataset Overview

- Approximately 23.2 million records at the time of initial research.
- 44 columns at the time of initial research.
- Updated daily.
- Each row represents one service request.
- Data is publicly available.

The dataset contains information about public service requests submitted through New York City's 311 system.

## 3. Key Fields

| Field | Description |
|---|---|
| unique_key | Unique request identifier |
| created_date | Request creation date |
| closed_date | Request closure date |
| agency | Responsible agency |
| agency_name | Full agency name |
| complaint_type | Problem category |
| descriptor | Problem detail |
| status | Request status |
| due_date | Expected update date |
| borough | Geographical area |
| open_data_channel_type | Submission channel |

## 4. Data Access

The dataset is accessed through the NYC Open Data API.

Because the original database contains millions of records, the project uses API queries to retrieve selected records rather than downloading the entire database.

For larger datasets, records will be retrieved in batches and saved locally as CSV files.

## 5. Current Analysis Scope

The current extract supports a January 2025 comparison:

- Period: 1–31 January 2025 (`created_date`).
- Complaint categories: `Noise - Residential`, `Illegal Parking`, `HEAT/HOT WATER`.
- Boroughs: Bronx, Brooklyn, Manhattan, Queens and Staten Island.
- Status: all statuses are retained. Closure-time statistics use records with a closure timestamp; open records are counted by volume but excluded from duration statistics.
- Size: 181,204 records across 15 category × borough partitions.

The original plan was a full-year `Noise - Residential` extract. The January 2025 three-category scope was adopted for the first EDA because it supports a controlled borough comparison and keeps the extract small enough to validate end to end. Seasonality and full-year trends are out of scope until a longer extract is built.

## 6. Current Extract

Counts by category and borough, as extracted on 30 November 2026:

| Category | Bronx | Brooklyn | Manhattan | Queens | Staten Island | Total |
|---|---:|---:|---:|---:|---:|---:|
| Noise - Residential | 52,688 | 7,114 | 5,666 | 4,728 | 640 | 70,836 |
| Illegal Parking | 5,921 | 17,849 | 4,903 | 13,285 | 1,181 | 43,139 |
| HEAT/HOT WATER | 25,341 | 16,794 | 15,538 | 8,927 | 629 | 67,229 |
| **Total** | **83,950** | **41,757** | **26,107** | **26,940** | **2,450** | **181,204** |

The source dataset is updated daily. These counts describe the snapshot used for the current analysis; if the extract is rebuilt, the counts and the analysis results must be regenerated rather than reused.

## 7. Data Extraction

The January 2025 extract was retrieved using the NYC Open Data API.

To manage the volume of data:

- Records are downloaded in batches of 1,000.
- A fixed set of columns is selected through the API.
- Each category × borough combination is saved as its own CSV in `data/raw/january_2025/`.
- Partitions are combined into `data/processed/january_2025_master.csv` and prepared for analysis in `data/processed/january_2025_analysis.csv`.
- The extraction date and query parameters are recorded in the scripts.

### Fields Extracted

- unique_key
- complaint_type
- borough
- agency
- status
- created_date
- closed_date
- police_precinct
- descriptor
- open_data_channel_type

### Rebuild Sequence

1. `python/07_download_january_2025.py` — download the 15 partitions.
2. `python/09_combine_january_2025.py` — combine and validate the master dataset.
3. `python/10_validate_master_dataset.py` — profile the master dataset.
4. `python/12_build_analysis_dataset.py` — add analysis flags and closure-time fields.
5. `python/11_eda_january_2025.py` — run the analysis on that dataset.
6. `python/13` to `python/18` — build the figures in `findings/figures/`.

## 8. Analysis Scope (January 2025)

The exploratory analysis covers:

1. Number of requests by category and borough.
2. Mean and median recorded closure time.
3. First and third quartiles and interquartile range.
4. Distribution of closure times, including outliers and unusually long durations.
5. Differences in closure times between boroughs for the same category.
6. `Noise - Residential` results with and without Precinct 47, reported side by side.
7. Descriptor and submission-channel mix by category and borough.
8. Day-of-week and hour-of-day patterns within January.
9. Share of requests still open, by category and borough.
10. Agency mix within each category.

The results are reported in `findings/`. Monthly and seasonal trends are not answerable with a one-month extract and are deferred.

## 9. Data Quality Considerations

The following checks are performed:

- Identify duplicate request identifiers.
- Check for missing values.
- Validate creation and closure timestamps.
- Check that closure dates are not earlier than creation dates.
- Investigate unusually long recorded closure times.
- Exclude unspecified boroughs from geographical comparisons.
- Check the distribution of records across boroughs and months.
- Account for New York time zones and daylight-saving changes.

Unusual observations will be investigated rather than automatically removed.

- Records with identical creation and closure timestamps are retained and disclosed rather than automatically removed; they are reviewed in sensitivity analysis.

### Analysis Conventions

The prepared dataset (`data/processed/january_2025_analysis.csv`) adds these columns:

| Column | Definition |
|---|---|
| `elapsed_hours` | `closed_date - created_date` in hours; missing when there is no closure date |
| `has_closed_date` | True when `closed_date` is present |
| `duration_eligible` | `has_closed_date` and `elapsed_hours >= 0`; the basis for all closure-time statistics |
| `is_p47_noise` | `complaint_type = 'Noise - Residential'` and `police_precinct = 'Precinct 47'` |
| `in_p47_burst` | `is_p47_noise` and created before 14 January 2025, or created 10:00 on 24 January to 02:00 on 25 January 2025 (start inclusive, end exclusive) |
| `p47_period` | `1-13 Jan burst`, `24-25 Jan burst` or `outside bursts` for `is_p47_noise` records; missing otherwise |

Rules:

- Open records (no `closed_date`) are counted in volume statistics but excluded from closure-time statistics. They are never dropped from the dataset.
- Records with status `Unspecified` are retained when they have a closure timestamp, and their status is disclosed in duration results.
- `Noise - Residential` results are reported twice — with and without `is_p47_noise` — because of the anomaly below. The flag is applied at analysis time; no raw records are deleted.

### Known Data Quality Issue

One such observation has already been investigated and documented. In the Bronx, about 43,000
`Noise - Residential` requests were recorded against Precinct 47 between 1 and 13 January 2025 —
93.6% of the borough's noise requests for that window, submitted through a single channel with a
single descriptor and no day/night variation. The pattern indicates an automated or bulk filing
source and makes 2025 Bronx noise figures unrepresentative of service demand.

These records are retained, not deleted. They must be excluded (or reported separately) in any
borough comparison of volume or closure time. See
[Finding 01 — Precinct 47 dominates 2025 Bronx Noise - Residential data](../findings/01-precinct-47-noise-anomaly.md)
for the evidence, the query to reproduce it, and the recommended handling.

## 10. Existing Pilot Dataset

An earlier 100-record pilot extract (`noise_residential_2025_pilot.csv`) was used for initial Python and Pandas practice. The records were selected chronologically and cover approximately 18 minutes on January 1, 2025.

The pilot was used to practise API retrieval, CSV export, Pandas inspection, date conversion, elapsed-time calculations, descriptive statistics, histograms and grouping by borough.

**Important:** The pilot was a temporary practice file, is not part of the current January 2025 extract, and is not used to draw any conclusion about service performance.

## 11. Data Storage

The project organises data into two folders:

- `raw/january_2025/` — 15 downloaded partition files, one per category × borough.
- `processed/january_2025_master.csv` — combined, validated master dataset.
- `processed/january_2025_analysis.csv` — master plus analysis flags and `elapsed_hours`.

Downloaded CSV files are kept locally and excluded from GitHub. Data sources and extraction methods are documented in this repository, and the rebuild sequence is listed in §7.

## 12. Project Status

**Current stage:** complete for January 2025. The extract has 15 partitions and 181,204 records, combined and validated. Analysis conventions and flags are implemented in `python/12_build_analysis_dataset.py`. The analysis runs in `python/11_eda_january_2025.py`, and the results are written up in Finding 01 and Finding 02.

**Next stage:** none for this extract. A longer extract is needed before monthly or seasonal questions.

