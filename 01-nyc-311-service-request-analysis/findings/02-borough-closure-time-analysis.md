# Finding 02 — Borough differences in closure time are mostly complaint mix

**Status:** Analysis narrative. Answers the project's primary research question.
**Dataset:** NYC 311 Service Requests from 2020 to Present (`erm2-nwe9`), January 2025 extract
**Figures verified:** 2 December 2026, from `data/processed/january_2025_analysis.csv`
**Scope of this note:** `Noise - Residential`, `Illegal Parking`, `HEAT/HOT WATER` × five boroughs, January 2025

---

## 1. Summary

Ranking the boroughs on raw median closure time puts Manhattan about **15× slower** than Staten Island (25.13 h against 1.65 h). That ranking largely reflects complaint-type composition.

The three complaint types in this extract differ enormously in closure time — `HEAT/HOT WATER` closes about **28× slower** than `Illegal Parking` at the median — and the types are distributed very unevenly across boroughs. Standardising every borough to the citywide type mix and taking the median of the reweighted distribution collapses the spread: Manhattan falls from 25.13 h to **3.16 h**, the other four boroughs move by less than an hour, and the range narrows from 23.5 h to 8.0 h. Manhattan's raw ranking was largely explained by its complaint-type composition.

Two notable within-category differences remain in the descriptive analysis: Manhattan has the highest observed median for `HEAT/HOT WATER` (65.58 h against Bronx 35.78 h), and Bronx `Noise - Residential` keeps a higher median after Precinct 47 is excluded (2.04 h against 0.87–1.16 h). Neither is established as a borough effect. No significance testing was run, and descriptor mix, precinct workload and dispatch practice are not controlled. The Bronx is also still the slowest borough after standardisation (10.08 h), and it stays slowest when the two Precinct 47 filing bursts are excluded (5.93 h). Part of its gap comes from the reporting anomaly documented in [Finding 01](01-precinct-47-noise-anomaly.md); the remainder is not explained by this dataset.

**Consequence for the project:** any borough ranking built on pooled 311 closure times is unreliable until it is conditioned on complaint type and checked for reporting spikes. Borough comparisons in this project are reported within category, with a standardised view alongside the raw one.

---

## 2. The question this note answers

> Do the five boroughs differ in recorded closure time once complaint type is held constant — and how much of any difference survives type reweighting and the exclusion of reporting anomalies?

This follows the framing in the project README (§4.1): one substantive question, one required control, and two validity checks. The control is applied in §3, the comparison is made in §4, and the checks are in §6.

Scope and exclusions: 181,204 requests. 181,153 are marked `Closed` and 33 are marked `Unspecified`; all 181,186 of those carry a usable creation and closure timestamp and stay in the duration analysis. The duration analysis includes the 33 `Unspecified` records because they have valid creation and closure timestamps. The remaining 18 records are `Open`, have no closure timestamp, and are excluded from every duration calculation. Every figure describes **recorded closure time** — an administrative timestamp — and not the resolution of the reported condition.

---

## 3. The control: complaint type

Recorded closure time by complaint type, all boroughs pooled:

| Complaint type | Requests | Median | p90 | p99 | Share over 24 h |
|---|---:|---:|---:|---:|---:|
| `HEAT/HOT WATER` | 67,211 | 45.52 h | 90.17 h | 124.41 h | 76.8% |
| `Noise - Residential` | 70,836 | 3.50 h | 17.59 h | 36.98 h | 5.3% |
| `Illegal Parking` | 43,139 | 1.63 h | 7.67 h | 25.48 h | 1.1% |

Heat closes roughly **28× slower than parking at the median**, and the gap widens in the tail: three-quarters of heat requests take longer than a day, against 1.1% of parking requests.

The types are also distributed very unevenly. As a share of each borough's own volume:

| Borough | Heat | Noise | Parking |
|---|---:|---:|---:|
| Manhattan | 59.5% | 21.7% | 18.8% |
| Brooklyn | 40.2% | 17.0% | 42.7% |
| Queens | 33.1% | 17.6% | 49.3% |
| Bronx | 30.2% | 62.8% | 7.1% |
| Staten Island | 25.7% | 26.1% | 48.2% |

