# Finding 01 — Precinct 47 dominates 2025 Bronx Noise - Residential data

**Status:** Confirmed data-quality issue. Affects the project's borough comparison.
**Dataset:** NYC 311 Service Requests from 2020 to Present (`erm2-nwe9`)
**Figures verified:** 29 November 2026 (§3.1–3.6, by direct API query), 30 November 2026 (§3.7) and 2 December 2026 (§3.6–3.8, re-derived from the January 2025 extract after the second burst was found)
**Scope of this note:** `complaint_type = 'Noise - Residential'`, Bronx, 2023–2025

---

## 1. Summary

About 43,000 `Noise - Residential` requests were recorded against **Precinct 47** in the Bronx in the first 13 days of January 2025 — roughly **93.6% of all Bronx noise requests** in that window, and **one request every 26 seconds**, evenly spread across all 24 hours of the day.

This is not a neighbourhood filing more complaints. It is the signature of a single automated or bulk submission source. The pattern is:

- essentially one descriptor (99.8% `Loud Music/Party`),
- essentially one channel (99.6% `MOBILE`),
- no day/night cycle at all,
- and no counterpart in 2023 or 2024.

The stream does not stop cleanly at mid-January either. On 24–25 January the same signature returns for 16 hours — 2,483 requests between 10:00 on the 24th and 02:00 on the 25th, 99.9% `Loud Music/Party` and 99.8% `MOBILE`. Outside the two bursts the precinct returns to ordinary volume, ordinary channel mix and ordinary filing behaviour (§3.8).

**Consequence for the project:** the Bronx's 2025 volume and closure-time statistics are a measurement of one filing process, not of service demand or NYPD performance. Any borough comparison that includes 2025 Bronx data without handling this will describe the submission source, not the borough's service performance. The size and direction of the effect on closure-time rankings has to be measured explicitly, not assumed (§3.7, §5).

---

## 2. The question this note answers

During exploratory work the Bronx appeared to have far more noise complaints than the other boroughs, and far faster closure times. Before treating that as a finding, the question was:

> Is the early-January 2025 Bronx concentration in Precinct 47 normal for that precinct, or is it specific to that one window?

It is specific. The next section shows the same window in the two preceding years.

---

## 3. Evidence

### 3.1 The same 13-day window, three years

`Noise - Residential`, Bronx, created 1–13 January:

| Year | Bronx total | Precinct 47 | P47 share |
|---|---:|---:|---:|
| 2023 | 2,402 | 158 | 6.6% |
| 2024 | 2,400 | 192 | 8.0% |
| **2025** | **46,060** | **43,107** | **93.6%** |

The Bronx total is flat in 2023 and 2024 (2,402 vs 2,400) and then multiplies by about **19×** in 2025. Precinct 47's count multiplies by **224×** against 2024. The rest of the borough barely moves: excluding P47, the window holds 2,244 requests in 2023, 2,208 in 2024 and 2,953 in 2025.

