# Finding 03 — E-bike rides survive the rain better than classic-bike rides

**Status:** The gap holds in every split. Its cause is not testable with this data.
**Dataset:** Citi Bike trip data, April to September 2025 (28,206,527 trips); Open-Meteo daily weather for New York
**Figures verified:** 14 December 2026, from `data/results/06_rain_by_bike_type.csv`, `data/results/07_rain_by_bike_type_split.csv` and `data/results/08_bike_mix.csv`
**Scope of this note:** All trips. The city runs classic bikes and pedal-assist e-bikes, and each trip records which one was used.

---

## 1. Summary

- **E-bikes carry most of the riding.** 19,789,682 trips (70.2%) used an e-bike and 8,416,845 (29.8%) used a classic bike.
- **Both kinds lose rides in the rain, but classic bikes lose more.** Comparing wet days with dry days in the same month, classic-bike rides fall **18.1%** and e-bike rides fall **13.4%**. The gap is 4.7 points.
- **The gap is a weekday gap.** On weekdays classic bikes fall 19.0% and e-bikes 13.4%, a gap of 5.6 points. At the weekend the two are close: 15.4% against 13.5%, a gap of 1.8 points.
- **It is not a rider effect.** Inside member trips the gap is 4.6 points; inside casual trips it is 6.7 points. Casual riders use e-bikes a little more (74.1% of their trips, against 69.2% for members), but the gap appears inside both groups.
- **It is not a seasonal effect.** The whole effect is larger in April to June (gap 5.3 points) than in July to September (gap 3.4 points), but the direction is the same.
- **The mix moves only a little.** E-bikes take 69.8% of rides on dry days and 71.0% on wet days, measured the same way.
- **The cause is not in this file.** The trip data records the bike used, not the price paid or the bikes available on the street.

---

## 2. The question

> Does rain cost the same share of e-bike rides and classic-bike rides?

Finding 01 shows rain costs casual riders more than members. Bikes are the other half of the same question: if a trip costs more on an e-bike, or needs less effort, riders may treat the two kinds differently when it rains.

---

## 3. Method

1. **Count rides per day for each bike kind** from the `rideable_type` column.
2. **Compare against dry days in the same month.** Rides grow through the season, so a plain wet-day average would mix rain with that growth. For each month, take the average rides per dry day and compare it with the average rides per wet day that month. Then average the months, weighing each by its number of wet days.
3. **Split weekdays from weekends**, because the two day kinds have different trip patterns.
4. **Split the result twice more** to look for a false cause:
   - inside member trips and inside casual trips, to remove the rider mix;
   - inside April to June and July to September, to check the direction holds in both halves of the season.

The same method on all rides gives −14.7% for the city. That is close to the −15.4% in Finding 01; the small difference comes from weighting the months by their wet days.

---

## 4. Evidence

### 4.1 The drop by bike kind

| Day kind | Wet days | Classic, dry | Classic, wet | Classic change | E-bike, dry | E-bike, wet | E-bike change | Gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Weekday | 50 | 50,874 | 41,216 | −19.0% | 116,258 | 100,666 | −13.4% | 5.6 |
| Weekend | 18 | 44,545 | 37,695 | −15.4% | 104,958 | 90,741 | −13.5% | 1.8 |
| All days | 68 | 49,198 | 40,284 | −18.1% | 113,267 | 98,039 | −13.4% | 4.7 |

The dry and wet columns are rides per day, averaged over the months and weighted by wet days. They are not the plain daily average, so they do not match the week counts.

![Change in rides per day on wet days, classic bikes and e-bikes, by day kind](figures/04-rain-drop-by-bike-kind.png)

**Figure 04 — The drop by bike kind.** Each pair of bars uses the same wet days, so the difference is the bike, not the weather. The gap is widest on weekdays and almost gone at the weekend.

### 4.2 Does a split remove the gap?

| Split | Wet days | Classic change | E-bike change | Gap |
|---|---:|---:|---:|---:|
| Members only | 68 | −15.5% | −10.9% | 4.6 |
| Casual only | 68 | −28.7% | −22.0% | 6.7 |
| April to June | 38 | −24.2% | −18.9% | 5.3 |
| July to September | 30 | −10.4% | −7.0% | 3.4 |

The gap is present in all four rows. It is largest for casual riders, which fits the guess that a more expensive bike is the first thing a casual rider leaves at the dock when it rains. It is smallest late in the season, when rain cuts fewer rides overall.

### 4.3 The bike mix

| Measure | E-bike share |
|---|---:|
| All trips | 70.2% |
| Member trips | 69.2% |
| Casual trips | 74.1% |
| Dry days, month matched | 69.8% |
| Wet days, month matched | 71.0% |

The mix barely moves. Both kinds lose rides, and the classic bikes lose more, so the e-bike share rises about one point, from 69.8% to 71.0%. This is a small change, and it matters for reading the other findings: the −14.7% city figure is not a bike-mix effect.

---

## 5. What this most likely means

Two explanations fit the data.

1. **Price.** An e-bike costs more per minute than a classic bike. A rider who is already unsure about a trip in the rain has one more reason to skip an e-bike trip than a classic one. That fits the larger gap for casual riders, who pay the full price.
2. **Effort.** A pedal-assist bike makes a long or hilly trip easier. The rain takes away some of the pleasure of a ride, and effort is part of that pleasure.

The trip file cannot separate price from effort from supply. It also cannot show whether an e-bike was there to take: e-bikes need charged batteries, and the operator moves them between stations.

A third, duller explanation must be named: riders who choose e-bikes may differ from riders who choose classic bikes, in ways the member and casual labels do not capture.

---

## 6. Limits

- **No supply data.** The file shows the bike that was used, not the bikes that stood at the dock. If wet days have fewer charged e-bikes on offer, the e-bike drop is a supply story, not a rider choice.
- **No price data.** E-bike fees are set by Citi Bike and are not in the trip file. Price is a guess here, not a measurement.
- **Price is charged per minute and per trip.** A longer e-bike trip costs more. Trip length is in the file, but this note does not control for it.
- **Not temperature controlled.** Finding 01 shows the rain effect changes with temperature. This note controls only for month and day kind. The two season halves show the effect of that gap, but do not remove it.
- **One weather station for the whole city.** A wet flag from a single station is applied to every ride.
- **A 1 mm wet day can be a short storm.** The same rule as Findings 01 and 02.
- **Only two bike kinds exist here.** The file has no other value in `rideable_type`, so there is no third category to compare.

---

## 7. Reproduce

Run from the project folder with `../venv/bin/python`.

```
python/04_run_sql.py 06    # the drop by bike kind
python/04_run_sql.py 07    # the rider and season splits
python/04_run_sql.py 08    # the bike mix
```

`sql/06_rain_by_bike_type.sql` writes
`data/results/06_rain_by_bike_type.csv`,
`sql/07_rain_by_bike_type_split.sql` writes
`data/results/07_rain_by_bike_type_split.csv`, and `sql/08_bike_mix.sql`
writes `data/results/08_bike_mix.csv`. Change the 1 mm rule and the
numbers move.