A borough that reports mostly heat will look slow for reasons that have nothing to do with how it handles requests. This is why the raw ranking in §4.1 cannot be read as a performance ranking.

---

## 4. The borough comparison

### 4.1 The raw ranking

| Borough | Median closure | HEAT share of its volume |
|---|---:|---:|
| Staten Island | 1.65 h | 25.7% |
| Brooklyn | 3.43 h | 40.2% |
| Queens | 3.63 h | 33.1% |
| Bronx | 9.72 h | 30.2% |
| Manhattan | 25.13 h | 59.5% |

The ranking tracks heat share closely: the slowest borough has the highest heat share, and two of the three fastest have the lowest noise share.

### 4.2 Standardised to the citywide type mix

Direct standardisation. Each record is weighted so that its complaint type contributes the citywide share of volume (noise 39.1%, heat 37.1%, parking 23.8%), with that weight spread evenly over the type's records in the borough. The figure reported is the median of the borough's reweighted population — the same statistic as the raw median, computed on a different population — so the two columns are directly comparable. No causal interpretation is attached to either.

| Borough | Raw median | Standardised | Change |
|---|---:|---:|---:|
| Staten Island | 1.65 h | **2.11 h** | +0.46 |
| Brooklyn | 3.43 h | 2.63 h | −0.80 |
| Manhattan | 25.13 h | 3.16 h | −21.97 |
| Queens | 3.63 h | 3.86 h | +0.24 |
| Bronx | 9.72 h | 10.08 h | +0.36 |
| *Citywide* | — | *3.97 h* | — |

The spread collapses. Manhattan's fall of 21.97 hours is almost the whole of the change: every other borough moves by under 0.8 hours, and the raw range of 23.48 hours narrows to 7.97 hours. Manhattan's apparent 15× lead over Staten Island was largely explained by its complaint-type composition — 59.5% of its requests are `HEAT/HOT WATER`, the slowest-closing type in this extract at the median. The size of the move shows how sensitive the ranking is to mix; it is not a decomposition of closure time into mix and non-mix components (§7). Staten Island and Brooklyn remain the two fastest; Queens sits near the citywide median.

The Bronx is the slowest borough on both measures, and standardisation barely moves it (+0.36 h). That is not independent evidence of slow service: 39.1% of its reweighted mass is noise, and 87% of Bronx noise is Precinct 47 (Finding 01). Removing those records from both columns gives a Bronx raw median of 20.98 h and a standardised median of **5.73 h** — still the highest of the five, but no longer an order of magnitude out. The raw median rises when Precinct 47 is removed because those records close quickly: Bronx noise has a 5.55 h median against heat at 35.78 h, so deleting it leaves a population that is mostly heat. Most of that move is the two reporting bursts, not the precinct: excluding only the 1–13 January window and the 24–25 January burst gives a standardised median of 5.93 h and a raw median of 20.83 h (EDA section 2c). The 258 Precinct 47 records outside those windows change the standardised figure by 0.20 h.

**Why not a weighted average of the three medians.** An earlier version of this table summed category medians weighted by the citywide shares (Bronx `0.391 × M_noise + 0.371 × M_heat + 0.238 × M_parking` = 16.23 h). That is a weighted mean of three medians, not the median of any population, so it cannot be differenced against the raw median. It also exaggerates every borough by placing each category's median on equal footing regardless of where the mass sits inside the category — the citywide figure under that method is 18.64 h against a standardised median of 3.97 h. Under it the Bronx looked fastest (16.23 h); under the standardised median it is slowest (10.08 h). The index is retained in §9 as `median_index` for continuity, and is labelled a complaint-mix-weighted median index wherever it appears.

### 4.3 Within-category differences that remain

**Manhattan has the highest observed median for heat.** Within a single category, handled by a single agency (HPD):

| Borough | Heat requests | Median |
|---|---:|---:|
| Bronx | 25,336 | 35.78 h |
| Staten Island | 629 | 42.25 h |
| Brooklyn | 16,793 | 46.25 h |
| Queens | 8,927 | 50.64 h |
| Manhattan | 15,526 | 65.58 h |