The concentration does not decay smoothly after mid-January. The 14–31 January figure of 2,741 requests (41.4% of the borough's 6,628) is mostly a *second* burst: 2,483 of those 2,741 (90.6%) fall in one 16-hour window from 10:00 on 24 January to 02:00 on 25 January (§3.8). Outside that window Precinct 47 holds 258 of 3,949 requests (6.5%) — back in line with the 6.6% and 8.0% it held in the same dates in 2023 and 2024.

### 3.2 The increase is noise-specific

All complaint types in Precinct 47, 1–13 January:

| Year | P47, all complaint types | P47, Noise - Residential | Noise share |
|---|---:|---:|---:|
| 2023 | 2,379 | 158 | 6.6% |
| 2024 | 2,553 | 192 | 7.5% |
| **2025** | **46,038** | **43,107** | **93.6%** |

The precinct's total request volume is ordinary and flat until 2025, and then the entire increase is noise. This rules out "Precinct 47 genuinely has more problems" in any general sense: the growth is confined to one complaint type.

### 3.3 One descriptor, one channel

Precinct 47, `Noise - Residential`, 1–13 January 2025 (`n = 43,107`):

| Descriptor | Count | Share |
|---|---:|---:|
| Loud Music/Party | 43,016 | 99.8% |
| Banging/Pounding | 76 | 0.2% |
| Loud Talking | 11 | <0.1% |
| Loud Television | 4 | <0.1% |

| Channel | Count | Share |
|---|---:|---:|
| MOBILE | 42,949 | 99.6% |
| ONLINE | 113 | 0.3% |
| PHONE | 45 | 0.1% |

For scale, a normal Bronx precinct in the same month (Precinct 44, January 2025) splits across ONLINE 44.1%, MOBILE 30.4% and PHONE 25.5%. Real residents use several channels; this stream uses one.

### 3.4 No day/night cycle

Requests per hour of day:

| Slice | Min hour | Max hour | Max ÷ min |
|---|---:|---:|---:|
| **P47, 1–13 Jan 2025** | **1,520** | **1,944** | **1.28** |
| Bronx excl. P47, Jan 2025 | 111 | 599 | 5.40 |
| Precinct 44, Jan 2025 | 16 | 86 | 5.38 |

Residential noise has a strong daily rhythm — it is quiet in the early morning and busiest in the evening. Both comparison slices show that rhythm, with a 5.4× swing and an overnight trough. Precinct 47's burst shows none: every hour is within 1.28× of every other hour, including 3 a.m. and 6 a.m.

For contrast, the *same precinct* outside both bursts does show the normal rhythm. Its 258 non-burst records in 14–31 January run at 2–9 per hour between 03:00 and 09:00 and peak at 17–35 per hour between 22:00 and 01:00. The flat behaviour belongs to the bursts, not to the precinct — which is why the second half of January as a whole is the wrong comparison slice: 90.6% of those records are a second burst, not a baseline (§3.8).

### 3.5 The ramp is visible from September 2024

Precinct 47, `Noise - Residential`, monthly:

| Month | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Jan | 396 | 519 | **45,848** |
| Feb | 1,298 | 432 | 4,873 |
| Mar | 686 | 529 | 3,022 |
| Apr | 802 | 872 | 1,880 |
| May | 1,832 | 750 | 702 |
| Jun | 876 | 2,151 | 676 |
| Jul | 920 | 2,522 | 689 |
| Aug | 885 | 2,352 | 1,377 |
| Sep | 705 | **16,560** | 7,064 |
| Oct | 487 | 9,007 | 19,240 |
| Nov | 444 | 12,992 | 15,229 |
| Dec | 449 | 21,120 | 30,385 |
| **Total** | **9,780** | **69,806** | **130,985** |

Two things stand out beyond the January spike. First, the increase begins in September 2024 — from hundreds a month to 16,560 — so January 2025 is the peak of a trend that started four months earlier, not a sudden one-off. Second, P47's volume is now *higher in winter than in summer*, which is the inverse of normal residential-noise seasonality (complaints peak in warm months when windows are open).

### 3.6 Closure time in the bursts and outside them

Precinct 47, `Noise - Residential`, 2025:

| Window | Requests | With closure date | Mean (h) | Median (h) |
|---|---:|---:|---:|---:|
| 1–13 Jan burst | 43,107 | 43,107 (100%) | 8.88 | 5.88 |
| 24–25 Jan burst | 2,483 | 2,483 (100%) | 13.96 | 14.19 |
| 14–31 Jan outside both bursts | 258 | 258 (100%) | 11.56 | 10.15 |

The 14–31 January period is split because 90.6% of it is a second burst on 24–25 January (§3.8). Treating it as one window would report that burst's duration as the precinct's baseline.

Three observations. Every record in every window has a closure timestamp, so there is no unresolved tail to explain (33 early-January Precinct 47 records carry status `Unspecified` rather than `Closed`, but all have closed dates). The 1–13 January burst closes *faster* than the precinct's non-burst baseline (median 5.88 h vs 10.15 h), with mean below median — a left-skewed distribution, i.e. a mass of very fast closures. The 24–25 January burst does not share that speed: its median of 14.19 h is *slower* than the baseline, and its mean sits just under its median. The two bursts share a composition and a filing rate, not a closure-time profile.

This matters because the early-January burst does not distort closure times by adding slow, neglected requests. It distorts them by adding tens of thousands of records that are fast by the precinct's own standard but still slower than the rest of the Bronx (2.09 h median for other precincts in the same window — see §3.7). Because those records are 93.6% of the borough's early-January noise volume, the Bronx's January statistic measures the burst's distribution, not the rest of the borough's. The direction of that effect on a five-borough ranking has to be computed, not assumed. The 24–25 January burst pulls the other way — 2,483 records at a median of 14.19 h, against 1.98 h for other Bronx precincts in the same period (§3.7) — so in the second half of January the burst inflates the borough figure rather than deflating it.


### 3.7 Closure time: Precinct 47 vs other Bronx precincts

To investigate whether the unusual Precinct 47 pattern also affects recorded closure times, the January dataset was divided into four groups:

- Precinct 47, 1–13 January
- Other Bronx precincts, 1–13 January
- Precinct 47, 14–31 January
- Other Bronx precincts, 14–31 January

All 52,688 records in the January Bronx extract were included in this comparison. All had valid creation and closure timestamps.

#### Results

| Period | Precinct group | Requests | Mean (h) | Median (h) | Min (h) | Max (h) |
|---|---|---:|---:|---:|---:|---:|
| 1–13 Jan | Precinct 47 | 43,107 | 8.88 | 5.88 | 0.00 | 119.04 |
| 1–13 Jan | Other precincts | 2,953 | 4.04 | 2.09 | 0.01 | 62.67 |
| 14–31 Jan | Precinct 47 | 2,741 | 13.73 | 13.95 | 0.06 | 44.30 |
| 14–31 Jan | Other precincts | 3,887 | 3.42 | 1.98 | 0.01 | 38.86 |

#### Key observations

**1. Precinct 47 has higher recorded closure times in both periods.**

During 1–13 January, Precinct 47's median was 5.88 hours, compared with 2.09 hours for other Bronx precincts.

During 14–31 January, the grouped difference was larger: 13.95 hours versus 1.98 hours — but that Precinct 47 figure is mostly the 24–25 January burst (observation 3).

**2. The gap survives removing both bursts — but on a small sample.**

Outside the bursts, Precinct 47's 258 records have a median of 10.15 hours against 1.98 hours for other Bronx precincts in the same period. The direction matches the burst windows, but 258 records are not enough to treat the size of that gap as stable.

**3. The 14–31 January Precinct 47 row is not a baseline.**

Its median of 13.95 hours is almost entirely the 24–25 January burst (2,483 of 2,741 records, median 14.19 h). Outside both bursts the precinct's 258 records have a median of 10.15 hours, against 1.98 hours for other Bronx precincts in the same period.

So the increase from 5.88 to 13.95 hours in this table is not the precinct slowing down; it is the second burst replacing the first as the dominant slice (§3.8). The comparison that does survive is the one in observation 1: Precinct 47 sits above the other Bronx precincts in both periods, by 3.79 hours in the first and by 8.17 hours in the second (10.15 h vs 1.98 h).

#### Interpretation

The results reveal two separate patterns:

- A highly unusual concentration of submissions in Precinct 47 during early January.
- Higher recorded closure times in Precinct 47 than in other Bronx precincts during both January periods.

The early-January burst has shorter recorded closure times than Precinct 47's own non-burst baseline (5.88 h vs 10.15 h), yet longer ones than other Bronx precincts over the same early-January days (5.88 h vs 2.09 h). The 24–25 January burst reverses the first half of that comparison: at 14.19 h it is slower than the baseline, and it is slower than the other precincts than the first burst was.

This distinction is important. The bursts change the distribution and volume of requests, but their effect on the Bronx's overall closure-time ranking against other boroughs must be calculated explicitly.

These findings are descriptive. They do not establish why the differences exist or demonstrate that one precinct or agency performs better or worse.

#### Data-quality note

The January Bronx extract contains 52,688 records, including 52,655 with status `Closed` and 33 with status `Unspecified`.

All 52,688 records have recorded creation and closure timestamps. The closure-time comparison therefore uses valid timestamp pairs, including the 33 records with unspecified status.

Minimum values displayed as 0.00 hours are rounded to two decimal places and should not automatically be interpreted as exactly zero elapsed time.

### 3.8 The second burst, 24–25 January

Precinct 47, `Noise - Residential`, requests per day, 14–31 January 2025:

| Date | Requests | Date | Requests |
|---|---:|---|---:|
| 14 Jan | 12 | 23 Jan | 18 |
| 15 Jan | 7 | **24 Jan** | **2,356** |
| 16 Jan | 3 | 25 Jan | 150 |
| 17 Jan | 13 | 26 Jan | 26 |
| 18 Jan | 17 | 27 Jan | 19 |
| 19 Jan | 29 | 28 Jan | 6 |
| 20 Jan | 27 | 29 Jan | 6 |
| 21 Jan | 8 | 30 Jan | 16 |
| 22 Jan | 15 | 31 Jan | 13 |

Every day in the window holds between 3 and 29 requests except 24 and 25 January. And 134 of the 150 records dated 25 January are created between 00:00 and 02:00 — the continuation of the previous day's block. The window from 10:00 on 24 January to 02:00 on 25 January therefore contains **2,483** records, **90.6%** of all Precinct 47 noise requests in the second half of January.

Composition places it with the January burst rather than with the surrounding days:

| Property | 1–13 Jan burst | 24–25 Jan burst | 14–31 Jan outside bursts |
|---|---:|---:|---:|
| Requests | 43,107 | 2,483 | 258 |
| `Loud Music/Party` | 99.8% | 99.9% | 39.1% |
| `MOBILE` | 99.6% | 99.8% | 19.4% |
| Average rate (requests/h) | 138 over 24 h | 155 over 16 h | 0.6 over 24 h |
| Median closure (h) | 5.88 | 14.19 | 10.15 |

The two bursts differ in shape. The first fills every hour of the day almost evenly (§3.4); the second is a single block that starts at 10:00 on 24 January (2 records in the 01:00 hour and 5 in the 09:00 hour precede it), runs at 151–228 per hour through 23:00, and spills 72 and 62 records into the first two hours of the 25th. It is a tool switched on for an afternoon, not a round-the-clock stream.

They also differ in recorded closure time — median 5.88 h for the first burst, 14.19 h for the second. Every record of the second burst has status `Closed`, and only 2 of the 2,483 close on 24 January itself, so the difference is in how the records were handled, not in whether the same filing process produced them.

The remaining 258 records are what the precinct looks like when no burst is running: mixed descriptors (`Banging/Pounding` 53.1%, `Loud Music/Party` 39.1%) and mixed channels (`ONLINE` 49.6%, `PHONE` 31.0%, `MOBILE` 19.4%), with the normal evening/overnight peak (§3.4). That is 6.5% of the borough's noise requests over the same days, close to the 6.6% and 8.0% Precinct 47 held in the equivalent 2023 and 2024 windows (§3.1). The precinct's ordinary share of Bronx noise did not change; only the burst windows did.

**Consequence for the exclusion flag.** `in_p47_burst` covers both windows — 1–13 January and 10:00 on 24 January to 02:00 on 25 January — so it flags 45,590 of the precinct's 45,848 records. Without the second window the "post-burst baseline" would be 90.6% burst. `python/12_build_analysis_dataset.py` also writes `p47_period` (`1-13 Jan burst`, `24-25 Jan burst`, `outside bursts`) for period reporting, and validates that the flag and the periods agree.

![Precinct 47 noise - residential requests per day, January 2025, with both burst windows shaded](figures/01-p47-noise-by-date.png)

Precinct 47 `Noise - Residential` requests per day, January 2025, with both burst windows shaded. Dark bars are records filed inside a burst window, grey bars are the precinct's ordinary traffic. The two windows are the 43,107 records of 1–13 January and the 2,483 records of 10:00 on 24 January to 02:00 on 25 January; the remaining 258 records are spread over the other 18 days. Generated by `python/13_chart_p47_noise_by_date.py`.

---

## 4. What this most likely is

The combination — 43,000 requests in 13 days, one descriptor, one mobile channel, uniform around the clock, no seasonal sense, and a ramp starting in September 2024 — is consistent with a **single automated or bulk filing source**, such as an integration, script or repeat-submission tool pointed at the 311 API or mobile channel, targeting one precinct.

This is an inference from the record pattern, not a confirmed fact. NYC 311 does not publish submitter identity, IP or device identifiers, so the dataset cannot confirm who or what is filing. What the data does establish is the pattern itself, and that it is not ordinary resident behaviour.

The second burst strengthens the inference. The same signature returns after ten quiet days, at 155 requests an hour, for exactly one afternoon — which a change in neighbourhood behaviour does not do, and a tool being switched back on does.

The `MOBILE` channel label is worth noting: bulk API-style submissions are normally recorded as `ONLINE`, so either the tool is imitating the app, or the channel field reflects the originating platform rather than the filing method. Do not over-read the channel as proof of app usage.

---

## 5. Why this matters for the project

The project's planned analysis compares closure times for the same request types across the five boroughs. Precinct 47 breaks that comparison for `Noise - Residential` in 2025 in two directions at once:

1. **Volume.** P47 holds 130,985 of the Bronx's 209,244 noise requests for 2025 (62.6%). The 1–13 January burst alone is 20.6% of the borough's entire year, and 81.8% of Bronx January. A second, 16-hour burst on 24–25 January adds 2,483 records (§3.8).
2. **Duration.** The 1–13 January burst does not make the Bronx look faster. Its median closure time (5.88 h) is shorter than Precinct 47's own non-burst baseline (10.15 h) but longer than the 2.09 h of other Bronx precincts in the same window (§3.7–3.8). Since it holds 93.6% of the borough's early-January noise records, the borough statistic is close to the burst's own distribution rather than the rest of the borough's, and the net effect on a five-borough ranking must be computed with and without these records.

---

## 6. Recommended handling

For the current scope (three categories × January 2025 × five boroughs):

1. **Report the exclusion, do not hide it.** Present `Noise - Residential` results twice — with and without Precinct 47 — and label the difference. The gap between those two versions *is* the finding.
2. **Do not delete the records** from the raw extract. Keep them, flag them with a boolean exclusion column covering *both* burst windows — 1–13 January and 24–25 January (§3.8) — and let the analysis decide. The flag in the current dataset covers the first window only. The project's own data documentation already commits to investigating unusual observations rather than removing them automatically (§9), and this is the case that rule was written for.
3. **Add a volume sanity check to the validation script** so the issue cannot reappear silently: per borough × complaint type × month, flag any partition whose largest single `police_precinct` holds more than, say, 20–25% of rows. Normal precinct concentration does not approach this.
4. **Keep the other two categories as the comparison backbone.** `Illegal Parking` and `HEAT/HOT WATER` are unaffected by this issue and carry the borough comparison.
5. **Use the metric that survives.** Median closure time is more robust than mean here, but neither is safe in Bronx January noise while the burst is included — flag first, then compute.

---

## 7. Limitations

- **Figures move.** The dataset is updated daily and late-arriving or corrected records change counts. All numbers above were pulled on 29 November–2 December 2026 and should be re-verified at extraction time, not quoted from this note into the final deliverable.
- **No 2019 comparison.** The dataset contains no records before 2020 — a query for 2019 returns zero for every complaint type citywide. That zero is a coverage boundary of this dataset, not evidence of a quiet year.
- **Cause is inferred, not proven.** The dataset supports "not normal resident behaviour", not "filed by X".
- **The non-burst baseline rests on 258 records.** Precinct 47's post-burst medians in §3.6 and §3.7 come from 18 days of ordinary traffic. They are usable as a comparison but not as a precise estimate, and they move more under late-arriving records than the burst figures do.
- **Burst boundaries are chosen, not published.** The 24–25 January window is defined here as 10:00 on the 24th to 02:00 on the 25th because that is where the daily counts jump and fall back. A different cut-off moves the count slightly; it does not change the picture.
- **Borough totals in §5** use the 209,244 Bronx count from `data/README.md` §6, recorded during earlier exploration; the January figures here are freshly queried, so the two are not from a single snapshot.
- **Not checked yet:** whether other boroughs contain their own single-precinct concentration. This would strengthen or qualify §5.

---

## 8. Reproduce

### 8.1 The 13-day counts

```python
import requests

B = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
BASE = "complaint_type='Noise - Residential' AND borough='BRONX'"

def count(where):
    r = requests.get(B, params={"$select": "count(*)", "$where": where}, timeout=60)
    r.raise_for_status()
    return int(r.json()[0]["count"])

for year in (2023, 2024, 2025):
    w = f"{BASE} AND created_date >= '{year}-01-01T00:00:00' AND created_date < '{year}-01-14T00:00:00'"
    total = count(w)
    p47 = count(w + " AND police_precinct='Precinct 47'")
    print(year, total, p47, round(100 * p47 / total, 1))
```

Note that `police_precinct` values are strings and include the word, e.g. `'Precinct 47'`. Matching on `'47'` returns nothing.


### 8.2 The precinct closure-time comparison

The analysis was performed using Python and Pandas.
The complete validation and analysis script is maintained in the project's python/ directory.

The following analysis uses the downloaded January 2025 Bronx
Noise - Residential dataset:

`data/raw/january_2025/noise_residential_bronx.csv`

It compares Precinct 47 with all other Bronx precincts
across two periods: January 1–13 and January 14–31.

That version groups the whole of 14–31 January together, which mixes the
24–25 January burst into the "later January" figure. The split used in §3.6
and §3.8 is reproduced in §8.3.

```python
import pandas as pd

# Load the raw dataset
df = pd.read_csv(
    "data/raw/january_2025/noise_residential_bronx.csv",
    dtype={"unique_key": "string"}
)

# Convert timestamps
df["created_date"] = pd.to_datetime(df["created_date"])
df["closed_date"] = pd.to_datetime(df["closed_date"])

# Calculate recorded closure time in hours
df["elapsed_hours"] = (
    df["closed_date"] - df["created_date"]
).dt.total_seconds() / 3600

# Divide records into two periods
df["period_group"] = "January 14-31"

df.loc[
    df["created_date"] < pd.Timestamp("2025-01-14"),
    "period_group"
] = "January 1-13"

# Separate Precinct 47 from other precincts
df["precinct_group"] = df["police_precinct"].apply(
    lambda x: (
        "Precinct 47"
        if x == "Precinct 47"
        else "Other precincts"
    )
)

# Calculate descriptive statistics
comparison = df.groupby(
    ["period_group", "precinct_group"]
)["elapsed_hours"].agg(
    ["count", "mean", "median", "min", "max"]
).round(2)

print(comparison)
```

### 8.3 Splitting out the 24–25 January burst

Run the §8.2 block first, then continue with the same `df`:

```python
# Precinct 47 only, 14-31 January, with a date column
p47 = df[df["precinct_group"] == "Precinct 47"].copy()
p47["date"] = p47["created_date"].dt.date
late = p47[p47["period_group"] == "January 14-31"]
print(late.groupby("date").size())

# The burst window and the two slices
burst2 = (
    (late["created_date"] >= pd.Timestamp("2025-01-24 10:00"))
    & (late["created_date"] < pd.Timestamp("2025-01-25 02:00"))
)

for label, slice_ in (
    ("24-25 Jan burst", late[burst2]),
    ("14-31 Jan outside bursts", late[~burst2]),
):
    print(
        label,
        len(slice_),
        round(slice_["elapsed_hours"].median(), 2),
        round(slice_["elapsed_hours"].mean(), 2),
    )
```

Expected output: daily counts of 3–29 on every day except 24 January
(2,356) and 25 January (150); a burst slice of 2,483 records with median
14.19 h and mean 13.96 h; and a remaining slice of 258 records with median
10.15 h and mean 11.56 h.