A 1.8× spread inside one category and one agency, so it is not explained by the complaint mix examined here. Descriptor mix within heat, building and heating-system type, and HPD workload by borough are not controlled.

**Bronx noise retains a higher median after the anomaly is removed.** Bronx noise median is 5.55 h overall but **2.04 h** excluding Precinct 47, against 0.87–1.16 h in the other four boroughs:

| Borough | Noise requests | Median, all | Median, excluding P47 | P47 requests |
|---|---:|---:|---:|---:|
| Bronx | 52,688 | 5.55 h | 2.04 h | 45,848 |
| Brooklyn | 7,114 | 0.94 h | 0.94 h | 0 |
| Manhattan | 5,666 | 1.05 h | 1.05 h | 0 |
| Queens | 4,728 | 1.16 h | 1.16 h | 0 |
| Staten Island | 640 | 0.87 h | 0.87 h | 0 |

The correction removes well over half the gap — 5.55 h to 2.04 h is a 2.7× change from one precinct. What remains is still roughly double Brooklyn and Manhattan. Finding 01 establishes that the Precinct 47 volume is a filing artifact; it does not establish that the residual 2.04 h is a service-performance result. This dataset cannot separate that gap from descriptor mix, demand density, precinct workload, or dispatch practice.

Both differences are descriptive features of this extract. No significance test was applied to either, so neither is claimed as a borough effect — only as a difference that the three broad complaint categories do not explain.

---

## 5. Supporting questions

**Median and mean closure time.** Medians are the headline statistic throughout. Means run higher because long closures pull them up: heat has a p99 of 124.41 h and a single-record maximum of 4,519.75 h. That maximum should not be quoted as a typical tail.

**Agency.** Agency maps one-to-one onto complaint type in this extract — `Noise - Residential` and `Illegal Parking` to NYPD, `HEAT/HOT WATER` to HPD — so no independent agency effect is estimable. Agency results restate the type comparison, with the additional observation that the slowest category sits with a different agency than the two fast ones.

**Open requests.** 18 requests remain open, all heat: Manhattan 12, Bronx 5, Brooklyn 1 — between 0.01% and 0.08% of each borough's heat volume. Too few to support a borough-level claim.

---

## 6. Validity checks

### 6.1 Reporting anomalies

43,107 of 70,836 noise records — **61%** — come from Precinct 47 within a 13-day window (1–13 January), with a further 2,741 on 14–31 January — of which 2,483 fall in a second 16-hour burst on 24–25 January.

| Precinct 47 noise | Requests | Median | Mean |
|---|---:|---:|---:|
| 1–13 January (burst) | 43,107 | 5.88 h | 8.88 h |
| 24–25 January (burst) | 2,483 | 14.19 h | 13.96 h |
| 14–31 January outside bursts | 258 | 10.15 h | 11.56 h |

The first burst closes fast (5.88 h), the second slower than the precinct's ordinary traffic (14.19 h vs 10.15 h). Because the first burst dominates the borough's volume, the Bronx noise headline is a measurement of the filing process, not of the borough's demand (§3.6–3.8, Finding 01).

The 14–31 January median of 13.95 h is not a post-burst baseline: 90.6% of those records are the 24–25 January burst.

This contaminates time-of-week readings as well. Noise requests by weekday show Tuesday at 5,511 against Monday at 9,859, which reads as a behavioural pattern. Splitting by date shows otherwise:

| Tuesday in January 2025 | Noise requests |
|---|---:|
| 7 January | 3,414 |
| 14 January | 717 |
| 21 January | 671 |
| 28 January | 709 |

The weekday distribution tracks which weekdays fell inside the burst window, not what residents did. Noise timing is reported with and without the burst, or not at all.

### 6.2 What closure time measures

A closure timestamp records that a ticket was closed, not that the condition was resolved. No satisfaction, re-open, or inspection-outcome field is used in this analysis. Nothing here supports a claim about service quality, and a faster closure is not evidence of a better outcome.

---

## 7. Limitations

- **No denominators.** The extract carries no population or housing-unit counts. Bronx supplies 83,950 of 181,204 records (46%), but that is a count, not a rate, and is not interpreted as per-capita demand.
- **Demand and capacity are unseparated.** The surviving Bronx noise gap could reflect complaint density, NYPD precinct workload, dispatch policy, or record-keeping. This dataset does not distinguish them.
- **One month, three categories.** Trend and seasonality are out of scope. The within-month day and hour patterns (noise peaking at 22:00, parking at 08:00, heat at 10:00) are descriptive, not seasonal evidence.
- **Live data.** The source updates daily. Hardcoded counts and every figure in this note describe the extract as of 2 December 2026 and must be regenerated if the extract is rebuilt.
- **Standardisation is descriptive.** §4.2 standardises to the citywide three-category mix only. It does not adjust for within-category differences in descriptor, building type, demand density or dispatch practice, and it is not a causal adjustment.
- **The standardised change is not a decomposition.** The difference between a borough's raw and standardised median measures how sensitive that borough's ranking is to complaint-type composition. It does not apportion closure time between mix and non-mix causes, and the two medians describe different populations, so the difference is not an estimate of the delay attributable to mix.
- **No significance testing.** Every difference in this note is descriptive. No confidence intervals or hypothesis tests were computed, so "higher" and "slower" describe this extract and not a statistically established difference.

---

## 8. Recommendations

These follow from the findings above. Each one says what the evidence supports, and stops where it stops.

1. **Compare boroughs within a complaint type, not across all of them.** A pooled 311 closure-time ranking mainly ranks complaint mix, not service. Any borough figure published from this data should name the type, or come with the standardised column beside it (§4.2). Do not publish the raw ranking alone.

2. **Check for filing bursts before any time or geography comparison.** One precinct supplied 61% of the city's noise records in this month. Keep those records in the extract and flag them, then report the result with and without the flag (§6.1). A weekday or borough pattern built on unfiltered 311 data can be a record of who filed, not what happened.

3. **Do not use closure time to rank borough performance.** The timestamp records a closed ticket, not a fixed problem (§6.2). Neither this note nor Finding 01 supports a claim that one borough serves residents better. If a performance question is asked, say plainly that this data cannot answer it.

4. **Attach denominators before making any demand claim.** The extract has no population or housing-unit counts (§7), so a high record count is not high demand. A per-capita rate needs an outside population source joined on borough.

5. **Test the two surviving differences before naming them.** Manhattan's heat median (65.58 h) and the Bronx noise median after Precinct 47 is removed (2.04 h) are the only within-category gaps left (§4.3). Both are worth a formal test with confidence intervals, and the Bronx one also needs descriptor mix and precinct workload. Until then they stay descriptive.

6. **Treat a faster closure as a shorter queue, not a better result.** Response time is one dimension. A complete view needs re-open rates, inspection outcomes and resident satisfaction, none of which are in this extract (§6.2).

---

## 9. Reproduce

Every table in this note reproduces from `python/11_eda_january_2025.py`. Section references:

| Table | EDA section |
|---|---|
| §3 type medians and tail | 8 |
| §3 type mix by borough | 1 (share of each borough's requests) |
| §4.1 raw borough medians | 2b (`median_raw`) |
| §4.2 standardised medians | 2b (`median_std`, `change_std`) |
| §4.2 standardisation without the two bursts | 2c (`median_std`, `change_std`) |
| §4.2 standardisation without Precinct 47 | 2d (`median_std`, `change_std`) |
| §4.2 weighted index | 2b (`median_index`) |
| §4.3 heat by borough | 2 |
| §4.3 noise with and without P47 | 3 |
| §5 open requests | 6 |
| §5 agency | 7 |
| §6.1 P47 by period | 3 |
| §6.1 Tuesday by date | 5d (`TUESDAY NOISE REQUESTS BY DATE`) |

Run from the project directory:

```bash
../venv/bin/python python/11_eda_january_2025.py
```

Section 2b pools all three complaint types before computing `median_raw`. That pooled figure is deliberately reported: it is the naive ranking the standardisation is meant to correct. `median_std` is the median of the type-reweighted population (the comparable figure); `median_index` is the weighted mean of the three category medians, kept only as a descriptive index and never differenced against `median_raw`.
